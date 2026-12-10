#!/usr/bin/env python3
"""Generate 16 crisp 2x-supersampled RGBA procedural textures for
Riverside Covenant Church (massing_riverside_covenannt_church_3a60684)."""

import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_riverside_covenannt_church_3a60684/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=False, serif=False):
    candidates = []
    if serif and bold:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
    elif serif:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    elif bold:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    else:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save_2x(img, name, w, h):
    out = img.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
    out.save(os.path.join(OUT_DIR, name), "PNG")


def centered(draw, cx, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text((cx - tw // 2, y), text, font=font, fill=fill)


def make_exterior_wall_sign():
    """Matches gsv_05 & gsv_08 crisp white rectangular wall sign on NE-North brick bay."""
    W, H = 2048, 1280
    img = Image.new("RGBA", (W, H), (244, 243, 238, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, W - 28, H - 28], outline=(112, 124, 138, 255), width=10)
    # Stylized blue-slate tree/river emblem at top center (matching gsv_05)
    cx, cy = W // 2, 340
    # River wave arcs
    for dy, rad, col in [(135, 190, (74, 110, 142, 255)), (175, 155, (112, 146, 174, 255))]:
        d.arc([cx - rad, cy + dy - 42, cx + rad, cy + dy + 42], 195, 345, fill=col, width=18)
    # Stylized tree canopy & trunk
    d.polygon([(cx, cy - 220), (cx - 115, cy - 15), (cx + 115, cy - 15)], fill=(86, 108, 124, 255))
    d.ellipse([cx - 125, cy - 190, cx + 125, cy + 40], fill=(92, 114, 132, 255))
    d.ellipse([cx - 88, cy - 225, cx + 88, cy - 30], fill=(108, 130, 148, 255))
    d.rectangle([cx - 18, cy - 10, cx + 18, cy + 125], fill=(78, 88, 96, 255))
    # Subtle cross negative space in tree
    d.rectangle([cx - 11, cy - 165, cx + 11, cy + 10], fill=(244, 243, 238, 255))
    d.rectangle([cx - 58, cy - 118, cx + 58, cy - 96], fill=(244, 243, 238, 255))
    # Typography
    centered(d, W // 2, 575, "Riverside", get_font(220, bold=False, serif=True), (56, 70, 86, 255))
    d.line([360, 835, W - 360, 835], fill=(122, 142, 158, 255), width=6)
    centered(d, W // 2, 868, "COVENANT CHURCH", get_font(96, bold=True), (72, 88, 104, 255))
    centered(d, W // 2, 1020, "Loving God  •  Loving Others  •  Serving West Lafayette", get_font(56, serif=True), (98, 110, 122, 255))
    centered(d, W // 2, 1118, "SUNDAY WORSHIP 10:00 AM   |   1850 WOODLAND AVE", get_font(48, bold=True), (82, 98, 114, 255))
    save_2x(img, "ext_riverside_wall_sign.png", 1024, 640)


def make_ramp_access_sign():
    """Matches small white RAMP ACCESS sign on NE brick corner (gsv_04 & gsv_07)."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (246, 246, 242, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([22, 22, W - 22, H - 22], outline=(50, 74, 112, 255), width=16)
    centered(d, W // 2, 105, "RAMP", get_font(170, bold=True), (34, 58, 98, 255))
    centered(d, W // 2, 305, "ACCESS", get_font(155, bold=True), (34, 58, 98, 255))
    # Left-pointing arrow toward East/South ramp
    d.line([230, 565, 790, 565], fill=(34, 58, 98, 255), width=28)
    d.polygon([(195, 565), (320, 485), (320, 645)], fill=(34, 58, 98, 255))
    save_2x(img, "ext_ramp_access_sign.png", 512, 384)


def make_ada_parking_sign():
    """Blue accessible parking sign on East brick wall (gsv_07)."""
    W, H = 768, 1024
    img = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([24, 24, W - 24, H - 24], radius=40, fill=(22, 92, 168, 255), outline=(245, 247, 250, 255), width=18)
    centered(d, W // 2, 90, "RESERVED", get_font(86, bold=True), (255, 255, 255, 255))
    centered(d, W // 2, 195, "PARKING", get_font(86, bold=True), (255, 255, 255, 255))
    # Accessible wheelchair icon
    cx, cy = W // 2, 540
    d.ellipse([cx - 42, cy - 175, cx + 42, cy - 91], fill=(255, 255, 255, 255))
    d.arc([cx - 120, cy - 30, cx + 90, cy + 180], 45, 295, fill=(255, 255, 255, 255), width=32)
    d.line([cx - 10, cy - 95, cx - 10, cy + 55], fill=(255, 255, 255, 255), width=34)
    d.line([cx - 10, cy + 45, cx + 115, cy + 45], fill=(255, 255, 255, 255), width=32)
    d.line([cx + 108, cy + 45, cx + 148, cy + 155], fill=(255, 255, 255, 255), width=32)
    centered(d, W // 2, 815, "VAN ACCESSIBLE", get_font(62, bold=True), (255, 255, 255, 255))
    save_2x(img, "ext_ada_parking_sign.png", 384, 512)


def make_street_corner_sign():
    """Lindberg Rd / Woodland Ave plaque & church cornerstone."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (186, 178, 164, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(110, 102, 92, 255), width=10)
    centered(d, W // 2, 70, "RIVERSIDE COVENANT CHURCH", get_font(54, bold=True, serif=True), (54, 48, 42, 255))
    centered(d, W // 2, 170, "DEDICATED TO THE GLORY OF GOD", get_font(42, serif=True), (72, 66, 58, 255))
    centered(d, W // 2, 275, "1850 WOODLAND AVENUE  •  WEST LAFAYETTE", get_font(38, bold=True), (72, 66, 58, 255))
    centered(d, W // 2, 365, "A.D.  1966", get_font(56, bold=True, serif=True), (54, 48, 42, 255))
    save_2x(img, "ext_cornerstone_plaque.png", 512, 256)


def make_sanctuary_projection():
    """Warm sanctuary welcome slide on chancel projection screen."""
    W, H = 2048, 1280
    img = Image.new("RGBA", (W, H), (26, 44, 66, 255))
    d = ImageDraw.Draw(img)
    # Soft gradient bands
    for y in range(H):
        t = y / H
        r = int(24 + 28 * t)
        g = int(42 + 44 * t)
        b = int(66 + 48 * t)
        d.line([0, y, W, y], fill=(r, g, b, 255))
    # Subtle golden accent frame
    d.rectangle([60, 60, W - 60, H - 60], outline=(214, 184, 120, 220), width=8)
    # Cross watermark
    cx = W // 2
    d.rectangle([cx - 16, 125, cx + 16, 360], fill=(228, 198, 134, 240))
    d.rectangle([cx - 88, 195, cx + 88, 227], fill=(228, 198, 134, 240))
    centered(d, cx, 415, "WELCOME TO", get_font(76, bold=True), (222, 198, 146, 255))
    centered(d, cx, 520, "Riverside Covenant Church", get_font(132, bold=True, serif=True), (250, 247, 238, 255))
    d.line([420, 710, W - 420, 710], fill=(214, 184, 120, 220), width=6)
    centered(d, cx, 760, "\"Love the Lord your God with all your heart,", get_font(62, serif=True), (232, 238, 244, 255))
    centered(d, cx, 845, "and love your neighbor as yourself.\"", get_font(62, serif=True), (232, 238, 244, 255))
    centered(d, cx, 955, "MATTHEW 22:37–39", get_font(48, bold=True), (214, 184, 120, 255))
    centered(d, cx, 1085, "Sunday Worship 10:00 AM   •   Fellowship Coffee Hour 11:15 AM   •   Nursery & Youth Downstairs", get_font(40), (206, 218, 230, 255))
    save_2x(img, "int_sanctuary_screen.png", 1024, 640)


def make_narthex_ministries_board():
    """Cork & framed ministries bulletin board for the Split-Foyer Narthex."""
    W, H = 2048, 1280
    img = Image.new("RGBA", (W, H), (176, 132, 86, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 170], fill=(42, 62, 84, 255))
    centered(d, W // 2, 42, "RIVERSIDE MINISTRIES & COMMUNITY LIFE", get_font(72, bold=True), (246, 242, 230, 255))
    cards = [
        (75, 220, 645, 700, (248, 245, 236, 255), (42, 76, 114, 255), "SUNDAY WORSHIP", [
            "10:00 AM  Main Sanctuary",
            "11:15 AM  Fellowship Coffee",
            "09:00 AM  Adult Bible Study",
            "Nursery Open (Lower Level)",
        ]),
        (715, 220, 1330, 700, (246, 250, 244, 255), (56, 104, 72, 255), "PURDUE STUDENT FELLOWSHIP", [
            "Wednesdays 6:30 PM Dinner",
            "Small Groups & Study Nights",
            "Ride Share from Campus",
            "Welcome Boilermakers!",
        ]),
        (1395, 220, 1975, 700, (252, 246, 240, 255), (146, 74, 48, 255), "OUTREACH & CARE", [
            "Food Pantry: 2nd Saturday",
            "Community Meal Ministry",
            "Choir Rehearsal: Thu 7 PM",
            "Prayer Chain & Care Team",
        ]),
        (75, 755, 980, 1215, (244, 247, 252, 255), (66, 86, 118, 255), "LOWER LEVEL ROOM GUIDE", [
            "West Stairs -> Fellowship Hall & Warming Kitchen",
            "South Wing -> Youth & Adult Sunday School",
            "East Wing  -> Children's Nursery & Restrooms",
        ]),
        (1045, 755, 1975, 1215, (250, 246, 236, 255), (118, 86, 44, 255), "CHURCH OFFICE & PASTORAL CARE", [
            "Office Hours: Tue–Fri  9:00 AM – 3:00 PM",
            "1850 Woodland Ave, West Lafayette, IN 47906",
            "Accessible Ramp Entry at Southeast Door",
        ]),
    ]
    for x0, y0, x1, y1, bg, hdr, title, lines in cards:
        d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=bg, outline=(92, 72, 50, 255), width=6)
        d.rounded_rectangle([x0, y0, x1, y0 + 82], radius=12, fill=hdr)
        centered(d, (x0 + x1) // 2, y0 + 18, title, get_font(40, bold=True), (255, 255, 255, 255))
        yy = y0 + 114
        for ln in lines:
            d.text((x0 + 34, yy), "• " + ln, font=get_font(34), fill=(44, 48, 54, 255))
            yy += 74
        # Pushpin
        d.ellipse([(x0 + x1) // 2 - 14, y0 + 8, (x0 + x1) // 2 + 14, y0 + 36], fill=(196, 56, 48, 255))
    save_2x(img, "int_ministries_board.png", 1024, 640)


def make_hymnal_sheet():
    """Open hymnal / piano sheet music pages."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (248, 243, 230, 255))
    d = ImageDraw.Draw(img)
    d.line([W // 2, 16, W // 2, H - 16], fill=(180, 168, 146, 255), width=8)
    for px in (44, W // 2 + 44):
        centered(d, px + 210, 34, "GREAT IS THY FAITHFULNESS", get_font(28, bold=True, serif=True), (42, 38, 34, 255))
        for st in range(4):
            y0 = 108 + st * 155
            for s in range(5):
                d.line([px, y0 + s * 16, px + 425, y0 + s * 16], fill=(72, 68, 62, 255), width=2)
            for n in range(9):
                nx = px + 36 + n * 44
                ny = y0 + ((n * 3 + st * 2) % 5) * 14
                d.ellipse([nx - 7, ny - 5, nx + 7, ny + 5], fill=(28, 26, 24, 255))
                d.line([nx + 6, ny, nx + 6, ny - 34], fill=(28, 26, 24, 255), width=3)
    save_2x(img, "int_hymnal_sheet.png", 512, 384)


def make_sanctuary_art_banner():
    """Vertical woven liturgical sanctuary wall banner (warm gold/teal/cream)."""
    W, H = 768, 1536
    img = Image.new("RGBA", (W, H), (38, 72, 92, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, W - 28, H - 28], outline=(218, 184, 112, 255), width=14)
    d.rectangle([52, 52, W - 52, H - 52], outline=(168, 198, 206, 200), width=6)
    cx = W // 2
    # Sunburst / chalice / dove motif
    d.ellipse([cx - 170, 165, cx + 170, 505], fill=(56, 98, 118, 255), outline=(218, 184, 112, 255), width=10)
    d.rectangle([cx - 18, 215, cx + 18, 455], fill=(238, 216, 158, 255))
    d.rectangle([cx - 95, 290, cx + 95, 326], fill=(238, 216, 158, 255))
    centered(d, cx, 610, "GRACE", get_font(104, bold=True, serif=True), (246, 238, 218, 255))
    centered(d, cx, 765, "PEACE", get_font(104, bold=True, serif=True), (218, 184, 112, 255))
    centered(d, cx, 920, "HOPE", get_font(104, bold=True, serif=True), (246, 238, 218, 255))
    # Stylized wheat / river waves below
    for dy in (1140, 1215, 1290):
        d.arc([130, dy, W - 130, dy + 110], 195, 345, fill=(184, 212, 222, 255), width=16)
    save_2x(img, "int_liturgical_banner.png", 384, 768)


def make_fellowship_banner():
    """Fellowship Hall horizontal welcome banner."""
    W, H = 2048, 768
    img = Image.new("RGBA", (W, H), (242, 236, 222, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([26, 26, W - 26, H - 26], outline=(76, 102, 84, 255), width=14)
    d.rectangle([48, 48, W - 48, H - 48], outline=(186, 146, 82, 255), width=6)
    centered(d, W // 2, 120, "RIVERSIDE FELLOWSHIP HALL", get_font(118, bold=True, serif=True), (52, 74, 62, 255))
    d.line([340, 300, W - 340, 300], fill=(186, 146, 82, 255), width=6)
    centered(d, W // 2, 360, "\"They broke bread in their homes and ate together", get_font(62, serif=True), (78, 70, 58, 255))
    centered(d, W // 2, 445, "with glad and sincere hearts.\"  — Acts 2:46", get_font(62, serif=True), (78, 70, 58, 255))
    centered(d, W // 2, 585, "COFFEE HOUR   •   POTLUCK DINNERS   •   COMMUNITY GATHERINGS", get_font(46, bold=True), (86, 108, 92, 255))
    save_2x(img, "int_fellowship_banner.png", 1024, 384)


def make_kitchen_duty_chart():
    """Church warming kitchen cleanliness & food safety chart."""
    W, H = 1024, 1280
    img = Image.new("RGBA", (W, H), (248, 250, 252, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 175], fill=(48, 86, 114, 255))
    centered(d, W // 2, 34, "FELLOWSHIP KITCHEN", get_font(66, bold=True), (255, 255, 255, 255))
    centered(d, W // 2, 110, "CLEANUP & HOSPITALITY CHECKLIST", get_font(36, bold=True), (214, 232, 244, 255))
    items = [
        "1. Wash, rinse & sanitize all dishes in 3-bay sink",
        "2. Wipe stainless prep island & serving counters",
        "3. Empty coffee urns & turn off warming plates",
        "4. Verify range burners & oven controls are OFF",
        "5. Label & date leftover food in refrigerator",
        "6. Sweep kitchen tile floor & replace trash liners",
        "7. Lock serving pass-through shutter after event",
    ]
    y = 240
    for txt in items:
        d.rounded_rectangle([54, y, 108, y + 54], radius=8, outline=(48, 86, 114, 255), width=6)
        d.line([66, y + 28, 80, y + 42, 100, y + 14], fill=(46, 134, 78, 255), width=7)
        d.text((134, y + 6), txt, font=get_font(34), fill=(36, 44, 52, 255))
        y += 136
    save_2x(img, "int_kitchen_checklist.png", 512, 640)


def make_classroom_whiteboard():
    """Adult & Youth Sunday School Bible Study whiteboard."""
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(168, 176, 184, 255), width=12)
    d.text((84, 65), "SUNDAY SCHOOL  •  THE BOOK OF PSALMS", font=get_font(68, bold=True), fill=(34, 68, 128, 255))
    d.line([84, 155, 1680, 155], fill=(34, 68, 128, 255), width=6)
    d.text((84, 200), "Today's Study: Psalm 1 — \"Planted by Streams of Water\"", font=get_font(54, bold=True), fill=(36, 108, 66, 255))
    bullets = [
        "1. Delight & Meditation: Rooted in Scripture daily",
        "2. Community Life: Growing together in West Lafayette",
        "3. Discussion Questions:",
        "     • What does a 'tree planted by streams' look like today?",
        "     • How can our small group serve our neighbors this month?",
    ]
    y = 305
    for b in bullets:
        d.text((100, y), b, font=get_font(46), fill=(44, 48, 56, 255))
        y += 96
    # Right side diagram box
    d.rounded_rectangle([1460, 210, 1965, 920], radius=24, fill=(238, 245, 252, 255), outline=(66, 110, 156, 255), width=6)
    centered(d, 1712, 248, "UPCOMING DATES", get_font(44, bold=True), (34, 68, 128, 255))
    for idx, line in enumerate(["Oct 12: Fall Potluck", "Oct 19: Youth Retreat", "Oct 26: Hymn Sing", "Nov 02: Food Drive", "Nov 16: Thanksgiving"]):
        d.text((1505, 345 + idx * 102), "• " + line, font=get_font(38), fill=(48, 60, 74, 255))
    save_2x(img, "int_classroom_whiteboard.png", 1024, 512)


def make_nursery_mural():
    """Warm playful Noah's Ark / rainbow storybook mural for the Children's Nursery."""
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (222, 240, 250, 255))
    d = ImageDraw.Draw(img)
    # Soft rolling hills
    d.ellipse([-200, 620, 1200, 1300], fill=(142, 196, 124, 255))
    d.ellipse([820, 580, 2300, 1350], fill=(122, 182, 108, 255))
    # Rainbow arcs
    colors = [
        (228, 108, 96, 255),
        (242, 168, 86, 255),
        (244, 218, 104, 255),
        (124, 194, 132, 255),
        (106, 168, 218, 255),
    ]
    for i, col in enumerate(colors):
        r = 680 - i * 44
        d.arc([W // 2 - r, 110 + i * 44, W // 2 + r, 110 + i * 44 + 2 * r], 185, 355, fill=col, width=42)
    # Smiling sun
    d.ellipse([160, 100, 350, 290], fill=(252, 216, 94, 255))
    # Little wooden ark on hill
    d.pieslice([760, 490, 1290, 820], 0, 180, fill=(162, 108, 64, 255))
    d.rectangle([860, 520, 1190, 655], fill=(224, 186, 128, 255), outline=(126, 82, 46, 255), width=8)
    d.polygon([(830, 525), (1025, 425), (1220, 525)], fill=(186, 86, 72, 255))
    # Friendly clouds
    for cx, cy in [(1640, 180), (1740, 165), (1820, 190), (540, 220), (620, 205)]:
        d.ellipse([cx - 75, cy - 48, cx + 75, cy + 48], fill=(255, 255, 255, 255))
    centered(d, W // 2, 850, "RIVERSIDE KIDS NURSERY  •  JESUS LOVES THE LITTLE CHILDREN", get_font(54, bold=True), (48, 78, 62, 255))
    save_2x(img, "int_nursery_mural.png", 1024, 512)


def make_pastor_diploma():
    """Framed seminary degree & ordination certificate for Pastor's Study."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (246, 240, 224, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, W - 28, H - 28], outline=(62, 52, 42, 255), width=12)
    d.rectangle([48, 48, W - 48, H - 48], outline=(176, 142, 74, 255), width=6)
    centered(d, W // 2, 100, "NORTH PARK THEOLOGICAL SEMINARY", get_font(44, bold=True, serif=True), (46, 40, 34, 255))
    centered(d, W // 2, 185, "Master of Divinity", get_font(76, bold=True, serif=True), (36, 56, 86, 255))
    centered(d, W // 2, 310, "Evangelical Covenant Church Ordination", get_font(38, serif=True), (72, 64, 54, 255))
    d.line([210, 420, W - 210, 420], fill=(166, 134, 72, 255), width=4)
    centered(d, W // 2, 465, "Awarded with Honors in Pastoral Ministry", get_font(34, serif=True), (72, 64, 54, 255))
    # Gold seal
    d.ellipse([W // 2 - 58, 550, W // 2 + 58, 666], fill=(198, 158, 64, 255), outline=(138, 102, 34, 255), width=6)
    save_2x(img, "int_pastor_diploma.png", 512, 384)


def make_laptop_screen():
    """Sermon notes & worship bulletin editor on Pastor's laptop & AV desk."""
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (240, 243, 248, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 62], fill=(42, 62, 88, 255))
    d.text((24, 16), "Riverside Sunday Order of Worship.docx  —  Sermon Notes", font=get_font(28, bold=True), fill=(240, 245, 250, 255))
    # Left sidebar
    d.rectangle([0, 62, 240, H], fill=(224, 230, 238, 255))
    for i, s in enumerate(["1. Prelude", "2. Call to Worship", "3. Opening Hymn", "4. Scripture", "5. Sermon", "6. Communion", "7. Benediction"]):
        d.text((22, 92 + i * 64), s, font=get_font(24, bold=(i == 4)), fill=(38, 52, 72, 255))
    # Main document page
    d.rectangle([280, 92, 980, 608], fill=(255, 255, 255, 255), outline=(196, 204, 214, 255), width=3)
    d.text((320, 128), "Sunday Sermon: Rooted by Living Waters", font=get_font(34, bold=True, serif=True), fill=(32, 48, 70, 255))
    for i in range(9):
        yy = 200 + i * 42
        w_line = 590 if i % 3 != 2 else 420
        d.rectangle([320, yy, 320 + w_line, yy + 14], fill=(168, 178, 190, 255))
    save_2x(img, "int_laptop_screen.png", 512, 320)


def make_av_mixer_screen():
    """Sanctuary sound & projection control monitor."""
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (22, 28, 36, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 56], fill=(38, 48, 62, 255))
    d.text((24, 14), "SANCTUARY AV CONSOLE  •  LIVE AUDIO & SLIDES", font=get_font(28, bold=True), fill=(196, 224, 248, 255))
    # Audio level bars
    labels = ["PULPIT", "PIANO", "CHOIR", "GUITAR", "MAIN L", "MAIN R"]
    heights = [300, 260, 210, 185, 340, 335]
    for i, (lbl, hh) in enumerate(zip(labels, heights)):
        x = 56 + i * 86
        d.rectangle([x, 120, x + 52, 520], fill=(36, 44, 54, 255))
        d.rectangle([x + 6, 520 - hh, x + 46, 514], fill=(64, 196, 112, 255))
        if hh > 280:
            d.rectangle([x + 6, 520 - hh, x + 46, 520 - 270], fill=(232, 184, 58, 255))
        d.text((x - 4, 540), lbl, font=get_font(18, bold=True), fill=(210, 220, 232, 255))
    # Live slide preview
    d.rectangle([590, 120, 974, 385], fill=(32, 56, 84, 255), outline=(214, 184, 120, 255), width=4)
    centered(d, 782, 210, "SLIDE 1: WELCOME", get_font(34, bold=True), (248, 244, 232, 255))
    centered(d, 782, 265, "Riverside Covenant", get_font(28, serif=True), (214, 184, 120, 255))
    d.rounded_rectangle([590, 425, 974, 525], radius=12, fill=(44, 72, 56, 255))
    centered(d, 782, 458, "STREAMING: READY", get_font(30, bold=True), (192, 248, 206, 255))
    save_2x(img, "int_av_monitor.png", 512, 320)


def make_exit_sign():
    """Crisp red-on-white illuminated EXIT sign."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (248, 248, 246, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(188, 32, 28, 255), width=18)
    centered(d, W // 2, 108, "EXIT", get_font(260, bold=True), (206, 28, 24, 255))
    save_2x(img, "int_exit_sign.png", 512, 256)


def make_framed_landscape():
    """Warm Indiana river valley framed painting for Pastor's Study / Narthex."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (186, 212, 232, 255))
    d = ImageDraw.Draw(img)
    # Sky gradient
    for y in range(420):
        t = y / 420
        d.line([0, y, W, y], fill=(int(154 + 86 * t), int(186 + 44 * t), int(218 - 10 * t), 255))
    # Distant rolling Wabash hills
    d.polygon([(0, 420), (260, 320), (580, 370), (880, 310), (W, 390), (W, 560), (0, 560)], fill=(96, 126, 98, 255))
    d.polygon([(0, 470), (340, 410), (720, 455), (W, 420), (W, H), (0, H)], fill=(78, 114, 74, 255))
    # Winding sunlit river
    d.polygon([(460, 455), (560, 455), (710, 768), (220, 768)], fill=(92, 144, 178, 255))
    d.polygon([(485, 465), (535, 465), (565, 768), (370, 768)], fill=(134, 182, 208, 255))
    # Warm autumn trees on banks
    for tx, ty, rad, col in [
        (170, 445, 76, (164, 96, 52, 255)),
        (260, 468, 62, (194, 142, 64, 255)),
        (810, 455, 82, (62, 102, 64, 255)),
        (900, 488, 68, (176, 116, 58, 255)),
    ]:
        d.ellipse([tx - rad, ty - rad, tx + rad, ty + rad], fill=col)
    save_2x(img, "int_wabash_painting.png", 512, 384)


def main():
    make_exterior_wall_sign()
    make_ramp_access_sign()
    make_ada_parking_sign()
    make_street_corner_sign()
    make_sanctuary_projection()
    make_narthex_ministries_board()
    make_hymnal_sheet()
    make_sanctuary_art_banner()
    make_fellowship_banner()
    make_kitchen_duty_chart()
    make_classroom_whiteboard()
    make_nursery_mural()
    make_pastor_diploma()
    make_laptop_screen()
    make_av_mixer_screen()
    make_exit_sign()
    make_framed_landscape()
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".png"))
    print(f"Generated {len(files)} RGBA textures in {OUT_DIR}:")
    for f in files:
        p = os.path.join(OUT_DIR, f)
        im = Image.open(p)
        print(f"  {f:32s} {im.size[0]:4d}x{im.size[1]:4d} {im.mode}")


if __name__ == "__main__":
    main()
