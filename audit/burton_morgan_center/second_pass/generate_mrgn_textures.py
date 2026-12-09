"""
Generate high-resolution procedural RGBA textures for:
  R157 Burton D. Morgan Center for Entrepreneurship (MRGN)
  Asset ID: burton_morgan_center
Outputs PNGs to audit/burton_morgan_center/second_pass/textures/ for packing into .blend.
"""
from __future__ import annotations
import os
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = os.path.join("audit", "burton_morgan_center", "second_pass", "textures")
os.makedirs(TEX_DIR, exist_ok=True)


def _font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _save(img: Image.Image, name: str):
    path = os.path.join(TEX_DIR, name)
    img.convert("RGBA").save(path, "PNG")
    print(f"Saved texture: {path} ({img.size[0]}x{img.size[1]})")


def make_exterior_sign():
    """Architectural brushed-bronze & dark-slate Purdue monument/facade plaque."""
    W, H = 1024, 384
    img = Image.new("RGBA", (W, H), (28, 30, 34, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 3):
        v = 28 + (y % 6)
        d.line([(0, y), (W, y)], fill=(v, v + 2, v + 5, 255), width=1)
    d.rectangle([16, 16, W - 16, H - 16], outline=(198, 166, 108, 255), width=5)
    d.rectangle([28, 28, W - 28, H - 28], outline=(95, 86, 70, 255), width=2)
    d.rectangle([56, 56, 360, 68], fill=(207, 185, 145, 255))
    f_sub = _font(28, bold=True)
    f_main = _font(54, bold=True)
    f_line2 = _font(40, bold=False)
    f_addr = _font(26, bold=False)
    d.text((56, 82), "PURDUE UNIVERSITY  |  DISCOVERY PARK", fill=(207, 185, 145, 255), font=f_sub)
    d.text((56, 138), "BURTON D. MORGAN CENTER", fill=(244, 242, 236, 255), font=f_main)
    d.text((56, 208), "FOR ENTREPRENEURSHIP", fill=(220, 214, 202, 255), font=f_line2)
    d.line([(56, 282), (W - 56, 282)], fill=(120, 110, 92, 255), width=2)
    d.text((56, 302), "1201 MITCH DANIELS BLVD   •   WEST LAFAYETTE, INDIANA", fill=(180, 175, 165, 255), font=f_addr)
    _save(img, "MRGN_Sign_Exterior.png")


def make_dedication_plaque():
    """Lobby dedication architectural bronze & ivory tribute plaque."""
    W, H = 768, 1024
    img = Image.new("RGBA", (W, H), (240, 235, 224, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(182, 152, 98, 255), width=8)
    d.rectangle([42, 42, W - 42, H - 42], outline=(58, 54, 48, 255), width=2)
    px0, py0, px1, py1 = 96, 86, W - 96, 540
    d.rectangle([px0, py0, px1, py1], fill=(28, 33, 42, 255), outline=(185, 156, 102, 255), width=5)
    d.rectangle([px0 + 14, py0 + 14, px1 - 14, py1 - 14], outline=(98, 86, 62, 255), width=2)
    # Refined architectural crest & Discovery Park emblem (no cartoon portrait!)
    cx, cy = (px0 + px1) // 2, (py0 + py1) // 2 - 12
    for r, col, w in [(168, (185, 156, 102, 255), 4), (150, (112, 96, 68, 255), 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)
    # Stylized architectural elevation linework of MRGN clerestory monitor & glass pavilion
    d.line([(cx - 122, cy + 72), (cx + 122, cy + 72)], fill=(207, 185, 145, 255), width=4)
    # West sloped wing silhouette
    d.polygon([(cx - 112, cy + 72), (cx - 112, cy - 4), (cx - 28, cy - 36), (cx - 28, cy + 72)],
              outline=(207, 185, 145, 255), fill=(44, 52, 66, 255))
    # Rooftop clerestory monitor lantern
    d.polygon([(cx - 24, cy - 26), (cx + 52, cy - 86), (cx + 76, cy - 72), (cx + 76, cy - 26)],
              outline=(226, 204, 158, 255), fill=(58, 72, 90, 255))
    # SW glass pavilion grid
    d.rectangle([cx - 32, cy - 26, cx + 82, cy + 72], outline=(235, 224, 198, 255), fill=(48, 62, 78, 255), width=3)
    for gx in range(cx - 12, cx + 80, 22):
        d.line([(gx, cy - 26), (gx, cy + 72)], fill=(185, 165, 122, 255), width=2)
    d.line([(cx - 32, cy + 22), (cx + 82, cy + 22)], fill=(207, 185, 145, 255), width=3)
    # East red-brick accent block
    d.rectangle([cx + 82, cy - 20, cx + 114, cy + 72], outline=(207, 185, 145, 255), fill=(116, 52, 38, 255), width=2)
    d.text((px0 + 118, py1 - 56), "PURDUE DISCOVERY PARK  •  EST. 2004", fill=(207, 185, 145, 255), font=_font(20, bold=True))

    f_t = _font(44, bold=True)
    f_s = _font(29, bold=False)
    f_b = _font(25, bold=False)
    d.text((100, 580), "BURTON D. MORGAN", fill=(28, 30, 36, 255), font=f_t)
    d.text((100, 638), "1916 – 2003  •  BSME '38, HDR '92", fill=(138, 108, 56, 255), font=f_s)
    d.line([(100, 688), (W - 100, 688)], fill=(182, 152, 98, 255), width=3)
    lines = [
        "Founder of 50 enterprises & visionary patron",
        "of Purdue University's Discovery Park.",
        "",
        "Dedicated October 21, 2004 as the gateway",
        "for interdisciplinary innovation, student",
        "venture creation, and Indiana enterprise.",
    ]
    y = 716
    for ln in lines:
        d.text((100, y), ln, fill=(52, 54, 60, 255), font=f_b)
        y += 39
    _save(img, "MRGN_Lobby_Dedication.png")


def make_directory_board():
    """Crisp architectural lobby directory board."""
    W, H = 768, 1024
    img = Image.new("RGBA", (W, H), (30, 34, 40, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 150], fill=(20, 22, 26, 255))
    d.rectangle([0, 146, W, 156], fill=(207, 185, 145, 255))
    f_h = _font(42, bold=True)
    f_sub = _font(24, bold=True)
    f_sec = _font(30, bold=True)
    f_row = _font(26, bold=False)
    d.text((48, 38), "BUILDING DIRECTORY", fill=(248, 246, 240, 255), font=f_h)
    d.text((48, 96), "BURTON D. MORGAN CENTER  •  MRGN", fill=(207, 185, 145, 255), font=f_sub)

    y = 192
    sections = [
        ("FIRST FLOOR  |  LEVEL 1", [
            ("101", "Atrium & Welcome Commons"),
            ("110", "Morgan Café & Espresso Lounge"),
            ("115", "Boardroom & Pitch Suite"),
            ("121", "Morgan Tiered Lecture Hall (78 Seats)"),
            ("127", "Innovation Realization Lab"),
            ("129", "EPICS & Startup Breakout Suites"),
        ]),
        ("SECOND FLOOR  |  LEVEL 2", [
            ("201", "Discovery Park Venture Commons"),
            ("205", "Purdue Foundry Executive Suite"),
            ("210", "Atrium Mezzanine Bridge"),
            ("218", "New Ventures Seminar Studio"),
            ("224", "Entrepreneurs-in-Residence Offices"),
            ("230", "Technology Transfer Initiative"),
        ]),
    ]
    for title, rows in sections:
        d.rectangle([48, y, W - 48, y + 48], fill=(46, 52, 62, 255))
        d.text((64, y + 8), title, fill=(207, 185, 145, 255), font=f_sec)
        y += 66
        for num, desc in rows:
            d.text((64, y), num, fill=(207, 185, 145, 255), font=f_row)
            d.text((150, y), desc, fill=(235, 236, 238, 255), font=f_row)
            d.line([(64, y + 38), (W - 64, y + 38)], fill=(54, 60, 68, 255), width=1)
            y += 50
        y += 26
    _save(img, "MRGN_Directory_Tex.png")


def make_lecture_screen():
    """Crisp high-contrast Purdue Entrepreneurship presentation slide for Room 121."""
    W, H = 1280, 720
    img = Image.new("RGBA", (W, H), (20, 24, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=(207, 185, 145, 255))
    d.rectangle([0, 18, W, 118], fill=(28, 33, 42, 255))
    f_tag = _font(24, bold=True)
    f_h2 = _font(32, bold=True)
    f_body = _font(24, bold=False)
    d.text((54, 34), "PURDUE UNIVERSITY  •  BURTON D. MORGAN CENTER  •  ROOM 121", fill=(207, 185, 145, 255), font=f_tag)
    d.text((54, 66), "Business Model Competition & Venture Launchpad", fill=(246, 246, 244, 255), font=f_h2)

    cards = [
        ("01  IDEATION", "Interdisciplinary Discovery\nPark research & IP vetting", (56, 98, 128)),
        ("02  VALIDATION", "Customer discovery, lean\ncanvas & prototype testing", (158, 126, 68)),
        ("03  VENTURE SCALE", "Purdue Foundry mentoring,\nseed capital & launch", (68, 118, 86)),
    ]
    cy = 165
    for hdr, txt, col in cards:
        d.rounded_rectangle([54, cy, 620, cy + 148], radius=14, fill=(32, 38, 48, 255), outline=col, width=3)
        d.rectangle([54, cy, 72, cy + 148], fill=col)
        d.text((94, cy + 18), hdr, fill=(245, 242, 232, 255), font=f_h2)
        d.text((94, cy + 66), txt, fill=(196, 202, 212, 255), font=f_body)
        cy += 172

    d.rounded_rectangle([660, 165, 1226, 662], radius=14, fill=(28, 34, 44, 255), outline=(80, 90, 108, 255), width=2)
    d.text((696, 192), "VENTURE IMPACT & FUNDING GROWTH", fill=(207, 185, 145, 255), font=f_tag)
    gx0, gy0, gx1, gy1 = 710, 260, 1180, 580
    for i in range(5):
        yy = gy0 + i * (gy1 - gy0) // 4
        d.line([(gx0, yy), (gx1, yy)], fill=(52, 60, 74, 255), width=1)
    bars = [0.22, 0.35, 0.48, 0.64, 0.80, 0.94]
    years = ["2004", "2008", "2012", "2016", "2020", "2025"]
    bw = 48
    pts = []
    f_yr = _font(20, bold=False)
    for idx, val in enumerate(bars):
        bx = gx0 + 20 + idx * 74
        bh = int(val * (gy1 - gy0 - 20))
        d.rectangle([bx, gy1 - bh, bx + bw, gy1], fill=(74, 128, 156, 255))
        pts.append((bx + bw // 2, gy1 - bh - 12))
        d.text((bx - 2, 602), years[idx], fill=(175, 182, 192, 255), font=f_yr)
    d.line(pts, fill=(224, 192, 122, 255), width=5)
    for px, py in pts:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(248, 232, 180, 255))
    _save(img, "MRGN_Lecture_Screen.png")


def make_pitch_screen():
    """Startup pitch & financial dashboard for SE Boardroom & 2F Conference Suite."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (246, 247, 249, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 86], fill=(26, 30, 38, 255))
    d.rectangle([0, 86, W, 94], fill=(207, 185, 145, 255))
    f_h = _font(32, bold=True)
    f_s = _font(22, bold=True)
    f_b = _font(20, bold=False)
    d.text((36, 24), "PURDUE FOUNDRY  |  STARTUP VENTURE REVIEW", fill=(246, 244, 238, 255), font=f_h)
    tiles = [
        ("PRIZE POOL", "$100,000", (175, 138, 66)),
        ("ACTIVE TEAMS", "42", (54, 102, 134)),
        ("PATENTS FILED", "18", (62, 122, 88)),
        ("MENTORS", "65+", (92, 74, 122)),
    ]
    tx = 36
    for lbl, val, col in tiles:
        d.rounded_rectangle([tx, 120, tx + 224, 244], radius=10, fill=(255, 255, 255, 255), outline=(210, 214, 222, 255), width=2)
        d.rectangle([tx, 120, tx + 224, 132], fill=col)
        d.text((tx + 18, 146), lbl, fill=(96, 102, 114, 255), font=f_b)
        d.text((tx + 18, 182), val, fill=(28, 32, 40, 255), font=_font(34, bold=True))
        tx += 242
    boxes = [
        ("PROBLEM & MARKET", "High-impact venture gap\nfor Purdue engineering &\nlife-science IP transfer.\n\n• 42 active student teams\n• $2.4B target market"),
        ("SOLUTION & IP", "Modular pilot prototype\nvalidated in Discovery\nPark research labs.\n\n• 18 provisional patents\n• Lab-tested MVP v2"),
        ("GO-TO-MARKET", "Indiana industry pilot\npartners, SBIR Phase I\n& Foundry seed fund.\n\n• 5 pilot sites signed\n• Q3 commercial launch"),
    ]
    bx = 36
    f_card = _font(19, bold=False)
    for hdr, txt in boxes:
        d.rounded_rectangle([bx, 276, bx + 304, 540], radius=10, fill=(255, 255, 255, 255), outline=(202, 208, 218, 255), width=2)
        d.text((bx + 18, 296), hdr, fill=(44, 78, 106, 255), font=f_s)
        d.line([(bx + 18, 330), (bx + 286, 330)], fill=(207, 185, 145, 255), width=2)
        d.text((bx + 18, 348), txt, fill=(60, 64, 72, 255), font=f_card)
        bx += 324
    _save(img, "MRGN_Pitch_Screen.png")


def make_cafe_menu():
    """Modern dark-slate café menu board for Morgan Café."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (34, 38, 42, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, W - 14, H - 14], outline=(196, 168, 118, 255), width=4)
    f_h = _font(44, bold=True)
    f_c = _font(28, bold=True)
    f_i = _font(24, bold=False)
    d.text((46, 34), "MORGAN CAFÉ", fill=(246, 240, 226, 255), font=f_h)
    d.text((420, 48), "ESPRESSO  •  BAKERY  •  DISCOVERY PARK", fill=(196, 168, 118, 255), font=_font(24, bold=True))
    d.line([(46, 98), (W - 46, 98)], fill=(196, 168, 118, 255), width=2)

    cols = [
        (46, "ESPRESSO & COFFEE", [
            ("House Drip Coffee", "$2.75"),
            ("Caffè Latte / Cappuccino", "$4.50"),
            ("Cold Brew Nitro", "$4.25"),
            ("Chai Tea Latte", "$4.50"),
            ("Matcha Green Tea", "$4.75"),
        ]),
        (540, "BAKERY & GRAB-AND-GO", [
            ("Butter Croissant", "$3.50"),
            ("Blueberry Muffin", "$3.25"),
            ("Artisan Bagel & Spread", "$3.75"),
            ("Greek Yogurt Parfait", "$4.95"),
            ("Turkey & Pesto Panini", "$7.50"),
        ]),
    ]
    for cx, hdr, items in cols:
        d.text((cx, 124), hdr, fill=(196, 168, 118, 255), font=f_c)
        yy = 172
        for nm, pr in items:
            d.text((cx, yy), nm, fill=(235, 236, 238, 255), font=f_i)
            d.text((cx + 370, yy), pr, fill=(207, 185, 145, 255), font=f_i)
            d.line([(cx, yy + 36), (cx + 435, yy + 36)], fill=(58, 64, 72, 255), width=1)
            yy += 58
    _save(img, "MRGN_Cafe_Menu.png")


def make_whiteboard():
    """Dry-erase lean-canvas & system-architecture diagram whiteboard."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(img)
    f_h = _font(28, bold=True)
    f_b = _font(20, bold=False)
    d.text((34, 24), "SPRINT 4 — VENTURE PROTOTYPE ROADMAP", fill=(36, 74, 132, 255), font=f_h)
    d.line([(34, 62), (610, 62)], fill=(36, 74, 132, 255), width=3)
    nodes = [
        (46, 104, 304, 240, (36, 74, 132), "1. SENSOR MODULE", "- Low-power MEMS\n- BLE telemetry\n- CAD Rev B"),
        (372, 104, 636, 240, (32, 118, 72), "2. CLOUD ENGINE", "- Edge ingest API\n- Real-time ML\n- Dashboard UI"),
        (704, 104, 974, 240, (164, 64, 48), "3. PILOT DEPLOY", "- 5 Indiana farms\n- ROI metrics\n- Pitch Deck v3"),
    ]
    for x0, y0, x1, y1, col, hdr, txt in nodes:
        d.rounded_rectangle([x0, y0, x1, y1], radius=12, outline=col, width=4)
        d.text((x0 + 14, y0 + 14), hdr, fill=col, font=_font(20, bold=True))
        d.text((x0 + 14, y0 + 48), txt, fill=(48, 52, 58, 255), font=f_b)
    d.line([(309, 172), (366, 172)], fill=(48, 54, 62, 255), width=4)
    d.polygon([(366, 172), (350, 162), (350, 182)], fill=(48, 54, 62, 255))
    d.line([(641, 172), (698, 172)], fill=(48, 54, 62, 255), width=4)
    d.polygon([(698, 172), (682, 162), (682, 182)], fill=(48, 54, 62, 255))
    stickies = [
        (56, 300, (250, 232, 132), "Customer\nInterviews:\n24 / 30"),
        (246, 300, (186, 232, 198), "Patent\nProvisional\nFiled!"),
        (436, 300, (186, 218, 246), "Demo Day:\nRoom 121\nApr 18"),
        (626, 300, (248, 206, 188), "Budget:\n$12.5K\nRemaining"),
        (816, 300, (230, 210, 246), "Advisor:\nFoundry\nCheck-in"),
    ]
    for sx, sy, col, txt in stickies:
        d.rectangle([sx, sy, sx + 152, sy + 152], fill=col + (255,), outline=(180, 176, 164, 255), width=2)
        d.text((sx + 14, sy + 20), txt, fill=(40, 44, 50, 255), font=f_b)
    d.line([(56, 512), (968, 512)], fill=(80, 88, 98, 255), width=3)
    for i, lbl in enumerate(["W1", "W2", "W3", "W4", "W5", "W6"]):
        xx = 80 + i * 170
        d.ellipse([xx - 8, 504, xx + 8, 520], fill=(36, 74, 132, 255))
        d.text((xx - 14, 526), lbl, fill=(60, 64, 72, 255), font=f_b)
    _save(img, "MRGN_Whiteboard_Tex.png")


def make_modern_rug():
    """Contemporary woven charcoal, warm-stone & Purdue-gold architectural lounge rug."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (222, 218, 210, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 4):
        c = 216 + (y % 8)
        d.line([(0, y), (W, y)], fill=(c, c - 3, c - 8, 255), width=1)
    d.rectangle([18, 18, W - 18, H - 18], outline=(56, 62, 70, 255), width=16)
    d.rectangle([42, 42, W - 42, H - 42], outline=(182, 154, 102, 255), width=5)
    d.rectangle([64, 132, W - 64, 164], fill=(66, 76, 86, 255))
    d.rectangle([64, H - 164, W - 64, H - 132], fill=(66, 76, 86, 255))
    d.rectangle([64, 176, W - 64, 188], fill=(182, 154, 102, 255))
    d.rectangle([64, H - 188, W - 64, H - 176], fill=(182, 154, 102, 255))
    for ix in range(180, W - 140, 160):
        for iy in (300, 468):
            pts = [(ix, iy - 42), (ix + 54, iy), (ix, iy + 42), (ix - 54, iy)]
            d.polygon(pts, outline=(120, 128, 136, 255), width=3)
            pts2 = [(ix, iy - 18), (ix + 24, iy), (ix, iy + 18), (ix - 24, iy)]
            d.polygon(pts2, fill=(186, 160, 114, 255))
    _save(img, "MRGN_Rug_Tex.png")


def make_lecture_screen_right():
    """Second distinct presentation slide for Room 121 right display (Commercialization & IP)."""
    W, H = 1280, 720
    img = Image.new("RGBA", (W, H), (18, 23, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=(207, 185, 145, 255))
    d.rectangle([0, 18, W, 118], fill=(26, 32, 42, 255))
    f_tag = _font(24, bold=True)
    f_h2 = _font(32, bold=True)
    f_body = _font(22, bold=False)
    d.text((54, 34), "PURDUE DISCOVERY PARK  •  TECHNOLOGY COMMERCIALIZATION", fill=(207, 185, 145, 255), font=f_tag)
    d.text((54, 66), "Global Patent Portfolio & Seed-Stage Spinout Pipeline", fill=(246, 246, 244, 255), font=f_h2)

    # Left: Donut / Sector Breakdown
    d.rounded_rectangle([54, 155, 610, 662], radius=14, fill=(26, 32, 42, 255), outline=(74, 86, 104, 255), width=2)
    d.text((84, 182), "SPINOUT SECTORS (2004–2025)", fill=(207, 185, 145, 255), font=f_tag)
    cx, cy, r_out, r_in = 205, 420, 128, 68
    slices = [
        (0, 130, (68, 126, 158), "Life Sciences   36%"),
        (130, 235, (186, 152, 86), "Adv. Mfg/Aero  29%"),
        (235, 310, (66, 138, 98), "AgTech/Energy  21%"),
        (310, 360, (148, 86, 112), "AI & Software   14%"),
    ]
    for a0, a1, col, _ in slices:
        d.pieslice([cx - r_out, cy - r_out, cx + r_out, cy + r_out], a0, a1, fill=col + (255,))
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=(26, 32, 42, 255))
    d.text((cx - 46, cy - 22), "310+", fill=(246, 244, 238, 255), font=_font(36, bold=True))
    d.text((cx - 44, cy + 20), "VENTURES", fill=(185, 192, 202, 255), font=_font(16, bold=True))
    ly = 270
    for _, _, col, lbl in slices:
        d.rectangle([365, ly + 4, 385, ly + 24], fill=col + (255,))
        d.text((396, ly), lbl, fill=(224, 228, 234, 255), font=_font(18, bold=False))
        ly += 68

    # Right: 4 Milestone KPI Cards
    kpis = [
        ("BURTON D. MORGAN PRIZE", "$100K Annual Competition", "Student teams pitch live in Room 121", (186, 152, 86)),
        ("IP & PATENT LICENSING", "1,400+ Active Patents", "Purdue Research Foundation OTC", (68, 126, 158)),
        ("CAPITAL RAISED", "$680M+ Venture Capital", "Seed, SBIR & Series A syndicates", (66, 138, 98)),
    ]
    ky = 155
    for hdr, big, sub, col in kpis:
        d.rounded_rectangle([650, ky, 1226, ky + 150], radius=14, fill=(28, 34, 44, 255), outline=col + (255,), width=3)
        d.rectangle([650, ky, 668, ky + 150], fill=col + (255,))
        d.text((692, ky + 16), hdr, fill=(207, 185, 145, 255), font=_font(20, bold=True))
        d.text((692, ky + 48), big, fill=(246, 246, 244, 255), font=_font(34, bold=True))
        d.text((692, ky + 98), sub, fill=(186, 194, 206, 255), font=f_body)
        ky += 178
    _save(img, "MRGN_Lecture_Screen_R.png")


def make_cad_screen():
    """Dark-mode 3D CAD Mechanical Assembly & PCB Schematic for Innovation Lab monitors."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (22, 26, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 46], fill=(34, 40, 48, 255))
    d.text((20, 12), "PURDUE INNOVATION LAB CAD  —  MEMS_SENSOR_REV_B.STEP", fill=(210, 220, 232, 255), font=_font(20, bold=True))
    # Left toolbar
    d.rectangle([0, 46, 175, H], fill=(28, 33, 40, 255))
    tools = ["Assembly Tree", "  • Housing_Top", "  • PCB_Sensor_v2", "  • Battery_LiPo", "  • Mount_Bracket", "  • Seal_O_Ring", "Mesh: 48,210 tri", "Tolerance: ±0.05"]
    ty = 66
    for i, t in enumerate(tools):
        col = (207, 185, 145, 255) if i == 0 else (182, 192, 206, 255)
        d.text((14, ty), t, fill=col, font=_font(16, bold=(i == 0)))
        ty += 34
    # Main CAD viewport grid
    vx0, vy0, vx1, vy1 = 190, 60, 760, 558
    d.rectangle([vx0, vy0, vx1, vy1], fill=(16, 22, 30, 255), outline=(64, 78, 96, 255), width=2)
    for gx in range(vx0 + 30, vx1, 40):
        d.line([(gx, vy0), (gx, vy1)], fill=(26, 36, 48, 255), width=1)
    for gy in range(vy0 + 30, vy1, 40):
        d.line([(vx0, gy), (vx1, gy)], fill=(26, 36, 48, 255), width=1)
    # Isometric 3D wireframe mechanical housing + gear
    d.polygon([(340, 290), (480, 210), (620, 290), (480, 370)], outline=(82, 196, 224, 255), fill=(26, 56, 74, 255))
    d.polygon([(340, 290), (480, 370), (480, 465), (340, 385)], outline=(82, 196, 224, 255), fill=(22, 46, 62, 255))
    d.polygon([(620, 290), (480, 370), (480, 465), (620, 385)], outline=(82, 196, 224, 255), fill=(18, 38, 52, 255))
    d.ellipse([425, 255, 535, 325], outline=(235, 198, 112, 255), width=4)
    d.ellipse([458, 275, 502, 305], outline=(112, 224, 152, 255), width=3)
    d.text((vx0 + 16, vy0 + 12), "PERSPECTIVE  [SHADED + WIREFRAME]", fill=(120, 210, 232, 255), font=_font(16, bold=True))
    # Right PCB / Telemetry panel
    d.rectangle([776, 60, 1008, 310], fill=(20, 44, 34, 255), outline=(74, 158, 104, 255), width=2)
    d.text((790, 72), "PCB LAYOUT v2.4", fill=(138, 232, 168, 255), font=_font(17, bold=True))
    for rx, ry in [(810, 120), (885, 120), (810, 195), (900, 210)]:
        d.rectangle([rx, ry, rx + 58, ry + 42], fill=(42, 48, 56, 255), outline=(207, 185, 145, 255), width=2)
    d.line([(839, 162), (839, 195)], fill=(207, 185, 145, 255), width=3)
    d.line([(868, 141), (885, 141)], fill=(207, 185, 145, 255), width=3)
    d.rectangle([776, 326, 1008, 558], fill=(28, 33, 42, 255), outline=(72, 84, 102, 255), width=2)
    d.text((790, 340), "3D PRINT TELEMETRY", fill=(207, 185, 145, 255), font=_font(17, bold=True))
    d.text((790, 378), "Nozzle:  215 °C\nBed:     60 °C\nLayer:   142 / 240\nETA:     01h 18m\nStatus:  PRINTING", fill=(214, 222, 232, 255), font=_font(18, bold=False))
    _save(img, "MRGN_CAD_Screen.png")


def make_seminar_screen():
    """Room 218 New Ventures Seminar Studio bespoke financial & customer discovery slide."""
    W, H = 1280, 720
    img = Image.new("RGBA", (W, H), (242, 244, 247, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 108], fill=(28, 38, 48, 255))
    d.rectangle([0, 108, W, 118], fill=(196, 166, 108, 255))
    d.text((48, 22), "MRGN ROOM 218  •  NEW VENTURES SEMINAR STUDIO", fill=(207, 185, 145, 255), font=_font(22, bold=True))
    d.text((48, 54), "ENTR 48000 — Unit Economics & Customer Discovery Workshop", fill=(248, 248, 246, 255), font=_font(32, bold=True))
    # 3x2 Lean Canvas Grid
    cols = [
        (48, 420, "VALUE PROPOSITION", "• Automated field diagnostics\n• 62% faster lab turnaround\n• Plug-and-play IoT sensor"),
        (444, 836, "CUSTOMER SEGMENTS", "• Midwest ag cooperatives\n• Regional biotech labs\n• Purdue pilot partners"),
        (860, 1232, "REVENUE STREAMS", "• Hardware lease: $180/mo\n• SaaS analytics: $95/mo\n• Enterprise SLA support"),
    ]
    for x0, x1, hdr, body in cols:
        d.rounded_rectangle([x0, 150, x1, 405], radius=12, fill=(255, 255, 255, 255), outline=(194, 202, 214, 255), width=2)
        d.rectangle([x0, 150, x1, 162], fill=(52, 94, 124, 255))
        d.text((x0 + 20, 178), hdr, fill=(32, 52, 72, 255), font=_font(22, bold=True))
        d.line([(x0 + 20, 214), (x1 - 20, 214)], fill=(207, 185, 145, 255), width=2)
        d.text((x0 + 20, 232), body, fill=(58, 64, 74, 255), font=_font(21, bold=False))
    # Bottom Financial Projection Chart
    d.rounded_rectangle([48, 435, 1232, 678], radius=12, fill=(255, 255, 255, 255), outline=(194, 202, 214, 255), width=2)
    d.text((74, 456), "5-YEAR UNIT ECONOMICS PROJECTION  (ARR vs. CAC PAYBACK)", fill=(32, 52, 72, 255), font=_font(22, bold=True))
    vals = [("Y1", 0.16), ("Y2", 0.30), ("Y3", 0.52), ("Y4", 0.74), ("Y5", 0.94)]
    for i, (yr, v) in enumerate(vals):
        bx = 110 + i * 215
        bh = int(v * 145)
        d.rectangle([bx, 636 - bh, bx + 95, 636], fill=(64, 118, 146, 255))
        d.text((bx + 32, 644), yr, fill=(70, 76, 86, 255), font=_font(20, bold=True))
    _save(img, "MRGN_Seminar_Screen.png")


def make_cafe_back():
    """Designer walnut & brushed-gold architectural backing for Morgan Café hanging sign (faces Atrium!)."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (54, 34, 20, 255))
    d = ImageDraw.Draw(img)
    # Vertical architectural walnut slat texture
    for x in range(0, W, 32):
        d.rectangle([x, 0, x + 28, H], fill=(62, 39, 23, 255))
        d.line([(x + 28, 0), (x + 28, H)], fill=(32, 19, 10, 255), width=4)
    # Brushed Purdue gold architectural perimeter frame & center band
    d.rectangle([20, 20, W - 20, H - 20], outline=(198, 168, 112, 255), width=8)
    d.rectangle([40, 40, W - 40, H - 40], outline=(128, 106, 68, 255), width=2)
    d.rectangle([160, 155, W - 160, H - 155], fill=(32, 36, 42, 255), outline=(198, 168, 112, 255), width=4)
    d.text((285, 190), "MORGAN CAFÉ", fill=(246, 240, 226, 255), font=_font(58, bold=True))
    d.line([(230, 268), (W - 230, 268)], fill=(198, 168, 112, 255), width=3)
    d.text((242, 288), "ESPRESSO  •  PASTRIES  •  DISCOVERY PARK", fill=(207, 185, 145, 255), font=_font(24, bold=True))
    _save(img, "MRGN_Cafe_Back.png")


def make_limestone_plaque():
    """Engraved Indiana limestone cornerstone dedication plaque for East brick pier (511as193d)."""
    W, H = 768, 320
    img = Image.new("RGBA", (W, H), (212, 205, 190, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 4):
        c = 206 + (y % 8)
        d.line([(0, y), (W, y)], fill=(c, c - 6, c - 18, 255), width=1)
    d.rectangle([14, 14, W - 14, H - 14], outline=(136, 128, 112, 255), width=5)
    d.rectangle([26, 26, W - 26, H - 26], outline=(168, 160, 144, 255), width=2)
    d.text((68, 58), "BURTON D. MORGAN CENTER", fill=(68, 64, 56, 255), font=_font(40, bold=True))
    d.text((138, 116), "FOR ENTREPRENEURSHIP", fill=(82, 78, 68, 255), font=_font(32, bold=True))
    d.line([(96, 172), (W - 96, 172)], fill=(128, 120, 106, 255), width=3)
    d.text((112, 196), "PURDUE UNIVERSITY  •  DISCOVERY PARK", fill=(90, 84, 74, 255), font=_font(23, bold=True))
    d.text((208, 240), "DEDICATED OCTOBER 21, 2004", fill=(102, 96, 84, 255), font=_font(21, bold=False))
    _save(img, "MRGN_Limestone_Plaque.png")


if __name__ == "__main__":
    make_exterior_sign()
    make_dedication_plaque()
    make_directory_board()
    make_lecture_screen()
    make_lecture_screen_right()
    make_pitch_screen()
    make_cad_screen()
    make_seminar_screen()
    make_cafe_menu()
    make_cafe_back()
    make_limestone_plaque()
    make_whiteboard()
    make_modern_rug()
    print("All 13 MRGN textures generated successfully.")
