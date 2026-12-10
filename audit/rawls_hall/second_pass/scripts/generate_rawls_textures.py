#!/usr/bin/env python3
"""Generate 18 crisp 2x-supersampled RGBA procedural textures with generous margins
for Jerry S. Rawls Hall (rawls_hall, RAWL, Mitchell E. Daniels, Jr. School of Business)."""

import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/rawls_hall/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=False, serif=False):
    cands = []
    if serif and bold:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"]
    elif serif:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"]
    elif bold:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    else:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save_2x(img, name, w, h):
    out = img.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
    out.save(os.path.join(OUT_DIR, name), "PNG")


def centered(draw, cx, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    draw.text((cx - (bb[2] - bb[0]) // 2, y), text, font=font, fill=fill)


def make_carved_rawls_lintel():
    """Carved Indiana limestone 'RAWLS HALL' inscription directly above NW entry canopy (gsv_01)."""
    W, H = 2048, 512
    img = Image.new("RGBA", (W, H), (220, 213, 198, 255))
    d = ImageDraw.Draw(img)
    centered(d, W // 2, 128, "RAWLS HALL", get_font(176, bold=False, serif=True), (56, 52, 46, 255))
    centered(d, W // 2, 344, "MITCHELL E. DANIELS, JR. SCHOOL OF BUSINESS", get_font(44, bold=True), (76, 70, 62, 255))
    save_2x(img, "ext_rawls_lintel.png", 1024, 256)


def make_atrium_banner():
    """Vertical Old Gold & Black Daniels School of Business atrium welcome banner."""
    W, H = 1024, 2048
    img = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([40, 40, W - 40, H - 40], outline=(207, 185, 145, 255), width=14)
    d.rectangle([70, 70, W - 70, H - 70], outline=(150, 128, 88, 255), width=6)
    centered(d, W // 2, 165, "PURDUE", get_font(132, bold=True, serif=True), (207, 185, 145, 255))
    centered(d, W // 2, 330, "UNIVERSITY", get_font(76, bold=True), (240, 236, 226, 255))
    d.line([200, 465, W - 200, 465], fill=(207, 185, 145, 255), width=8)
    centered(d, W // 2, 545, "JERRY S.", get_font(86, serif=True), (228, 222, 210, 255))
    centered(d, W // 2, 665, "RAWLS HALL", get_font(112, bold=True, serif=True), (207, 185, 145, 255))
    d.line([260, 845, W - 260, 845], fill=(207, 185, 145, 255), width=6)
    centered(d, W // 2, 945, "DANIELS SCHOOL", get_font(78, bold=True), (245, 243, 238, 255))
    centered(d, W // 2, 1065, "OF BUSINESS", get_font(78, bold=True), (245, 243, 238, 255))
    centered(d, W // 2, 1295, "BUILDING BUSINESS", get_font(58, serif=True), (207, 185, 145, 255))
    centered(d, W // 2, 1385, "LEADERS SINCE 1962", get_font(58, serif=True), (207, 185, 145, 255))
    centered(d, W // 2, 1740, "EST. 2003  •  RAWL", get_font(52, bold=True), (186, 176, 156, 255))
    save_2x(img, "int_atrium_banner.png", 512, 1024)


def make_room1086_screen_left():
    """Room 1086 Case-Study Auditorium left projection screen (MGMT 610)."""
    W, H = 2048, 1152
    img = Image.new("RGBA", (W, H), (20, 24, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 165], fill=(32, 34, 38, 255))
    d.rectangle([0, 155, W, 170], fill=(207, 185, 145, 255))
    d.text((88, 42), "RAWL 1086  •  DANIELS SCHOOL OF BUSINESS", font=get_font(62, bold=True), fill=(207, 185, 145, 255))
    centered(d, W // 2, 250, "MGMT 610: STRATEGIC MANAGEMENT CASE STUDY", get_font(68, bold=True), (248, 246, 240, 255))
    # Clean revenue & EBITDA bar chart
    d.rounded_rectangle([110, 390, 1060, 1030], radius=20, fill=(32, 38, 48, 255), outline=(92, 102, 118, 255), width=4)
    d.text((160, 425), "GLOBAL OPERATING MARGIN (%)", font=get_font(42, bold=True), fill=(207, 185, 145, 255))
    bars = [("2021", 210, (108, 152, 198)), ("2022", 275, (124, 172, 212)), ("2023", 330, (176, 156, 112)), ("2024", 415, (207, 185, 145))]
    for i, (yr, hh, col) in enumerate(bars):
        bx = 210 + i * 200
        d.rectangle([bx, 930 - hh, bx + 120, 930], fill=(*col, 255))
        centered(d, bx + 60, 950, yr, get_font(36, bold=True), (225, 230, 236, 255))
    # Right discussion points
    d.rounded_rectangle([1120, 390, 1938, 1030], radius=20, fill=(32, 38, 48, 255), outline=(92, 102, 118, 255), width=4)
    d.text((1170, 425), "EXECUTIVE TAKEAWAYS", font=get_font(42, bold=True), fill=(207, 185, 145, 255))
    pts = [
        "1. Vertical supply chain resilience",
        "2. Capital allocation & ROIC",
        "3. AI-driven pricing optimization",
        "4. Emerging market entry risk",
        "5. Team breakout debrief at 11:15",
    ]
    for i, t in enumerate(pts):
        d.text((1175, 520 + i * 94), t, font=get_font(38), fill=(232, 236, 242, 255))
    save_2x(img, "int_1086_screen_left.png", 1024, 576)


def make_room1086_screen_right():
    """Room 1086 Case-Study Auditorium right projection screen (Financial Valuation)."""
    W, H = 2048, 1152
    img = Image.new("RGBA", (W, H), (20, 24, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 165], fill=(32, 34, 38, 255))
    d.rectangle([0, 155, W, 170], fill=(207, 185, 145, 255))
    d.text((88, 42), "CORPORATE VALUATION & DCF MODELING", font=get_font(62, bold=True), fill=(207, 185, 145, 255))
    # Line chart
    d.rounded_rectangle([110, 250, 1938, 990], radius=20, fill=(28, 34, 44, 255), outline=(92, 102, 118, 255), width=4)
    for g in range(5):
        gy = 350 + g * 135
        d.line([180, gy, 1860, gy], fill=(56, 66, 80, 255), width=3)
    pts_a = [(220, 840), (540, 760), (860, 650), (1180, 560), (1500, 440), (1820, 340)]
    pts_b = [(220, 870), (540, 820), (860, 770), (1180, 720), (1500, 640), (1820, 570)]
    d.line(pts_a, fill=(207, 185, 145, 255), width=14)
    d.line(pts_b, fill=(92, 188, 148, 255), width=12)
    for (x, y) in pts_a:
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(246, 224, 168, 255))
    centered(d, W // 2, 275, "ENTERPRISE VALUE ($M)  —  WACC 8.4%  |  TERMINAL GROWTH 2.5%", get_font(38, bold=True), (230, 236, 242, 255))
    save_2x(img, "int_1086_screen_right.png", 1024, 576)


def make_trading_ticker():
    """Glowing wrap-around LED Stock Market Ticker for L2 Finance & Trading Lab."""
    W, H = 2048, 256
    img = Image.new("RGBA", (W, H), (10, 12, 16, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=(207, 185, 145, 255))
    d.rectangle([0, H - 14, W, H], fill=(207, 185, 145, 255))
    items = [
        ("PURDUE TRADING LAB", (222, 198, 146)),
        ("S&P 500 5,842 +0.84%", (84, 232, 134)),
        ("AAPL 228.4 +1.4%", (84, 232, 134)),
        ("NVDA 138.6 +2.7%", (84, 232, 134)),
    ]
    f = get_font(38, bold=True)
    gap = 46
    widths = [d.textbbox((0, 0), txt, font=f)[2] - d.textbbox((0, 0), txt, font=f)[0] for txt, _ in items]
    total_w = sum(widths) + gap * (len(items) - 1)
    x = max(120, (W - total_w) // 2)
    for (txt, col), tw in zip(items, widths):
        d.text((x, 104), txt, font=f, fill=(*col, 255))
        x += tw + gap
    save_2x(img, "int_trading_ticker.png", 1024, 128)


def make_trading_wall_dashboard():
    """Live Market Analytics & Bloomberg Wall Dashboard in L2 Trading Lab."""
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (14, 18, 24, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 120], fill=(24, 30, 40, 255))
    d.text((64, 32), "DANIELS SCHOOL FINANCE & MARKETS TRADING LAB  •  LIVE TERMINAL", font=get_font(48, bold=True), fill=(207, 185, 145, 255))
    # 4 market quadrant panels
    quads = [
        (60, 155, 990, 545, "EQUITY INDICES", [("S&P 500", "5,842.10", "+0.84%"), ("NASDAQ 100", "20,418.55", "+1.28%"), ("DOW JONES", "42,910.22", "+0.46%")]),
        (1058, 155, 1988, 545, "FIXED INCOME & FX", [("US 10Y YIELD", "4.18%", "-3 bps"), ("EUR / USD", "1.0865", "+0.22%"), ("GOLD SPOT", "$2,684.5", "+0.65%")]),
        (60, 590, 990, 965, "STUDENT MANAGED FUND", [("TOTAL AUM", "$1,420,800", "+14.2% YTD"), ("SHARPE RATIO", "1.64", "TOP QUARTILE"), ("ALPHA (ANN.)", "+2.85%", "VS BENCHMARK")]),
        (1058, 590, 1988, 965, "SECTOR HEATMAP", [("TECHNOLOGY", "+1.82%", "LEAD"), ("INDUSTRIALS", "+0.94%", "STRONG"), ("ENERGY", "-0.42%", "LAG")]),
    ]
    for x0, y0, x1, y1, title, rows in quads:
        d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(22, 28, 38, 255), outline=(66, 78, 96, 255), width=4)
        d.text((x0 + 34, y0 + 24), title, font=get_font(38, bold=True), fill=(207, 185, 145, 255))
        d.line([x0 + 34, y0 + 78, x1 - 34, y0 + 78], fill=(64, 76, 92, 255), width=3)
        for idx, (k, v, chg) in enumerate(rows):
            ry = y0 + 104 + idx * 82
            d.text((x0 + 38, ry), k, font=get_font(34, bold=True), fill=(220, 228, 238, 255))
            d.text((x0 + 420, ry), v, font=get_font(34, bold=True), fill=(250, 250, 252, 255))
            col = (84, 226, 132, 255) if not chg.startswith("-") else (244, 108, 100, 255)
            d.text((x0 + 680, ry), chg, font=get_font(34, bold=True), fill=col)
    save_2x(img, "int_trading_dashboard.png", 1024, 512)


def make_bloomberg_monitor():
    """Individual dual-chart financial workstation screen."""
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (14, 18, 24, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 54], fill=(224, 146, 36, 255))
    d.text((20, 12), "PURDUE BLOOMBERG TERMINAL  •  PORTFOLIO ANALYTICS", font=get_font(26, bold=True), fill=(18, 18, 20, 255))
    # Candlestick / trend bars
    for i in range(18):
        x = 55 + i * 50
        h = 110 + ((i * 37) % 210)
        col = (74, 212, 126, 255) if i % 3 != 0 else (232, 94, 88, 255)
        d.line([x + 12, 480 - h - 30, x + 12, 510], fill=col, width=4)
        d.rectangle([x, 480 - h, x + 24, 480 - h // 3], fill=col)
    d.text((40, 545), "PORTFOLIO BETA: 1.04   |   VaR (95%): -$14,200   |   LIVE FEED OK", font=get_font(26, bold=True), fill=(207, 185, 145, 255))
    save_2x(img, "int_bloomberg_mon.png", 512, 320)


def make_cafe_menu():
    """Boiler Business Café menu board on Level 1 North State St. Commons."""
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (30, 32, 34, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([32, 32, W - 32, H - 32], outline=(207, 185, 145, 255), width=10)
    centered(d, W // 2, 74, "RAWLS COMMONS  •  BOILER COFFEE BAR", get_font(76, bold=True, serif=True), (207, 185, 145, 255))
    d.line([180, 185, W - 180, 185], fill=(207, 185, 145, 255), width=5)
    cols = [
        (130, "ESPRESSO & BREW", [("Americano", "$3.25"), ("Cappuccino / Latte", "$4.50"), ("Boilermaker Cold Brew", "$4.25"), ("Matcha Green Tea Latte", "$4.75"), ("Chai Spice Latte", "$4.50")]),
        (1100, "BAKERY & GRAB-AND-GO", [("Artisan Croissant", "$3.50"), ("Blueberry Streusel Muffin", "$3.25"), ("Turkey Avocado Panini", "$7.95"), ("Caprese Flatbread", "$7.50"), ("Fresh Fruit & Yogurt Cup", "$4.95")]),
    ]
    for cx, hdr, items in cols:
        d.text((cx, 235), hdr, font=get_font(48, bold=True), fill=(246, 224, 174, 255))
        for i, (nm, pr) in enumerate(items):
            yy = 335 + i * 116
            d.text((cx, yy), nm, font=get_font(42), fill=(242, 240, 236, 255))
            d.text((cx + 680, yy), pr, font=get_font(42, bold=True), fill=(207, 185, 145, 255))
    save_2x(img, "int_cafe_menu.png", 1024, 512)


def make_deans_boardroom_screen():
    """4K Strategic Plan Display in Level 4 Dean's Executive Boardroom."""
    W, H = 2048, 1152
    img = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([48, 48, W - 48, H - 48], outline=(207, 185, 145, 255), width=8)
    centered(d, W // 2, 120, "MITCHELL E. DANIELS, JR. SCHOOL OF BUSINESS", get_font(60, bold=True), (207, 185, 145, 255))
    centered(d, W // 2, 220, "STRATEGIC VISION & EXECUTIVE BOARD BRIEFING", get_font(56, serif=True), (246, 244, 238, 255))
    d.line([280, 325, W - 280, 325], fill=(207, 185, 145, 255), width=5)
    kpis = [
        (160, "TOP 10", "Quantitative Business"),
        (740, "$128K", "Avg. MBA Placement"),
        (1320, "100+", "Global Corporate Partners"),
    ]
    for kx, big, lbl in kpis:
        d.rounded_rectangle([kx, 405, kx + 520, 745], radius=20, fill=(34, 38, 46, 255), outline=(207, 185, 145, 255), width=4)
        centered(d, kx + 260, 470, big, get_font(104, bold=True), (207, 185, 145, 255))
        centered(d, kx + 260, 625, lbl, get_font(38), (235, 238, 242, 255))
    centered(d, W // 2, 870, "RAWLS HALL 4000 EXECUTIVE SUITE  •  WEST LAFAYETTE, INDIANA", get_font(42, bold=True), (186, 178, 162, 255))
    save_2x(img, "int_boardroom_screen.png", 1024, 576)


def make_building_directory():
    """Atrium 4-Floor Wayfinding Directory & Career Center Sign."""
    W, H = 1536, 2048
    img = Image.new("RGBA", (W, H), (26, 28, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([42, 42, W - 42, H - 42], outline=(207, 185, 145, 255), width=12)
    centered(d, W // 2, 110, "JERRY S. RAWLS HALL", get_font(86, bold=True, serif=True), (207, 185, 145, 255))
    centered(d, W // 2, 225, "BUILDING DIRECTORY  •  100 S. GRANT ST.", get_font(44, bold=True), (232, 228, 218, 255))
    d.line([140, 315, W - 140, 315], fill=(207, 185, 145, 255), width=6)
    floors = [
        ("LEVEL 4", ["4000  Dean's Executive Boardroom", "4010  Krannert Pedestrian Skywalk", "4040  Faculty & Research Suites"]),
        ("LEVEL 3", ["3010  Graduate MBA Seminar Suites", "3050  Team Breakout Study Pods", "3080  Economics & Strategy Wing"]),
        ("LEVEL 2", ["2020  Finance & Markets Trading Lab", "2070  Executive Case Classrooms", "2090  Atrium Mezzanine Gallery"]),
        ("LEVEL 1", ["1010  State St. Commons & Boiler Café", "1050  Career & Advising Center", "1086  Tiered Business Auditorium"]),
    ]
    y = 390
    for fl, items in floors:
        d.rounded_rectangle([120, y, W - 120, y + 340], radius=16, fill=(38, 42, 48, 255), outline=(112, 104, 88, 255), width=4)
        d.text((165, y + 26), fl, font=get_font(54, bold=True), fill=(207, 185, 145, 255))
        for i, it in enumerate(items):
            d.text((195, y + 106 + i * 72), it, font=get_font(40), fill=(240, 240, 242, 255))
        y += 385
    save_2x(img, "int_directory.png", 768, 1024)


def make_skywalk_sign():
    """Overhead directional sign entering the 4F Krannert Pedestrian Skywalk."""
    W, H = 1536, 512
    img = Image.new("RGBA", (W, H), (24, 26, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, W - 24, H - 24], outline=(207, 185, 145, 255), width=10)
    centered(d, W // 2, 95, "KRANNERT BUILDING SKYWALK", get_font(76, bold=True), (207, 185, 145, 255))
    centered(d, W // 2, 245, "<--  LEVEL 4 PEDESTRIAN BRIDGE  •  S. GRANT ST.", get_font(48, bold=True), (242, 242, 244, 255))
    save_2x(img, "int_skywalk_sign.png", 768, 256)


def make_seminar_whiteboard():
    """Level 3 Graduate MBA Seminar Whiteboard (generous margins, zero overlap!)."""
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, W - 24, H - 24], outline=(164, 172, 180, 255), width=12)
    d.text((90, 68), "MGMT 645  •  OPERATIONS & SUPPLY CHAIN ANALYTICS", font=get_font(56, bold=True), fill=(28, 56, 104, 255))
    d.line([90, 152, 1920, 152], fill=(28, 56, 104, 255), width=5)
    lines = [
        "1. Little's Law:  L = Lambda * W",
        "2. Safety Stock:  SS = z * sigma_L",
        "3. Bottleneck Capacity & Throughput",
        "4. Risk Pooling Across Regional Hubs",
    ]
    for i, ln in enumerate(lines):
        d.text((100, 225 + i * 110), ln, font=get_font(46), fill=(38, 44, 52, 255))
    # Right side clean box
    d.rounded_rectangle([1280, 215, 1945, 880], radius=22, fill=(238, 244, 250, 255), outline=(66, 98, 142, 255), width=5)
    centered(d, 1612, 255, "CASE DELIVERABLES", get_font(42, bold=True), (28, 56, 104, 255))
    for i, item in enumerate(["• Demand Forecast Model", "• Sensitivity Table", "• Executive Memo (2 pp)", "• Peer Q&A Friday 2 PM"]):
        d.text((1325, 360 + i * 112), item, font=get_font(38), fill=(44, 54, 66, 255))
    save_2x(img, "int_seminar_whiteboard.png", 1024, 512)


def make_career_center_wall():
    """Level 1 Daniels Career & Corporate Partnerships Welcome Wall."""
    W, H = 2048, 896
    img = Image.new("RGBA", (W, H), (242, 238, 230, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([30, 30, W - 30, H - 30], outline=(186, 158, 104, 255), width=12)
    centered(d, W // 2, 130, "DANIELS CAREER & ADVISING CENTER", get_font(86, bold=True, serif=True), (28, 30, 34, 255))
    d.line([280, 275, W - 280, 275], fill=(186, 158, 104, 255), width=6)
    centered(d, W // 2, 345, "CORPORATE INTERVIEWS   •   EXECUTIVE COACHING   •   INTERNSHIPS", get_font(44, bold=True), (82, 74, 62, 255))
    centered(d, W // 2, 510, "RAWLS HALL SUITE 1050  •  MON–FRI 8:00 AM – 5:00 PM", get_font(44), (58, 62, 68, 255))
    centered(d, W // 2, 660, "NEXT GIANT LEAP IN BUSINESS LEADERSHIP", get_font(52, bold=True, serif=True), (156, 126, 68, 255))
    save_2x(img, "int_career_wall.png", 1024, 448)


def make_purdue_campus_art(name, title, accent_rgb):
    """Unique architectural gallery art canvases for Boardroom, Faculty Suite & Commons."""
    W, H = 1280, 960
    img = Image.new("RGBA", (W, H), (232, 236, 240, 255))
    d = ImageDraw.Draw(img)
    for y in range(620):
        t = y / 620
        r = int(42 + (accent_rgb[0] - 42) * t)
        g = int(58 + (accent_rgb[1] - 58) * t)
        b = int(84 + (accent_rgb[2] - 84) * t)
        d.line([0, y, W, y], fill=(r, g, b, 255))
    # Stylized architectural Purdue skyline & Bell Tower silhouette
    d.rectangle([0, 620, W, H], fill=(44, 52, 46, 255))
    d.rectangle([580, 200, 700, 620], fill=(148, 72, 54, 255))
    d.polygon([(565, 200), (640, 105), (715, 200)], fill=(186, 152, 86, 255))
    d.ellipse([610, 240, 670, 300], fill=(246, 242, 226, 255))
    d.rectangle([140, 410, 460, 620], fill=(196, 184, 162, 255))
    d.rectangle([820, 440, 1140, 620], fill=(184, 174, 156, 255))
    d.rectangle([0, H - 140, W, H], fill=(24, 26, 30, 255))
    centered(d, W // 2, H - 102, title, get_font(48, bold=True, serif=True), (207, 185, 145, 255))
    save_2x(img, name, 640, 480)


def make_laptop_screen():
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (242, 245, 250, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 62], fill=(28, 34, 44, 255))
    d.text((24, 16), "Daniels MBA Financial Model.xlsx  —  DCF Summary", font=get_font(26, bold=True), fill=(207, 185, 145, 255))
    for r in range(8):
        yy = 100 + r * 62
        d.line([36, yy, W - 36, yy], fill=(204, 212, 222, 255), width=2)
        for c in range(4):
            xx = 48 + c * 235
            d.rectangle([xx, yy + 14, xx + 175, yy + 38], fill=(182, 194, 208, 255) if r == 0 else (222, 228, 236, 255))
    save_2x(img, "int_laptop_screen.png", 512, 320)


def make_exit_sign():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (248, 248, 246, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(188, 32, 28, 255), width=18)
    centered(d, W // 2, 108, "EXIT", get_font(260, bold=True), (206, 28, 24, 255))
    save_2x(img, "int_exit_sign.png", 512, 256)


def make_bloomberg_monitor2():
    """Varied Bloomberg Portfolio & Yield Curve Analytics screen for alternating trading monitors."""
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (14, 18, 26, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 62], fill=(207, 185, 145, 255))
    d.text((28, 14), "DANIELS QUANT TERMINAL  •  TREASURY YIELD & RISK", font=get_font(28, bold=True), fill=(18, 20, 24, 255))
    # Yield curve chart left
    d.rounded_rectangle([32, 92, 560, 565], radius=12, fill=(20, 26, 36, 255), outline=(66, 78, 96, 255), width=3)
    d.text((54, 112), "US TREASURY CURVE (%)", font=get_font(24, bold=True), fill=(207, 185, 145, 255))
    pts = [(70, 440), (150, 390), (240, 355), (340, 330), (440, 295), (525, 265)]
    d.line(pts, fill=(84, 224, 148, 255), width=9)
    for x, y in pts:
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(246, 224, 168, 255))
    # Sector heat blocks right
    d.rounded_rectangle([590, 92, 992, 565], radius=12, fill=(20, 26, 36, 255), outline=(66, 78, 96, 255), width=3)
    d.text((614, 112), "SECTOR ALPHA HEATMAP", font=get_font(24, bold=True), fill=(207, 185, 145, 255))
    blocks = [("TECH +1.8%", (36, 126, 78)), ("FIN +0.9%", (44, 112, 86)), ("HLTH +0.6%", (52, 102, 82)), ("ENRG -0.4%", (142, 52, 48))]
    for i, (lbl, col) in enumerate(blocks):
        bx = 614 + (i % 2) * 182
        by = 172 + (i // 2) * 176
        d.rounded_rectangle([bx, by, bx + 164, by + 150], radius=10, fill=(*col, 255))
        centered(d, bx + 82, by + 62, lbl, get_font(24, bold=True), (244, 246, 248, 255))
    save_2x(img, "int_bloomberg_mon2.png", 512, 320)


def make_skywalk_plaque():
    """Level 4 Skywalk Corridor Wayfinding Plaque."""
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (26, 28, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([24, 24, W - 24, H - 24], outline=(207, 185, 145, 255), width=10)
    centered(d, W // 2, 74, "LEVEL 4  •  RAWLS HALL", get_font(46, bold=True), (207, 185, 145, 255))
    d.line([96, 154, W - 96, 154], fill=(140, 124, 88, 255), width=4)
    rows = [
        ("<--  KRANNERT BUILDING SKYWALK", (244, 242, 236)),
        ("4000  DEAN'S EXECUTIVE BOARDROOM", (220, 214, 200)),
        ("4010  DEAN'S SUITE & ADMINISTRATION", (220, 214, 200)),
        ("4020  FACULTY CONFERENCE GALLERY", (220, 214, 200)),
    ]
    for i, (txt, col) in enumerate(rows):
        d.text((88, 200 + i * 94), txt, font=get_font(36, bold=(i == 0)), fill=(*col, 255))
    save_2x(img, "int_skywalk_plaque.png", 512, 320)


def main():
    make_carved_rawls_lintel()
    make_atrium_banner()
    make_room1086_screen_left()
    make_room1086_screen_right()
    make_trading_ticker()
    make_trading_wall_dashboard()
    make_bloomberg_monitor()
    make_bloomberg_monitor2()
    make_cafe_menu()
    make_deans_boardroom_screen()
    make_building_directory()
    make_skywalk_sign()
    make_skywalk_plaque()
    make_seminar_whiteboard()
    make_career_center_wall()
    make_purdue_campus_art("int_art_bell_tower.png", "PURDUE BELL TOWER  •  GOLDEN HOUR", (222, 168, 104))
    make_purdue_campus_art("int_art_campus_dawn.png", "WEST LAFAYETTE CAMPUS  •  AUTUMN", (142, 182, 218))
    make_purdue_campus_art("int_art_state_street.png", "STATE STREET CORRIDOR  •  RAWLS HALL", (196, 138, 112))
    make_laptop_screen()
    make_exit_sign()
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".png"))
    print(f"Generated {len(files)} RGBA textures in {OUT_DIR}:")
    for f in files:
        im = Image.open(os.path.join(OUT_DIR, f))
        print(f"  {f:30s} {im.size[0]:4d}x{im.size[1]:4d} {im.mode}")


if __name__ == "__main__":
    main()
