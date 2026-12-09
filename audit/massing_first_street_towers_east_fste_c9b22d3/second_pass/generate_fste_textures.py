"""Generate crisp RGBA TrueType signage, artwork, and textile textures for FSTE."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "textures"
OUT.mkdir(parents=True, exist_ok=True)


def load_font(size, bold=False, serif=False):
    candidates = []
    if serif:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/georgiab.ttf" if (serif and bold) else "C:/Windows/Fonts/georgia.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, y, text, font, fill, width):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text(((width - tw) / 2, y), text, font=font, fill=fill)


def make_bronze_plaque():
    W, H = 1200, 420
    img = Image.new("RGBA", (W, H), (36, 26, 20, 255))
    d = ImageDraw.Draw(img)
    gold = (212, 175, 92, 255)
    cream = (238, 224, 188, 255)
    d.rectangle([14, 14, W - 14, H - 14], outline=gold, width=6)
    d.rectangle([28, 28, W - 28, H - 28], outline=(145, 115, 58, 255), width=2)
    for cx, cy in [(44, 44), (W - 44, 44), (44, H - 44), (W - 44, H - 44)]:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=gold)
    draw_centered(d, 58, "PURDUE UNIVERSITY RESIDENCES", load_font(34, bold=True), gold, W)
    d.line([160, 114, W - 160, 114], fill=gold, width=3)
    draw_centered(d, 138, "FIRST STREET TOWERS EAST", load_font(62, bold=True, serif=True), cream, W)
    draw_centered(d, 232, "1230 WEST FIRST STREET  •  WEST LAFAYETTE, INDIANA", load_font(30, bold=False), gold, W)
    d.line([240, 288, W - 240, 288], fill=(145, 115, 58, 255), width=2)
    draw_centered(d, 314, "DEDICATED AUGUST 2009  •  FSTE / RSHE", load_font(28, bold=True), cream, W)
    img.save(OUT / "fste_bronze_plaque.png")


def make_portal_header():
    W, H = 1400, 260
    img = Image.new("RGBA", (W, H), (44, 30, 24, 255))
    d = ImageDraw.Draw(img)
    gold = (224, 188, 102, 255)
    d.rectangle([10, 10, W - 10, H - 10], outline=gold, width=4)
    draw_centered(d, 64, "FIRST STREET TOWERS", load_font(94, bold=True, serif=True), (242, 224, 178, 255), W)
    draw_centered(d, 184, "EAST TOWER  •  1230 FIRST STREET", load_font(34, bold=True), gold, W)
    img.save(OUT / "fste_portal_header.png")


def make_lobby_welcome():
    W, H = 1280, 720
    img = Image.new("RGBA", (W, H), (28, 30, 34, 255))
    d = ImageDraw.Draw(img)
    gold = (207, 168, 82, 255)
    ivory = (242, 238, 228, 255)
    muted = (190, 186, 176, 255)
    d.rectangle([18, 18, W - 18, H - 18], outline=gold, width=5)
    d.rectangle([34, 34, W - 34, 164], fill=(42, 36, 28, 255), outline=gold, width=2)
    draw_centered(d, 52, "FIRST STREET TOWERS EAST", load_font(56, bold=True, serif=True), ivory, W)
    draw_centered(d, 118, "PURDUE UNIVERSITY RESIDENCES  •  DIRECTORY", load_font(26, bold=True), gold, W)

    rows = [
        ("LEVEL 1", "Lobby · Reception · Mailboxes · Laundry · Music · Activity · Titan Club"),
        ("LEVEL 2", "Rooms 201–222 · West & East Bow Living Rooms · Coffee Bars · Floor Study"),
        ("LEVEL 3", "Rooms 301–322 · West & East Bow Living Rooms · Coffee Bars · Floor Study"),
        ("LEVEL 4", "Rooms 401–422 · West & East Bow Living Rooms · Coffee Bars · Floor Study"),
        ("LEVEL 5", "Rooms 501–522 · West & East Bow Living Rooms · Coffee Bars · Floor Study"),
        ("LEVEL 6", "Rooms 601–622 · West & East Bow Living Rooms · Coffee Bars · Floor Study"),
    ]
    f_lvl = load_font(30, bold=True)
    f_desc = load_font(22, bold=False)
    y = 205
    for lvl, desc in rows:
        d.rectangle([58, y - 6, 226, y + 44], fill=gold)
        d.text((78, y + 2), lvl, font=f_lvl, fill=(24, 22, 18, 255))
        d.text((250, y + 8), desc, font=f_desc, fill=ivory)
        d.line([58, y + 58, W - 58, y + 58], fill=(68, 66, 62, 255), width=2)
        y += 78
    draw_centered(d, H - 56, "BOILER UP!   •   FRONT DESK (765) 494-0200   •   QUIET HOURS 10 PM – 8 AM", load_font(22, bold=True), muted, W)
    img.save(OUT / "fste_lobby_welcome.png")


def make_laundry_sign():
    W, H = 1040, 360
    img = Image.new("RGBA", (W, H), (242, 240, 234, 255))
    d = ImageDraw.Draw(img)
    navy = (32, 42, 54, 255)
    gold = (196, 154, 62, 255)
    d.rectangle([12, 12, W - 12, H - 12], outline=navy, width=6)
    d.rectangle([24, 24, W - 24, 118], fill=navy)
    draw_centered(d, 44, "RESIDENT LAUNDRY", load_font(54, bold=True), (248, 246, 240, 255), W)
    d.line([80, 146, W - 80, 146], fill=gold, width=5)
    draw_centered(d, 168, "FIRST STREET TOWERS EAST  •  COMPLIMENTARY FOR RESIDENTS", load_font(22, bold=True), navy, W)
    draw_centered(d, 226, "1. Use HE liquid detergent only   •   2. Clean lint trap after each dry cycle", load_font(21, bold=False), (68, 74, 82, 255), W)
    draw_centered(d, 274, "3. Please retrieve laundry promptly   •   Report service issues via Fix-It", load_font(21, bold=False), (68, 74, 82, 255), W)
    img.save(OUT / "fste_laundry_sign.png")


def make_music_sign():
    W, H = 960, 320
    img = Image.new("RGBA", (W, H), (36, 30, 26, 255))
    d = ImageDraw.Draw(img)
    gold = (212, 174, 88, 255)
    cream = (244, 238, 224, 255)
    d.rectangle([12, 12, W - 12, H - 12], outline=gold, width=5)
    draw_centered(d, 48, "MUSIC PRACTICE SUITE", load_font(54, bold=True, serif=True), cream, W)
    d.line([140, 128, W - 140, 128], fill=gold, width=3)
    draw_centered(d, 156, "FIRST STREET TOWERS  •  RESIDENT ACCESS", load_font(28, bold=True), gold, W)
    draw_centered(d, 218, "Please keep acoustic door closed while practicing  •  Respect quiet hours", load_font(23, bold=False), (210, 202, 186, 255), W)
    img.save(OUT / "fste_music_sign.png")


def make_exit_sign():
    W, H = 512, 220
    img = Image.new("RGBA", (W, H), (248, 246, 242, 255))
    d = ImageDraw.Draw(img)
    red = (214, 28, 28, 255)
    d.rectangle([10, 10, W - 10, H - 10], outline=(40, 40, 42, 255), width=8)
    draw_centered(d, 38, "EXIT", load_font(124, bold=True), red, W)
    # Left and right chevrons
    d.polygon([(46, 110), (88, 78), (88, 142)], fill=red)
    d.polygon([(W - 46, 110), (W - 88, 78), (W - 88, 142)], fill=red)
    img.save(OUT / "fste_exit_sign.png")


def make_purdue_art_1():
    """Stylized Purdue Bell Tower architectural poster."""
    W, H = 1000, 680
    img = Image.new("RGBA", (W, H), (244, 238, 224, 255))
    d = ImageDraw.Draw(img)
    gold = (198, 156, 62, 255)
    brick = (138, 52, 36, 255)
    dark = (32, 34, 38, 255)
    sky = (62, 86, 112, 255)
    d.rectangle([26, 26, W - 26, H - 26], outline=dark, width=6)
    d.rectangle([48, 48, W - 48, H - 154], fill=sky)
    # Sunburst gold arch
    d.ellipse([270, 96, 730, 556], fill=(224, 184, 92, 255))
    d.ellipse([320, 146, 680, 506], fill=(238, 210, 138, 255))
    # Lawn band
    d.rectangle([48, 462, W - 48, H - 154], fill=(64, 96, 66, 255))
    # Stylized Bell Tower silhouette
    d.rectangle([456, 180, 544, 486], fill=brick)
    d.rectangle([444, 456, 556, 496], fill=(224, 212, 188, 255))
    d.rectangle([466, 142, 534, 184], fill=(224, 212, 188, 255))
    d.polygon([(460, 144), (500, 82), (540, 144)], fill=dark)
    # Clock faces
    d.ellipse([482, 206, 518, 242], fill=(246, 242, 232, 255), outline=dark, width=3)
    for yy in range(266, 430, 34):
        d.rectangle([486, yy, 514, yy + 20], fill=(38, 44, 52, 255))
    draw_centered(d, H - 134, "PURDUE UNIVERSITY", load_font(48, bold=True, serif=True), dark, W)
    draw_centered(d, H - 76, "WEST LAFAYETTE, INDIANA  •  FOUNDED 1869", load_font(24, bold=True), gold, W)
    img.save(OUT / "fste_titan_club_art.png")


def make_purdue_art_2():
    """Stylized First Street Towers gable architectural print."""
    W, H = 1000, 680
    img = Image.new("RGBA", (W, H), (242, 238, 228, 255))
    d = ImageDraw.Draw(img)
    gold = (196, 154, 62, 255)
    brick = (132, 48, 34, 255)
    stone = (224, 212, 188, 255)
    dark = (34, 36, 40, 255)
    d.rectangle([26, 26, W - 26, H - 26], outline=gold, width=6)
    d.rectangle([50, 50, W - 50, H - 150], fill=(42, 54, 68, 255))
    # Stylized symmetrical brick wings & limestone central bow tower
    d.rectangle([120, 210, 880, 500], fill=brick)
    d.polygon([(120, 210), (225, 118), (330, 210)], fill=brick)
    d.polygon([(670, 210), (775, 118), (880, 210)], fill=brick)
    d.polygon([(390, 196), (500, 100), (610, 196)], fill=brick)
    # Limestone raking lines & central bow
    d.line([(120, 210), (225, 118), (330, 210)], fill=stone, width=6)
    d.line([(670, 210), (775, 118), (880, 210)], fill=stone, width=6)
    d.line([(390, 196), (500, 100), (610, 196)], fill=stone, width=6)
    d.rectangle([422, 196, 578, 434], fill=stone)
    for wx in [442, 512]:
        for wy in [214, 272, 330, 386]:
            d.rectangle([wx, wy, wx + 46, wy + 40], fill=(64, 92, 118, 255))
    # Ground arcade arch
    d.rectangle([380, 434, 620, 500], fill=brick)
    d.pieslice([436, 444, 564, 544], 180, 360, fill=stone)
    d.rectangle([450, 464, 550, 500], fill=(34, 42, 52, 255))
    # Wing windows
    for wx in [156, 212, 268, 696, 752, 808]:
        for wy in [236, 294, 352, 410]:
            d.rectangle([wx, wy, wx + 28, wy + 38], fill=(64, 92, 118, 255), outline=stone, width=3)
    d.rectangle([50, 496, W - 50, H - 150], fill=(72, 102, 68, 255))
    draw_centered(d, H - 130, "FIRST STREET TOWERS", load_font(46, bold=True, serif=True), dark, W)
    draw_centered(d, H - 72, "TITAN CLUB  •  EST. 2009  •  PURDUE UNIVERSITY", load_font(23, bold=True), gold, W)
    img.save(OUT / "fste_campus_art_2.png")


def make_rug_pattern():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (58, 60, 66, 255))
    d = ImageDraw.Draw(img)
    # Subtle woven stripes
    for y in range(0, H, 6):
        c = 62 if (y // 6) % 2 == 0 else 52
        d.line([(0, y), (W, y)], fill=(c, c + 2, c + 6, 255), width=2)
    for x in range(0, W, 12):
        c = 56 if (x // 12) % 2 == 0 else 64
        d.line([(x, 0), (x, H)], fill=(c, c + 1, c + 4, 80), width=1)
    # Warm cream & Purdue gold double border
    d.rectangle([36, 36, W - 36, H - 36], outline=(218, 206, 182, 255), width=18)
    d.rectangle([72, 72, W - 72, H - 72], outline=(192, 152, 68, 255), width=10)
    d.rectangle([104, 104, W - 104, H - 104], outline=(146, 138, 124, 255), width=4)
    # Subtle inner geometric diamond lattice
    step = 128
    for gx in range(160, W - 160, step):
        for gy in range(160, H - 160, step):
            pts = [(gx, gy - 44), (gx + 44, gy), (gx, gy + 44), (gx - 44, gy)]
            d.polygon(pts, outline=(108, 104, 96, 180), width=3)
    img.save(OUT / "fste_rug_pattern.png")


def make_monitor_ui():
    """Crisp Purdue IT / Brightspace student desktop UI screen (for lobby desk, computer lab & suite desks!)."""
    W, H = 960, 560
    img = Image.new("RGBA", (W, H), (22, 26, 34, 255))
    d = ImageDraw.Draw(img)
    gold = (207, 168, 82, 255)
    ivory = (244, 242, 236, 255)
    # Top Purdue Brightspace nav bar
    d.rectangle([0, 0, W, 62], fill=(20, 20, 22, 255))
    d.rectangle([0, 58, W, 64], fill=gold)
    d.text((28, 16), "PURDUE", font=load_font(28, bold=True, serif=True), fill=gold)
    d.text((178, 20), "Brightspace  ·  First Street Towers Portal", font=load_font(22, bold=True), fill=ivory)
    d.rectangle([W - 180, 14, W - 26, 48], fill=(48, 56, 68, 255), outline=gold, width=2)
    d.text((W - 158, 21), "BOILER UP", font=load_font(18, bold=True), fill=gold)
    # Left sidebar menu
    d.rectangle([0, 64, 210, H - 38], fill=(30, 34, 42, 255))
    for i, item in enumerate(("Dashboard", "ME 270 Statics", "CS 159 C Prog", "MA 265 Linear", "FSTE Dining", "Calendar")):
        yy = 90 + i * 56
        if i == 0:
            d.rectangle([14, yy - 6, 196, yy + 36], fill=(56, 48, 30, 255), outline=gold, width=2)
        d.text((28, yy + 4), item, font=load_font(19, bold=(i == 0)), fill=gold if i == 0 else (210, 214, 220, 255))
    # Main content cards (2x2 grid)
    cards = [
        (234, 88, 575, 290, "ME 270 • STATICS", "HW 7: Truss Equilibrium — Due Fri", (52, 84, 120, 255)),
        (595, 88, 936, 290, "CS 159 • LAB 09", "Pointers & Arrays — Score: 98%", (46, 102, 74, 255)),
        (234, 310, 575, 502, "MA 265 • LINEAR ALG", "Eigenvalues & Projections", (124, 62, 46, 255)),
        (595, 310, 936, 502, "FSTE RESIDENCE", "Titan Club Study Night · 7:00 PM", (132, 102, 38, 255)),
    ]
    for x0, y0, x1, y1, title, sub, col in cards:
        d.rectangle([x0, y0, x1, y1], fill=(242, 244, 247, 255), outline=(180, 184, 192, 255), width=2)
        d.rectangle([x0, y0, x1, y0 + 54], fill=col)
        d.text((x0 + 16, y0 + 15), title, font=load_font(20, bold=True), fill=ivory)
        d.text((x0 + 16, y0 + 72), sub, font=load_font(15, bold=True), fill=(36, 40, 48, 255))
        for r in range(3):
            d.rectangle([x0 + 16, y0 + 112 + r * 24, x1 - 40 - r * 35, y0 + 124 + r * 24], fill=(208, 212, 220, 255))
    # Bottom taskbar
    d.rectangle([0, H - 38, W, H], fill=(16, 18, 24, 255))
    d.text((22, H - 29), "Purdue ITAP Workstation  •  1230 W. First St.", font=load_font(16, bold=False), fill=(180, 184, 192, 255))
    img.save(OUT / "fste_monitor_ui.png")


def make_tv_campus():
    """Crisp Purdue Boilermakers / First Street Towers digital welcome screen for Titan Club TV."""
    W, H = 1280, 720
    img = Image.new("RGBA", (W, H), (20, 22, 28, 255))
    d = ImageDraw.Draw(img)
    gold = (207, 168, 82, 255)
    ivory = (244, 240, 232, 255)
    # Stylized geometric gold-and-black Boilermaker campus broadcast banner
    d.rectangle([28, 28, W - 28, H - 28], outline=gold, width=6)
    d.rectangle([48, 48, W - 48, 158], fill=(32, 28, 20, 255), outline=gold, width=2)
    draw_centered(d, 78, "PURDUE UNIVERSITY  •  FIRST STREET TOWERS", load_font(36, bold=True, serif=True), gold, W)
    # Center sports / campus feature graphic
    d.rectangle([76, 192, 760, 560], fill=(38, 54, 74, 255), outline=gold, width=3)
    d.ellipse([278, 228, 558, 508], fill=(214, 174, 82, 255))
    d.rectangle([386, 268, 450, 500], fill=(138, 50, 34, 255))
    d.polygon([(380, 270), (418, 216), (456, 270)], fill=(24, 26, 30, 255))
    d.rectangle([76, 488, 760, 560], fill=(22, 24, 28, 230))
    d.text((104, 510), "BOILERMAKERS LIVE  •  PURDUE CAMPUS", font=load_font(24, bold=True), fill=ivory)
    # Right schedule panel
    d.rectangle([792, 192, W - 76, 560], fill=(30, 34, 42, 255), outline=(92, 86, 72, 255), width=2)
    d.text((820, 216), "EAST TOWER EVENTS", font=load_font(26, bold=True), fill=gold)
    d.line([820, 258, W - 104, 258], fill=gold, width=3)
    events = [
        ("6:00 PM", "Titan Club Billiards"),
        ("7:30 PM", "2F Bow Study Group"),
        ("9:00 PM", "Movie Night Lounge"),
        ("ALL DAY", "Free 1F Laundry"),
    ]
    for i, (tm, ev) in enumerate(events):
        yy = 286 + i * 64
        d.text((820, yy), tm, font=load_font(20, bold=True), fill=gold)
        d.text((942, yy), ev, font=load_font(20, bold=False), fill=ivory)
    draw_centered(d, 610, "HAIL PURDUE!   •   TITAN CLUB LOUNGE   •   CHANNEL 04", load_font(30, bold=True), ivory, W)
    img.save(OUT / "fste_tv_campus.png")


def make_sheet_music():
    """Crisp printed musical staff & notes score for Music Practice Suite upright piano."""
    W, H = 960, 620
    img = Image.new("RGBA", (W, H), (248, 244, 234, 255))
    d = ImageDraw.Draw(img)
    ink = (26, 26, 30, 255)
    # Center fold line (open two-page music book)
    d.line([(W // 2, 16), (W // 2, H - 16)], fill=(195, 190, 178, 255), width=4)
    d.rectangle([14, 14, W - 14, H - 14], outline=(180, 174, 160, 255), width=3)
    # Page titles
    d.text((135, 34), "HAIL PURDUE!", font=load_font(30, bold=True, serif=True), fill=ink)
    d.text((590, 34), "ALLEGRO MODERATO", font=load_font(24, bold=True, serif=True), fill=ink)
    # Draw 4 grand-staff systems per page with barlines, clefs, noteheads, stems & beams
    for page_x in (44, W // 2 + 32):
        pw = W // 2 - 76
        for sys_i in range(4):
            y0 = 96 + sys_i * 124
            for staff_off in (0, 48):
                for ln in range(5):
                    yy = y0 + staff_off + ln * 8
                    d.line([(page_x, yy), (page_x + pw, yy)], fill=ink, width=2)
            # Left brace & barlines
            d.line([(page_x, y0), (page_x, y0 + 80)], fill=ink, width=4)
            for bx in (page_x + pw // 3, page_x + 2 * pw // 3, page_x + pw):
                d.line([(bx, y0), (bx, y0 + 80)], fill=ink, width=2)
            # Rhythmic notes with stems & beams
            for ni in range(10):
                nx = page_x + 28 + ni * ((pw - 42) // 10)
                ny_t = y0 + 8 + ((ni * 7 + sys_i * 3) % 5) * 6
                ny_b = y0 + 52 + ((ni * 5 + sys_i * 2) % 4) * 6
                d.ellipse([nx - 5, ny_t - 4, nx + 5, ny_t + 4], fill=ink)
                d.line([(nx + 5, ny_t), (nx + 5, ny_t - 24)], fill=ink, width=2)
                d.ellipse([nx - 5, ny_b - 4, nx + 5, ny_b + 4], fill=ink)
                d.line([(nx - 5, ny_b), (nx - 5, ny_b + 22)], fill=ink, width=2)
                if ni % 2 == 1:
                    prev_x = page_x + 28 + (ni - 1) * ((pw - 42) // 10)
                    d.line([(prev_x + 5, ny_t - 24), (nx + 5, ny_t - 24)], fill=ink, width=4)
    img.save(OUT / "fste_sheet_music.png")


def make_whiteboard_notes():
    """Crisp collegiate dry-erase study whiteboard with equations & diagrams."""
    W, H = 1280, 640
    img = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(img)
    blue = (28, 72, 152, 255)
    red = (176, 36, 36, 255)
    green = (32, 118, 62, 255)
    black = (36, 38, 44, 255)
    d.rectangle([10, 10, W - 10, H - 10], outline=(196, 200, 208, 255), width=6)
    d.text((54, 42), "ME 270 / MA 265 STUDY SESSION  —  FSTE ACTIVITY ROOM", font=load_font(32, bold=True), fill=blue)
    d.line([(54, 92), (W - 54, 92)], fill=blue, width=3)
    # Left column: Equilibrium equations
    d.text((64, 126), "1. Static Equilibrium:", font=load_font(28, bold=True), fill=black)
    d.text((92, 174), "ΣFx = 0    ΣFy = 0    ΣMz = 0", font=load_font(30, bold=False), fill=blue)
    d.text((64, 244), "2. Beam Bending Stress:", font=load_font(28, bold=True), fill=black)
    d.text((92, 294), "σ = - M · y / I       I = b h³ / 12", font=load_font(30, bold=False), fill=red)
    d.text((64, 372), "3. Eigenvalue Problem:", font=load_font(28, bold=True), fill=black)
    d.text((92, 422), "det(A - λI) = 0   ⇒   Av = λv", font=load_font(30, bold=False), fill=green)
    d.text((64, 512), "Exam Review: Thu 7:00 PM @ 2F West Bow Lounge!", font=load_font(26, bold=True), fill=red)
    # Right column: Truss diagram
    d.rectangle([760, 130, 1210, 490], outline=(210, 214, 220, 255), width=3)
    pts = [(820, 410), (985, 210), (1150, 410), (985, 410)]
    d.line([pts[0], pts[1], pts[2], pts[0]], fill=blue, width=6)
    d.line([pts[1], pts[3]], fill=blue, width=5)
    for px, py in pts:
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=red)
    d.line([(985, 148), (985, 200)], fill=red, width=6)
    d.text((1000, 152), "P = 12 kN", font=load_font(26, bold=True), fill=red)
    d.text((885, 434), "L = 6.0 m", font=load_font(24, bold=True), fill=green)
    img.save(OUT / "fste_whiteboard_notes.png")


if __name__ == "__main__":
    make_bronze_plaque()
    make_portal_header()
    make_lobby_welcome()
    make_laundry_sign()
    make_music_sign()
    make_exit_sign()
    make_purdue_art_1()
    make_purdue_art_2()
    make_rug_pattern()
    make_monitor_ui()
    make_tv_campus()
    make_sheet_music()
    make_whiteboard_notes()
    print("FSTE_TEXTURES_GENERATED", sorted(p.name for p in OUT.glob("*.png")))
