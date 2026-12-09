"""Generate 14 crisp TrueType RGBA textures for Rank 193: Benjamin Harrison Hall (HARR)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path(__file__).resolve().parent / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def font(size, bold=True):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(dr, cx, y, text, f, fill):
    bb = dr.textbbox((0, 0), text, font=f)
    dr.text((cx - (bb[2] - bb[0]) / 2, y), text, font=f, fill=fill)


def make_front_desk():
    im = Image.new("RGBA", (1024, 384), (24, 24, 28, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((18, 18, 1006, 366), outline=(207, 185, 145, 255), width=8)
    dr.rectangle((34, 34, 990, 350), outline=(140, 118, 82, 255), width=2)
    draw_centered(dr, 512, 72, "BENJAMIN HARRISON HALL", font(56, True), (225, 204, 158, 255))
    dr.line((180, 158, 844, 158), fill=(207, 185, 145, 255), width=4)
    draw_centered(dr, 512, 184, "PURDUE UNIVERSITY RESIDENCES  •  EST. 1966", font(28, True), (242, 240, 234, 255))
    draw_centered(dr, 512, 242, "107 MACARTHUR DRIVE  •  WEST LAFAYETTE, INDIANA", font(22, False), (185, 190, 198, 255))
    draw_centered(dr, 512, 290, "MAIN OFFICE & RESIDENT SERVICES", font(20, True), (207, 185, 145, 255))
    im.save(TEX_DIR / "tex_harr_front_desk.png")


def make_grille_sign():
    im = Image.new("RGBA", (1024, 256), (18, 18, 22, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, 1010, 242), outline=(207, 185, 145, 255), width=7)
    dr.rectangle((28, 28, 996, 228), fill=(28, 26, 24, 255))
    draw_centered(dr, 512, 48, "HARRISON GRILLÉ", font(78, True), (235, 205, 130, 255))
    draw_centered(dr, 512, 156, "BURGERS  •  TENDERS  •  SHAKES  •  LATE NIGHT DINING", font(24, True), (240, 238, 232, 255))
    im.save(TEX_DIR / "tex_harr_grille_sign.png")


def make_grille_menu():
    im = Image.new("RGBA", (1024, 512), (24, 26, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, 1010, 498), outline=(207, 185, 145, 255), width=6)
    dr.rectangle((24, 24, 1000, 96), fill=(195, 168, 112, 255))
    draw_centered(dr, 512, 38, "HARRISON GRILLÉ  •  FRESH MADE TO ORDER", font(36, True), (20, 20, 22, 255))
    cols = [
        ("FROM THE GRILL", [
            ("Boiler Double Cheeseburger", "$7.49"),
            ("Harrison Crispy Chicken", "$7.29"),
            ("Classic Patty Melt", "$6.99"),
            ("Triple-Cheese Grilled Cheese", "$5.49"),
            ("Black Bean Veggie Burger", "$6.99"),
        ]),
        ("BASKETS & SHAKES", [
            ("Chicken Tender Basket", "$8.29"),
            ("Seasoned Curly Fries", "$3.29"),
            ("Mozzarella Sticks (6)", "$4.79"),
            ("Hand-Spun Vanilla / Choc Shake", "$4.99"),
            ("Boilermaker Late-Night Combo", "$9.49"),
        ]),
    ]
    for ci, (hdr, items) in enumerate(cols):
        x0 = 56 + ci * 480
        dr.text((x0, 120), hdr, font=font(28, True), fill=(224, 198, 136, 255))
        dr.line((x0, 158, x0 + 425, 158), fill=(160, 140, 95, 255), width=3)
        for ri, (nm, pr) in enumerate(items):
            yy = 178 + ri * 58
            dr.text((x0, yy), nm, font=font(22, False), fill=(242, 242, 242, 255))
            dr.text((x0 + 350, yy), pr, font=font(22, True), fill=(230, 205, 145, 255))
    im.save(TEX_DIR / "tex_harr_grille_menu.png")


def make_cavalier_crest():
    im = Image.new("RGBA", (768, 960), (246, 242, 232, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((24, 24, 744, 936), outline=(30, 30, 34, 255), width=12)
    dr.rectangle((42, 42, 726, 918), outline=(185, 152, 85, 255), width=6)
    draw_centered(dr, 384, 88, "BENJAMIN HARRISON HALL", font(40, True), (24, 24, 28, 255))
    draw_centered(dr, 384, 144, "CAVALIER CLUB", font(58, True), (156, 38, 42, 255))
    # Shield emblem
    shield = [(244, 250), (524, 250), (524, 490), (384, 625), (244, 490)]
    dr.polygon(shield, fill=(28, 32, 42, 255), outline=(200, 168, 96, 255))
    dr.line(shield + [shield[0]], fill=(200, 168, 96, 255), width=10)
    dr.polygon([(264, 270), (384, 270), (384, 590), (264, 480)], fill=(156, 38, 42, 255))
    draw_centered(dr, 384, 355, "H", font(135, True), (235, 212, 152, 255))
    draw_centered(dr, 384, 678, "ESTABLISHED 1966", font(36, True), (32, 32, 36, 255))
    draw_centered(dr, 384, 738, "HALL STUDENT GOVERNMENT", font(28, False), (75, 78, 86, 255))
    draw_centered(dr, 384, 804, "BOILER UP  •  HAMMER DOWN", font(30, True), (168, 132, 62, 255))
    im.save(TEX_DIR / "tex_harr_cavalier_crest.png")


def make_tv_sports():
    im = Image.new("RGBA", (1024, 576), (18, 22, 30, 255))
    dr = ImageDraw.Draw(im)
    # Mackey Arena basketball court live broadcast
    dr.rectangle((30, 30, 994, 456), fill=(198, 156, 98, 255), outline=(255, 255, 255, 255), width=4)
    dr.rectangle((30, 168, 210, 318), fill=(26, 26, 30, 255), outline=(255, 255, 255, 255), width=3)
    dr.rectangle((814, 168, 994, 318), fill=(26, 26, 30, 255), outline=(255, 255, 255, 255), width=3)
    dr.line((512, 30, 512, 456), fill=(255, 255, 255, 255), width=4)
    dr.ellipse((432, 163, 592, 323), fill=(24, 24, 28, 255), outline=(207, 185, 145, 255), width=6)
    draw_centered(dr, 512, 198, "P", font(84, True), (218, 194, 140, 255))
    # Broadcast scorebug
    dr.rectangle((30, 474, 994, 548), fill=(16, 16, 20, 255), outline=(207, 185, 145, 255), width=3)
    dr.rectangle((42, 484, 355, 538), fill=(207, 185, 145, 255))
    dr.text((64, 494), "PURDUE   82", font=font(32, True), fill=(18, 18, 20, 255))
    dr.rectangle((372, 484, 650, 538), fill=(158, 28, 34, 255))
    dr.text((406, 494), "IU   64", font=font(32, True), fill=(250, 250, 250, 255))
    dr.text((690, 496), "2ND  03:18  •  LIVE", font=font(26, True), fill=(235, 235, 235, 255))
    im.save(TEX_DIR / "tex_harr_tv_sports.png")


def make_whiteboard():
    im = Image.new("RGBA", (1024, 640), (248, 250, 252, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((16, 16, 1008, 624), outline=(180, 186, 194, 255), width=4)
    dr.text((48, 42), "HARRISON STUDY COMMONS  •  MA 265 & CS 240 REVIEW", font=font(30, True), fill=(26, 78, 158, 255))
    dr.line((48, 86, 976, 86), fill=(36, 92, 168, 255), width=3)
    lines = [
        ("1) Eigenvalues:  det(A - λI) = 0   =>   λ₁ = 4,  λ₂ = -2", (36, 42, 52, 255)),
        ("2) Orthogonality:  vᵀ · w = 0   |   Gram-Schmidt Projection", (36, 42, 52, 255)),
        ("3) C Pointers:  struct Node *cur = head;  while (cur != NULL)", (162, 44, 44, 255)),
    ]
    for i, (txt, col) in enumerate(lines):
        dr.text((54, 118 + i * 58), txt, font=font(26, False), fill=col)
    # Graph & matrix sketch
    dr.rectangle((64, 330, 420, 540), outline=(42, 118, 72, 255), width=3)
    dr.line((90, 500, 390, 500), fill=(50, 50, 55, 255), width=3)
    dr.line((90, 500, 90, 355), fill=(50, 50, 55, 255), width=3)
    pts = [(90 + k * 28, int(430 - 52 * (0.85 ** k) * (1 if k % 2 == 0 else -0.7))) for k in range(11)]
    dr.line(pts, fill=(185, 42, 42, 255), width=4)
    dr.text((520, 340), "GROUP STUDY SESSION", font=font(28, True), fill=(26, 78, 158, 255))
    dr.text((520, 392), "Wednesdays 7:30 PM — Floor 1", font=font(24, False), fill=(50, 54, 62, 255))
    dr.text((520, 442), "Tutoring: North & South Lounges", font=font(24, False), fill=(50, 54, 62, 255))
    dr.text((520, 496), "Good luck on Midterms, Boilermakers!", font=font(24, True), fill=(158, 122, 42, 255))
    im.save(TEX_DIR / "tex_harr_whiteboard.png")


def make_cork_board():
    im = Image.new("RGBA", (1024, 640), (178, 134, 88, 255))
    dr = ImageDraw.Draw(im)
    # Subtle cork speckle
    for x in range(16, 1008, 24):
        for y in range(16, 624, 24):
            dr.rectangle((x, y, x + 3, y + 3), fill=(152, 110, 68, 255))
    # Header banner
    dr.rectangle((48, 36, 976, 112), fill=(24, 24, 28, 255), outline=(207, 185, 145, 255), width=4)
    draw_centered(dr, 512, 54, "HARRISON HALL  •  WING ANNOUNCEMENTS", font(34, True), (225, 204, 158, 255))
    flyers = [
        (58, 145, 330, 585, (250, 246, 234, 255), "CAVALIER CLUB", "Hall Council Meeting\nThurs 7:00 PM\nMain Rec Lounge\nFree Pizza!"),
        (376, 145, 648, 585, (236, 244, 252, 255), "HARRISON GRILLÉ", "Late Night Specials\nOpen Till Midnight\nSun - Thurs\nMeal Swipes Welcome"),
        (694, 145, 966, 585, (252, 240, 236, 255), "FLOOR 3 EVENTS", "Study Break Night\nHot Cocoa & Board\nGames in Floor\nLounge — Friday!"),
    ]
    for x1, y1, x2, y2, bg, title, body in flyers:
        dr.rectangle((x1, y1, x2, y2), fill=bg, outline=(120, 110, 96, 255), width=3)
        dr.ellipse(((x1 + x2) // 2 - 10, y1 + 8, (x1 + x2) // 2 + 10, y1 + 28), fill=(185, 34, 34, 255))
        draw_centered(dr, (x1 + x2) // 2, y1 + 48, title, font(26, True), (24, 28, 36, 255))
        dr.line((x1 + 24, y1 + 92, x2 - 24, y1 + 92), fill=(180, 148, 86, 255), width=3)
        for li, ln in enumerate(body.split("\n")):
            draw_centered(dr, (x1 + x2) // 2, y1 + 124 + li * 54, ln, font(22, False), (48, 52, 60, 255))
    im.save(TEX_DIR / "tex_harr_cork_board.png")


def make_laundry_sign():
    im = Image.new("RGBA", (1024, 256), (26, 44, 68, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((18, 18, 1006, 238), outline=(218, 194, 140, 255), width=6)
    draw_centered(dr, 512, 54, "HARRISON CENTRAL LAUNDRY", font(54, True), (250, 248, 242, 255))
    draw_centered(dr, 512, 142, "HIGH-EFFICIENCY WASHERS & DRYERS  •  BOILEREXPRESS", font(26, True), (218, 194, 140, 255))
    im.save(TEX_DIR / "tex_harr_laundry_sign.png")


def make_dorm_poster():
    im = Image.new("RGBA", (768, 1024), (244, 236, 218, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((26, 26, 742, 998), outline=(28, 28, 32, 255), width=10)
    dr.rectangle((48, 48, 720, 740), fill=(46, 78, 118, 255))
    # Sun & campus lawn
    dr.ellipse((505, 110, 625, 230), fill=(242, 214, 148, 255))
    dr.rectangle((48, 635, 720, 740), fill=(62, 108, 64, 255))
    # Iconic Purdue Bell Tower silhouette
    dr.rectangle((344, 220, 424, 650), fill=(168, 64, 48, 255), outline=(245, 240, 230, 255), width=3)
    dr.polygon([(334, 220), (384, 145), (434, 220)], fill=(34, 34, 38, 255))
    dr.ellipse((362, 248, 406, 292), fill=(245, 242, 234, 255))
    draw_centered(dr, 384, 786, "PURDUE UNIVERSITY", font(48, True), (24, 24, 28, 255))
    draw_centered(dr, 384, 858, "WEST LAFAYETTE  •  EST. 1869", font(28, True), (156, 120, 52, 255))
    draw_centered(dr, 384, 916, "BOILER UP!", font(36, True), (158, 42, 42, 255))
    im.save(TEX_DIR / "tex_harr_dorm_poster.png")


def make_rug():
    im = Image.new("RGBA", (1024, 640), (146, 38, 42, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((28, 28, 996, 612), outline=(240, 230, 206, 255), width=14)
    dr.rectangle((62, 62, 962, 578), outline=(34, 46, 68, 255), width=26)
    dr.rectangle((106, 106, 918, 534), outline=(216, 186, 124, 255), width=10)
    # Central geometric diamond medallion
    cx, cy = 512, 320
    dr.polygon([(cx, cy - 150), (cx + 220, cy), (cx, cy + 150), (cx - 220, cy)], fill=(34, 46, 68, 255), outline=(240, 230, 206, 255))
    dr.polygon([(cx, cy - 95), (cx + 140, cy), (cx, cy + 95), (cx - 140, cy)], fill=(216, 186, 124, 255))
    dr.polygon([(cx, cy - 48), (cx + 70, cy), (cx, cy + 48), (cx - 70, cy)], fill=(146, 38, 42, 255))
    im.save(TEX_DIR / "tex_harr_rug.png")


def make_cad_screen():
    im = Image.new("RGBA", (768, 480), (20, 26, 36, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 768, 42), fill=(34, 42, 56, 255))
    dr.text((18, 10), "Purdue Engineering CAD / Code Studio — ME 270 Truss Analysis", font=font(18, True), fill=(218, 224, 234, 255))
    dr.rectangle((16, 56, 210, 462), fill=(26, 34, 46, 255), outline=(58, 74, 96, 255), width=2)
    for i, ln in enumerate(["# solve_truss.py", "import numpy as np", "K = assemble(nodes)", "u = solve(K, F)", "sigma = stress(u)", "FS = 2.48  # PASS"]):
        dr.text((26, 76 + i * 38), ln, font=font(16, False), fill=(130, 215, 165, 255) if i == 5 else (190, 205, 225, 255))
    dr.rectangle((226, 56, 752, 462), fill=(16, 22, 30, 255), outline=(58, 74, 96, 255), width=2)
    pts_bot = [(270 + k * 90, 355) for k in range(6)]
    pts_top = [(315 + k * 90, 210) for k in range(5)]
    dr.line(pts_bot, fill=(100, 205, 245, 255), width=4)
    dr.line(pts_top, fill=(235, 198, 108, 255), width=4)
    for k in range(5):
        dr.line((pts_bot[k], pts_top[k], pts_bot[k + 1]), fill=(120, 225, 175, 255), width=3)
    im.save(TEX_DIR / "tex_harr_cad_screen.png")


def make_exit_sign():
    im = Image.new("RGBA", (512, 256), (242, 244, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, 498, 242), outline=(42, 46, 52, 255), width=10)
    draw_centered(dr, 256, 56, "EXIT", font(126, True), (218, 26, 26, 255))
    im.save(TEX_DIR / "tex_harr_exit_sign.png")


def make_room_plaque():
    im = Image.new("RGBA", (512, 256), (26, 28, 34, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, 498, 242), outline=(207, 185, 145, 255), width=8)
    draw_centered(dr, 256, 48, "ROOM 314", font(72, True), (235, 214, 162, 255))
    draw_centered(dr, 256, 158, "HARRISON HALL  •  NORTH WING", font(24, True), (225, 228, 232, 255))
    im.save(TEX_DIR / "tex_harr_room_plaque.png")


def make_directory():
    im = Image.new("RGBA", (768, 960), (24, 26, 32, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((20, 20, 748, 940), outline=(207, 185, 145, 255), width=8)
    dr.rectangle((38, 38, 730, 148), fill=(195, 168, 112, 255))
    draw_centered(dr, 384, 64, "HARRISON HALL DIRECTORY", font(40, True), (20, 20, 24, 255))
    entries = [
        ("FLOOR 1 — MAIN COMMONS", [
            "Main Lobby & Piano Lounge ........... East",
            "Front Desk & Mailroom ............... NE",
            "Harrison Grillé Café ................ SE",
            "Cavalier Club Rec Lounge ............ Center",
            "Quiet Study & Music Room ............ North",
            "Central Laundry & Kitchenette ....... West",
        ]),
        ("FLOORS 1–8 — RESIDENTIAL TOWERS", [
            "North Tower (Rooms N101–N832) ....... North",
            "South Tower (Rooms S101–S832) ....... South",
            "Floor Study Lounges & Restrooms ..... Center",
        ]),
    ]
    y = 188
    for hdr, rows in entries:
        dr.text((64, y), hdr, font=font(28, True), fill=(224, 198, 136, 255))
        y += 46
        dr.line((64, y, 704, y), fill=(140, 122, 84, 255), width=3)
        y += 22
        for r in rows:
            dr.text((64, y), r, font=font(22, False), fill=(240, 240, 240, 255))
            y += 46
        y += 28
    im.save(TEX_DIR / "tex_harr_directory.png")


def make_dorm_board():
    im = Image.new("RGBA", (1024, 640), (172, 128, 82, 255))
    dr = ImageDraw.Draw(im)
    for x in range(16, 1008, 22):
        for y in range(16, 624, 22):
            dr.rectangle((x, y, x + 3, y + 3), fill=(146, 104, 62, 255))
    # Student weekly class schedule card (left)
    dr.rectangle((48, 52, 505, 588), fill=(250, 250, 246, 255), outline=(90, 96, 108, 255), width=3)
    dr.ellipse((266, 60, 286, 80), fill=(36, 98, 178, 255))
    dr.rectangle((48, 92, 505, 148), fill=(24, 24, 28, 255))
    draw_centered(dr, 276, 106, "FALL CLASS SCHEDULE", font(28, True), (218, 194, 140, 255))
    sched = [
        ("MWF  9:30", "ME 270 Statics — WALC 1055"),
        ("MWF 11:30", "MA 265 Linear Algebra — PHYS"),
        ("TTh  1:30", "CS 240 C Programming — LWSN"),
        ("TTh  3:30", "ECON 251 Micro — KRAN"),
        ("Wed  7:30", "Study Group — Harrison 1F"),
    ]
    for i, (tm, cl) in enumerate(sched):
        yy = 176 + i * 76
        dr.text((70, yy), tm, font=font(22, True), fill=(158, 38, 42, 255))
        dr.text((70, yy + 30), cl, font=font(20, False), fill=(38, 42, 50, 255))
    # Purdue Football & Ross-Ade ticket stub (top-right)
    dr.rectangle((545, 56, 976, 295), fill=(24, 24, 28, 255), outline=(207, 185, 145, 255), width=5)
    dr.ellipse((750, 64, 770, 84), fill=(218, 194, 140, 255))
    draw_centered(dr, 760, 102, "PURDUE FOOTBALL", font(34, True), (225, 202, 148, 255))
    draw_centered(dr, 760, 152, "ROSS-ADE STADIUM  •  STUDENT SECTION", font(19, True), (240, 240, 240, 255))
    draw_centered(dr, 760, 198, "SAT 3:30 PM  •  BOILER UP!", font(26, True), (235, 198, 108, 255))
    # Sticky notes & campus postcard (bottom-right)
    dr.rectangle((545, 330, 745, 578), fill=(252, 238, 152, 255), outline=(188, 174, 92, 255), width=3)
    dr.ellipse((635, 338, 655, 358), fill=(185, 34, 34, 255))
    draw_centered(dr, 645, 378, "TO DO:", font(24, True), (32, 32, 36, 255))
    for i, ln in enumerate(["• Lab 4 Report", "• Call Mom", "• Laundry Sun", "• Grille w/ Roomie"]):
        dr.text((562, 422 + i * 34), ln, font=font(19, False), fill=(44, 44, 48, 255))
    dr.rectangle((775, 330, 976, 578), fill=(226, 240, 252, 255), outline=(92, 128, 168, 255), width=3)
    dr.ellipse((865, 338, 885, 358), fill=(42, 138, 72, 255))
    draw_centered(dr, 875, 380, "HARRISON", font(26, True), (24, 48, 86, 255))
    draw_centered(dr, 875, 418, "ROOM N314", font(24, True), (156, 38, 42, 255))
    draw_centered(dr, 875, 474, "Go Boilers!", font(24, False), (42, 54, 68, 255))
    im.save(TEX_DIR / "tex_harr_dorm_board.png")


def make_boilerexpress():
    im = Image.new("RGBA", (512, 640), (22, 28, 38, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((16, 16, 496, 624), outline=(207, 185, 145, 255), width=6)
    dr.rectangle((30, 30, 482, 135), fill=(207, 185, 145, 255))
    draw_centered(dr, 256, 50, "BOILEREXPRESS", font(44, True), (18, 18, 22, 255))
    draw_centered(dr, 256, 100, "LAUNDRY CARD KIOSK", font(20, True), (36, 34, 30, 255))
    dr.rectangle((48, 168, 464, 430), fill=(32, 48, 72, 255), outline=(140, 170, 205, 255), width=4)
    draw_centered(dr, 256, 205, "TAP PURDUE ID CARD", font(28, True), (245, 248, 252, 255))
    draw_centered(dr, 256, 265, "Wash Cycle: $1.75", font(24, False), (225, 204, 158, 255))
    draw_centered(dr, 256, 312, "Dry Cycle:  $1.50", font(24, False), (225, 204, 158, 255))
    draw_centered(dr, 256, 366, "SELECT MACHINE #1–#13", font(22, True), (132, 224, 168, 255))
    dr.rectangle((96, 470, 416, 560), fill=(185, 156, 98, 255))
    draw_centered(dr, 256, 498, "START CYCLE", font(30, True), (18, 18, 22, 255))
    im.save(TEX_DIR / "tex_harr_boilerexpress.png")


def main():
    make_front_desk()
    make_grille_sign()
    make_grille_menu()
    make_cavalier_crest()
    make_tv_sports()
    make_whiteboard()
    make_cork_board()
    make_laundry_sign()
    make_dorm_poster()
    make_rug()
    make_cad_screen()
    make_exit_sign()
    make_room_plaque()
    make_directory()
    make_dorm_board()
    make_boilerexpress()
    print(f"Generated 16 crisp TrueType RGBA textures in {TEX_DIR}")


if __name__ == "__main__":
    main()
