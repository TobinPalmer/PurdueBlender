"""Generate all 7 crisp 2x-supersampled antialiased TrueType RGBA textures for R144 PGW revision_r02."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_2x(img_2x, fname):
    w, h = img_2x.size
    out = img_2x.resize((w // 2, h // 2), Image.Resampling.LANCZOS)
    path = os.path.join(OUT_DIR, fname)
    out.save(path, "PNG")
    print(f"Saved {path} ({out.size[0]}x{out.size[1]})")


def draw_centered(draw, box, text, font, fill):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = x0 + (x1 - x0 - tw) / 2 - bb[0]
    ty = y0 + (y1 - y0 - th) / 2 - bb[1]
    draw.text((tx, ty), text, font=font, fill=fill)


def make_clearance_bar():
    W, H = 2048, 256
    img = Image.new("RGBA", (W, H), (235, 186, 36, 255))
    d = ImageDraw.Draw(img)
    for sx in range(-H, 280, 72):
        d.polygon([(sx, H), (sx + 36, H), (sx + 36 + H, 0), (sx + H, 0)], fill=(26, 26, 28, 255))
    for sx in range(W - 360, W + H, 72):
        d.polygon([(sx, H), (sx + 36, H), (sx + 36 - H, 0), (sx - H, 0)], fill=(26, 26, 28, 255))
    d.rectangle([240, 14, W - 240, H - 14], fill=(238, 190, 38, 255), outline=(22, 22, 24, 255), width=10)
    draw_centered(d, (250, 16, W - 250, H - 16), "MAX CLEARANCE  7'-2\"", get_font(126, True), (20, 20, 22, 255))
    save_2x(img, "pgw_clearance_bar.png")


def make_portal_signs():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(img)
    gold = (207, 185, 145, 255)
    bright_gold = (232, 206, 148, 255)
    white = (244, 244, 242, 255)
    green = (42, 138, 72, 255)
    red = (182, 38, 38, 255)

    # Quadrant 0 (TL): WOOD STREET GARAGE - ENTER
    d.rectangle([20, 20, 1004, 492], fill=(22, 22, 24, 255), outline=gold, width=10)
    d.rectangle([38, 38, 986, 152], fill=gold)
    draw_centered(d, (40, 38, 984, 152), "PURDUE UNIVERSITY  •  WOOD STREET GARAGE (PGW)", get_font(34, True), (20, 20, 22, 255))
    d.rounded_rectangle([90, 190, 440, 440], radius=22, fill=green)
    draw_centered(d, (90, 190, 440, 440), "ENTER", get_font(96, True), white)
    draw_centered(d, (470, 195, 960, 310), "PERMIT & VISITOR", get_font(54, True), bright_gold)
    draw_centered(d, (470, 310, 960, 425), "CLEARANCE 7'-2\"", get_font(50, True), white)

    # Quadrant 1 (TR): EXIT - THANK YOU
    d.rectangle([1044, 20, 2028, 492], fill=(22, 22, 24, 255), outline=gold, width=10)
    d.rectangle([1062, 38, 2010, 152], fill=gold)
    draw_centered(d, (1064, 38, 2008, 152), "WOOD STREET PARKING GARAGE  •  W. WOOD ST.", get_font(36, True), (20, 20, 22, 255))
    d.rounded_rectangle([1110, 190, 1450, 440], radius=22, fill=red)
    draw_centered(d, (1110, 190, 1450, 440), "EXIT", get_font(104, True), white)
    draw_centered(d, (1480, 205, 1990, 320), "PAY AT GATE", get_font(58, True), bright_gold)
    draw_centered(d, (1480, 320, 1990, 430), "KEEP RIGHT  •  YIELD", get_font(44, True), white)

    # Quadrant 2 (BL): GRANT ST PORTAL
    d.rectangle([20, 532, 1004, 1004], fill=(22, 22, 24, 255), outline=gold, width=10)
    d.rectangle([38, 550, 986, 664], fill=gold)
    draw_centered(d, (40, 550, 984, 664), "WOOD STREET GARAGE  •  120 S. GRANT ST.", get_font(38, True), (20, 20, 22, 255))
    draw_centered(d, (60, 700, 964, 830), "A / B / C PERMITS  •  ENTER / EXIT", get_font(52, True), white)
    draw_centered(d, (60, 840, 964, 960), "MAX CLEARANCE 7'-2\"  •  SPEED LIMIT 5 MPH", get_font(40, True), bright_gold)

    # Quadrant 3 (BR): PGW1 ACCESSIBLE ENTRANCE & CASHIER BOOTH
    d.rectangle([1044, 532, 2028, 1004], fill=(22, 22, 24, 255), outline=gold, width=10)
    d.rectangle([1062, 550, 2010, 670], fill=gold)
    draw_centered(d, (1064, 550, 2008, 670), "PGW1  •  ACCESSIBLE ENTRANCE", get_font(54, True), (20, 20, 22, 255))
    draw_centered(d, (1080, 710, 1992, 835), "ELEVATORS  •  TUNNEL ACCESS", get_font(50, True), white)
    draw_centered(d, (1080, 845, 1992, 960), "RAWLS HALL  •  KRANNERT  •  PMU", get_font(40, True), bright_gold)

    save_2x(img, "pgw_portal_enter_exit.png")


def make_wayfinding_sign():
    W, H = 2048, 384
    img = Image.new("RGBA", (W, H), (22, 22, 24, 255))
    d = ImageDraw.Draw(img)
    gold = (212, 188, 138, 255)
    d.rectangle([18, 18, W - 18, H - 18], fill=(22, 22, 24, 255), outline=gold, width=14)
    draw_centered(d, (40, 32, W - 40, H - 32), "←  EXIT    •    ELEVATORS    •    STAIRS  →", get_font(96, True), (246, 244, 236, 255))
    save_2x(img, "pgw_wayfinding_sign.png")


def make_level_plaques():
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (240, 240, 238, 255))
    d = ImageDraw.Draw(img)
    specs = [
        ("1", "GROUND", (40, 92, 148, 255), "ENTRANCE / EXIT"),
        ("2", "LEVEL 2", (46, 122, 82, 255), "GRANT ST LEVEL"),
        ("3", "LEVEL 3", (156, 98, 34, 255), "PARKING DECK"),
        ("4", "LEVEL 4", (124, 52, 98, 255), "PARKING DECK"),
        ("5", "LEVEL 5", (38, 114, 126, 255), "PARKING DECK"),
        ("6", "LEVEL 6", (166, 62, 48, 255), "PARKING DECK"),
        ("7", "LEVEL 7", (68, 76, 136, 255), "PARKING DECK"),
        ("8", "ROOF", (26, 26, 28, 255), "OPEN AIR DECK"),
    ]
    cw, ch = W // 4, H // 2
    for idx, (num, title, col, sub) in enumerate(specs):
        gx, gy = idx % 4, idx // 4
        x0, y0 = gx * cw, gy * ch
        d.rectangle([x0 + 16, y0 + 16, x0 + cw - 16, y0 + ch - 16], fill=col, outline=(240, 236, 224, 255), width=8)
        d.rectangle([x0 + 26, y0 + 26, x0 + cw - 26, y0 + 120], fill=(22, 22, 24, 255))
        draw_centered(d, (x0 + 28, y0 + 28, x0 + cw - 28, y0 + 118), title, get_font(56, True), (218, 194, 140, 255))
        draw_centered(d, (x0 + 24, y0 + 135, x0 + cw - 24, y0 + 385), num, get_font(220, True), (248, 248, 246, 255))
        draw_centered(d, (x0 + 24, y0 + 395, x0 + cw - 24, y0 + ch - 26), sub, get_font(34, True), (238, 236, 228, 255))
    save_2x(img, "pgw_level_plaques.png")


def make_elevator_directory():
    W, H = 1536, 1024
    img = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(img)
    gold = (207, 185, 145, 255)
    white = (244, 244, 240, 255)
    d.rectangle([28, 28, W - 28, H - 28], fill=(22, 22, 24, 255), outline=gold, width=16)
    d.rectangle([54, 54, W - 54, 210], fill=gold)
    draw_centered(d, (54, 54, W - 54, 210), "WOOD STREET PARKING GARAGE  (PGW)", get_font(56, True), (20, 20, 22, 255))
    draw_centered(d, (64, 230, W - 64, 330), "ELEVATOR DIRECTORY  •  120 S. GRANT ST.", get_font(44, True), gold)
    lines = [
        ("LEVEL 8 (ROOF)", "OPEN-AIR ROOFTOP PARKING DECK"),
        ("LEVELS 3 – 7", "COVERED PERMIT & VISITOR PARKING"),
        ("LEVEL 2", "S. GRANT ST. PORTAL & RAWLS HALL ACCESS"),
        ("LEVEL 1 (GROUND)", "W. WOOD ST. ENTER / EXIT & ADA LOBBY (PGW1)"),
        ("LOWER TUNNEL", "RAWLS HALL • KRANNERT • YOUNG • PMU"),
    ]
    y = 370
    for left, right in lines:
        d.line([(90, y - 16), (W - 90, y - 16)], fill=(64, 62, 56, 255), width=3)
        d.text((100, y + 6), left, font=get_font(42, True), fill=gold)
        d.text((540, y + 6), right, font=get_font(38, False), fill=white)
        y += 116
    save_2x(img, "pgw_elevator_directory.png")


def draw_isa_wheelchair(d, cx, cy, scale, fill=(246, 248, 250, 255)):
    """Draw crisp geometric International Symbol of Accessibility (ISA) wheelchair icon."""
    s = scale
    # Head circle
    d.ellipse([cx - 0.14 * s, cy - 0.78 * s, cx + 0.14 * s, cy - 0.50 * s], fill=fill)
    # Torso vertical bar
    d.line([(cx - 0.04 * s, cy - 0.48 * s), (cx - 0.04 * s, cy + 0.06 * s)], fill=fill, width=int(0.14 * s))
    # Arm reaching forward
    d.line([(cx - 0.02 * s, cy - 0.28 * s), (cx + 0.34 * s, cy - 0.28 * s)], fill=fill, width=int(0.11 * s))
    # Thigh horizontal
    d.line([(cx - 0.08 * s, cy + 0.04 * s), (cx + 0.42 * s, cy + 0.04 * s)], fill=fill, width=int(0.14 * s))
    # Lower leg down
    d.line([(cx + 0.38 * s, cy + 0.04 * s), (cx + 0.56 * s, cy + 0.58 * s)], fill=fill, width=int(0.13 * s))
    # Footrest
    d.line([(cx + 0.54 * s, cy + 0.56 * s), (cx + 0.70 * s, cy + 0.50 * s)], fill=fill, width=int(0.10 * s))
    # Wheel arc (240 deg circle)
    r = 0.44 * s
    wcx, wcy = cx - 0.10 * s, cy + 0.34 * s
    d.arc([wcx - r, wcy - r, wcx + r, wcy + r], start=35, end=275, fill=fill, width=int(0.13 * s))


def make_ada_and_kiosk():
    """2x2 atlas (F03 + F05):
    TL (u 0..0.5, v 0.5..1.0): Blue ADA pavement stencil w/ crisp white ISA wheelchair icon
    TR (u 0.5..1.0, v 0.5..1.0): Upright RESERVED PARKING ADA ACCESSIBLE metal sign
    BL (u 0..0.5, v 0..0.5): Detailed Purdue Parking Ticket/Pay Kiosk Faceplate (LCD + card tap + ticket slot + intercom)
    BR (u 0.5..1.0, v 0..0.5): Cashier Booth PAY AT GATE / ATTENDANT ON DUTY sign
    """
    W, H = 2048, 2048
    img = Image.new("RGBA", (W, H), (22, 22, 24, 255))
    d = ImageDraw.Draw(img)
    ada_blue = (18, 86, 178, 255)
    white = (246, 248, 250, 255)
    gold = (212, 188, 138, 255)

    # TL: Pavement ADA ISA Stencil (0..1024, 0..1024 in PIL -> v 0.5..1.0 in Blender!)
    d.rectangle([20, 20, 1004, 1004], fill=ada_blue, outline=white, width=28)
    draw_isa_wheelchair(d, 480, 510, 460, fill=white)

    # TR: Upright RESERVED PARKING ADA Sign (1024..2048, 0..1024 in PIL -> v 0.5..1.0 in Blender!)
    d.rectangle([1048, 24, 2024, 1000], fill=white, outline=(20, 80, 165, 255), width=20)
    d.rectangle([1076, 52, 1996, 240], fill=(22, 128, 62, 255))
    draw_centered(d, (1076, 52, 1996, 240), "RESERVED PARKING", get_font(82, True), white)
    d.rounded_rectangle([1260, 275, 1812, 760], radius=32, fill=ada_blue)
    draw_isa_wheelchair(d, 1520, 520, 260, fill=white)
    draw_centered(d, (1080, 780, 1990, 885), "ADA VAN ACCESSIBLE", get_font(62, True), (18, 68, 148, 255))
    draw_centered(d, (1080, 885, 1990, 975), "PERMIT REQUIRED  •  TOW ZONE", get_font(44, True), (178, 32, 32, 255))

    # BL: Detailed Ticket / Pay Kiosk Faceplate (0..1024, 1024..2048 in PIL -> v 0.0..0.5 in Blender!)
    d.rectangle([24, 1048, 1000, 2024], fill=(32, 34, 38, 255), outline=(14, 14, 16, 255), width=14)
    # Purdue Gold header strip
    d.rectangle([42, 1066, 982, 1188], fill=gold)
    draw_centered(d, (44, 1066, 980, 1188), "PURDUE PARKING  •  PGW", get_font(56, True), (20, 20, 22, 255))
    # Illuminated Blue/Teal LCD Screen
    d.rounded_rectangle([96, 1226, 928, 1528], radius=18, fill=(22, 82, 126, 255), outline=(180, 210, 232, 255), width=8)
    draw_centered(d, (110, 1244, 914, 1332), "WELCOME TO WOOD ST. GARAGE", get_font(44, True), (235, 245, 255, 255))
    draw_centered(d, (110, 1340, 914, 1425), "TAP PERMIT / CREDIT CARD", get_font(46, True), (145, 248, 185, 255))
    draw_centered(d, (110, 1425, 914, 1506), "OR PRESS GREEN BUTTON FOR TICKET", get_font(34, True), white)
    # Left: Glowing green Ticket Button + Ticket Dispenser Slot
    d.rounded_rectangle([110, 1575, 470, 1730], radius=24, fill=(38, 164, 78, 255), outline=white, width=8)
    draw_centered(d, (110, 1575, 470, 1730), "PRESS FOR TICKET", get_font(36, True), white)
    d.rectangle([130, 1775, 450, 1842], fill=(12, 12, 14, 255), outline=(170, 174, 178, 255), width=6)
    draw_centered(d, (130, 1852, 450, 1910), "TAKE TICKET", get_font(32, True), gold)
    # Right: Contactless Tap Card Pad + Intercom Speaker Grille
    d.rounded_rectangle([540, 1575, 912, 1780], radius=20, fill=(20, 22, 26, 255), outline=(80, 195, 240, 255), width=8)
    draw_centered(d, (550, 1595, 902, 1680), "TAP CARD / PERMIT", get_font(36, True), (120, 220, 255, 255))
    draw_centered(d, (550, 1685, 902, 1760), ")))  RFID / EMV", get_font(38, True), white)
    # Intercom speaker slots + HELP button
    for iy in range(1815, 1920, 22):
        d.line([(560, iy), (780, iy)], fill=(120, 124, 128, 255), width=8)
    d.rounded_rectangle([805, 1810, 912, 1925], radius=14, fill=(192, 44, 40, 255), outline=white, width=5)
    draw_centered(d, (805, 1810, 912, 1925), "HELP", get_font(32, True), white)

    # BR: Cashier Booth Header Plaque (1024..2048, 1024..2048 -> v 0.0..0.5 in Blender!)
    d.rectangle([1048, 1048, 2024, 2024], fill=(22, 22, 24, 255), outline=gold, width=18)
    d.rectangle([1080, 1080, 1992, 1290], fill=gold)
    draw_centered(d, (1080, 1080, 1992, 1290), "WOOD STREET GARAGE", get_font(68, True), (20, 20, 22, 255))
    draw_centered(d, (1080, 1340, 1992, 1560), "CASHIER / EXIT BOOTH", get_font(68, True), white)
    d.rounded_rectangle([1180, 1600, 1892, 1785], radius=24, fill=(38, 142, 72, 255))
    draw_centered(d, (1180, 1600, 1892, 1785), "CREDIT / DEBIT / PERMIT", get_font(52, True), white)
    draw_centered(d, (1080, 1830, 1992, 1970), "HAVE TICKET READY  •  NO CASH", get_font(44, True), gold)

    save_2x(img, "pgw_ada_and_kiosk.png")


def make_elevator_fixtures():
    """2x1 atlas (F05):
    Left half (u 0..0.5): Brushed-stainless Hall Call Station (illuminated UP/DOWN circular buttons + fire key switch)
    Right half (u 0.5..1.0): Overhead Framed Elevator Hall Lantern (glowing green UP arrow, red DOWN arrow, digital floor)
    """
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (28, 28, 30, 255))
    d = ImageDraw.Draw(img)
    steel = (182, 186, 190, 255)
    dark_steel = (118, 122, 126, 255)

    # Left half: Hall Call Station Plate (0..1024)
    d.rectangle([36, 36, 988, 988], fill=steel, outline=(88, 92, 96, 255), width=14)
    # 4 corner mounting screws
    for sx in (88, 936):
        for sy in (88, 936):
            d.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], fill=dark_steel, outline=(52, 54, 58, 255), width=4)
    # Top Fire Service Header + Cylindrical Keyhole
    draw_centered(d, (120, 80, 904, 150), "IN CASE OF FIRE", get_font(44, True), (175, 28, 26, 255))
    draw_centered(d, (120, 148, 904, 210), "ELEVATORS ARE OUT OF SERVICE", get_font(32, True), (32, 34, 38, 255))
    d.ellipse([462, 232, 562, 332], fill=(64, 68, 72, 255), outline=(210, 214, 218, 255), width=8)
    d.rectangle([504, 256, 520, 308], fill=(16, 16, 18, 255))
    # Glowing Amber/White UP Button
    d.ellipse([412, 390, 612, 590], fill=(246, 216, 124, 255), outline=(56, 58, 62, 255), width=14)
    d.polygon([(512, 430), (448, 540), (576, 540)], fill=(28, 30, 34, 255))
    # Glowing Cool-White DOWN Button
    d.ellipse([412, 650, 612, 850], fill=(230, 236, 242, 255), outline=(56, 58, 62, 255), width=14)
    d.polygon([(512, 810), (448, 700), (576, 700)], fill=(28, 30, 34, 255))
    draw_centered(d, (160, 880, 864, 955), "PUSH TO CALL", get_font(38, True), (38, 40, 44, 255))

    # Right half: Overhead Hall Lantern (1024..2048)
    d.rectangle([1054, 140, 2018, 884], fill=(22, 22, 24, 255), outline=(198, 176, 134, 255), width=18)
    # Left glowing Green UP arrow lens
    d.rounded_rectangle([1100, 210, 1410, 814], radius=24, fill=(28, 42, 34, 255), outline=(92, 96, 100, 255), width=6)
    d.polygon([(1255, 290), (1145, 535), (1215, 535), (1215, 735), (1295, 735), (1295, 535), (1365, 535)],
              fill=(72, 238, 122, 255))
    # Center Digital Floor Position LED Display
    d.rounded_rectangle([1445, 250, 1625, 774], radius=16, fill=(14, 16, 18, 255), outline=(92, 96, 100, 255), width=6)
    draw_centered(d, (1450, 280, 1620, 740), "2", get_font(220, True), (255, 198, 68, 255))
    # Right glowing Red/Amber DOWN arrow lens
    d.rounded_rectangle([1660, 210, 1970, 814], radius=24, fill=(42, 26, 26, 255), outline=(92, 96, 100, 255), width=6)
    d.polygon([(1815, 735), (1705, 490), (1775, 490), (1775, 290), (1855, 290), (1855, 490), (1925, 490)],
              fill=(242, 82, 68, 255))

    save_2x(img, "pgw_elevator_fixtures.png")


if __name__ == "__main__":
    make_clearance_bar()
    make_portal_signs()
    make_wayfinding_sign()
    make_level_plaques()
    make_elevator_directory()
    make_ada_and_kiosk()
    make_elevator_fixtures()
    print("ALL 7 PGW r02 TEXTURES GENERATED!")
