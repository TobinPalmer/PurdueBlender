"""Generate crisp, anti-aliased packed RGBA PNG graphics for Horticulture Building (HORT)."""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = "audit/horticulture_building/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size, serif=True, bold=True):
    candidates = []
    if serif and bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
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


def make_portal_inscription():
    """Carved Indiana limestone entablature frieze reading HORTICULTURE (official_north_portal_purdue_events.jpg)."""
    W, H = 1280, 280
    img = Image.new("RGBA", (W, H), (218, 206, 182, 255))
    d = ImageDraw.Draw(img)
    # Subtle warm limestone ashlar tonal banding & stone grain
    for y in range(0, H, 2):
        delta = int(4 * math.sin(y * 0.08) + 2 * math.cos(y * 0.31))
        col = (max(0, min(255, 218 + delta)), max(0, min(255, 206 + delta)), max(0, min(255, 182 + delta)), 255)
        d.line([(0, y), (W, y)], fill=col, width=2)
    # Recessed classical border molding frame
    d.rectangle([16, 16, W - 16, H - 16], outline=(168, 155, 132, 255), width=5)
    d.rectangle([22, 22, W - 22, H - 22], outline=(238, 230, 212, 255), width=3)
    # Incised Roman serif "H O R T I C U L T U R E" with crisp deep V-carved shadow + bright lower light catch!
    font = load_font(108, serif=True, bold=True)
    text = "HORTICULTURE"
    chars = list(text)
    widths = [d.textbbox((0, 0), c, font=font)[2] for c in chars]
    track = 14
    tot_w = sum(widths) + track * (len(chars) - 1)
    x = (W - tot_w) // 2
    y = 74
    for c, cw in zip(chars, widths):
        # Bright sunlit lower bevel highlight
        d.text((x + 4, y + 5), c, font=font, fill=(248, 242, 228, 255))
        # Deep crisp incised V-cut shadow
        d.text((x - 3, y - 3), c, font=font, fill=(44, 38, 30, 255))
        # Dark carved letter recess face (high legibility under AgX daylight!)
        d.text((x, y), c, font=font, fill=(68, 60, 48, 255))
        x += cw + track
    img.save(os.path.join(OUT_DIR, "hort_portal_inscription.png"))


def make_lobby_directory():
    """1F Entry Lobby framed Purdue HLA Building Directory plaque."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (28, 30, 32, 255))
    d = ImageDraw.Draw(img)
    # Subtle brushed charcoal-slate panel w/ Purdue Old Gold double pinstripe border
    d.rectangle([24, 24, W - 24, H - 24], outline=(207, 185, 145, 255), width=6)
    d.rectangle([38, 38, W - 38, H - 38], outline=(142, 111, 62, 255), width=2)
    f_title = load_font(44, serif=True, bold=True)
    f_sub = load_font(26, serif=False, bold=True)
    f_head = load_font(30, serif=True, bold=True)
    f_body = load_font(24, serif=False, bold=False)

    def center_text(y, txt, font, fill):
        bb = d.textbbox((0, 0), txt, font=font)
        d.text(((W - (bb[2] - bb[0])) // 2, y), txt, font=font, fill=fill)

    center_text(68, "HORTICULTURE BUILDING (HORT)", f_title, (230, 206, 158, 255))
    center_text(128, "DEPARTMENT OF HORTICULTURE & LANDSCAPE ARCHITECTURE", f_sub, (218, 218, 214, 255))
    center_text(164, "PURDUE UNIVERSITY  •  DEDICATED NOVEMBER 11, 1926", f_body, (176, 160, 128, 255))
    d.line([(80, 212), (W - 80, 212)], fill=(207, 185, 145, 255), width=3)

    rows = [
        ("FIRST FLOOR", [
            "101–110   North Entry Lobby & Centennial Exhibit",
            "117       Historic Horticulture Lecture Hall",
            "120–138   Plant Physiology & Fruit-Packing Teaching Lab",
            "140       South Courtyard Conservatory -> Jules Janick Garden",
        ]),
        ("SECOND FLOOR", [
            "201–212   HLA Department Headquarters & Reception",
            "215–220   Landscape Architecture Drafting & Design Studio",
            "222       Plant Science & Turfgrass Seminar Room",
            "224–236   Faculty & Advising Offices",
        ]),
        ("THIRD FLOOR", [
            "301–312   Herbarium & Historic Botanical Reference Library",
            "315–326   Senior Landscape Architecture Critique Studio",
            "328–340   Molecular Horticulture & Plant Genetics Lab",
        ]),
    ]
    y = 228
    for sec, items in rows:
        d.text((88, y), sec, font=f_head, fill=(214, 186, 130, 255))
        y += 36
        for it in items:
            d.text((112, y), it, font=f_body, fill=(235, 235, 230, 255))
            y += 28
        y += 12
    img.save(os.path.join(OUT_DIR, "hort_lobby_directory.png"))


def make_botanical_exhibit():
    """Framed botanical lithograph & centennial exhibit artwork for Lobby & 3F Library."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (242, 235, 218, 255))
    d = ImageDraw.Draw(img)
    # Parchment matting & delicate botanical plate frame
    d.rectangle([32, 32, W - 32, H - 32], outline=(62, 82, 56, 255), width=6)
    d.rectangle([48, 48, W - 48, H - 48], outline=(158, 136, 94, 255), width=2)
    f_h = load_font(32, serif=True, bold=True)
    f_s = load_font(22, serif=True, bold=False)

    def center_text(y, txt, font, fill):
        bb = d.textbbox((0, 0), txt, font=font)
        d.text(((W - (bb[2] - bb[0])) // 2, y), txt, font=font, fill=fill)

    center_text(68, "FLORA HORTICULTURALIS • PURDUE 1926", f_h, (46, 66, 42, 255))
    center_text(118, "Jules Janick Teaching Garden & Historic Arboretum Specimens", f_s, (96, 84, 62, 255))

    # Draw 3 elegant vintage botanical specimen illustrations side-by-side
    panels = [
        (210, "Malus domestica", "Indiana Apple Blossom", (188, 72, 68), (74, 118, 62)),
        (512, "Fagus grandifolia", "Landmark American Beech", (166, 136, 56), (56, 102, 54)),
        (814, "Tulipa & Iris", "Spring Perennial Border", (152, 64, 118), (64, 112, 74)),
    ]
    for cx, lat, com, accent, leaf in panels:
        d.rectangle([cx - 125, 175, cx + 125, 615], fill=(249, 245, 234, 255), outline=(176, 162, 134, 255), width=3)
        # Central botanical stem
        d.line([(cx, 560), (cx, 255)], fill=(68, 86, 48, 255), width=6)
        # Paired botanical leaves along stem
        for ly, sgn in [(480, -1), (430, 1), (370, -1), (325, 1)]:
            pts = [
                (cx, ly),
                (cx + sgn * 48, ly - 26),
                (cx + sgn * 84, ly - 16),
                (cx + sgn * 52, ly + 16),
            ]
            d.polygon(pts, fill=leaf + (255,), outline=(36, 62, 34, 255))
            d.line([(cx, ly), (cx + sgn * 72, ly - 14)], fill=(120, 152, 92, 255), width=2)
        # Stylized 6-petal blossom crown
        for k in range(6):
            ang = k * math.pi / 3.0
            px = cx + int(34 * math.cos(ang))
            py = 260 + int(34 * math.sin(ang))
            d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=accent + (235,), outline=(92, 38, 42, 255), width=2)
        d.ellipse([cx - 18, 242, cx + 18, 278], fill=(232, 198, 78, 255), outline=(128, 96, 32, 255), width=2)
        bb1 = d.textbbox((0, 0), lat, font=f_s)
        d.text((cx - (bb1[2] - bb1[0]) // 2, 632), lat, font=f_s, fill=(48, 62, 42, 255))
        bb2 = d.textbbox((0, 0), com, font=load_font(18, serif=False, bold=False))
        d.text((cx - (bb2[2] - bb2[0]) // 2, 662), com, font=load_font(18, serif=False, bold=False), fill=(105, 92, 72, 255))

    img.save(os.path.join(OUT_DIR, "hort_botanical_exhibit.png"))


def make_la_masterplan():
    """Landscape Architecture Studio architectural pin-up board (Jules Janick Garden & HORT Site Plan)."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (244, 240, 230, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(58, 64, 58, 255), width=4)
    f_t = load_font(25, serif=False, bold=True)
    f_s = load_font(18, serif=False, bold=False)
    d.text((48, 42), "LA 316 STUDIO — JULES JANICK HORTICULTURE GARDEN MASTERPLAN", font=f_t, fill=(42, 54, 44, 255))
    d.text((48, 86), "PURDUE AGRICULTURE MALL & HORTICULTURE COURTYARD REDESIGN  |  SCALE 1:200", font=f_s, fill=(102, 98, 86, 255))

    # Lawn & planting bed base
    d.rectangle([48, 128, 690, 716], fill=(186, 206, 158, 255), outline=(92, 108, 78, 255), width=3)
    # Winding pale stone garden walkways
    d.arc([340, 320, 680, 690], 110, 310, fill=(232, 224, 204, 255), width=22)
    d.line([(368, 300), (368, 690)], fill=(232, 224, 204, 255), width=20)
    d.line([(160, 560), (650, 560)], fill=(232, 224, 204, 255), width=18)
    # Circular courtyard fountain plaza
    d.ellipse([322, 430, 414, 522], fill=(235, 228, 210, 255), outline=(146, 134, 110, 255), width=4)
    d.ellipse([348, 456, 388, 496], fill=(120, 168, 186, 255), outline=(98, 126, 136, 255), width=3)
    # U-shaped Horticulture Building footprint plan in terracotta red!
    u_poly = [(140, 175), (600, 175), (600, 395), (465, 395), (465, 290), (275, 290), (275, 495), (140, 495)]
    d.polygon(u_poly, fill=(166, 78, 56, 255), outline=(74, 34, 24, 255))
    d.text((310, 218), "HORT (1926)", font=load_font(24, serif=False, bold=True), fill=(248, 242, 232, 255))
    # Rendered tree canopies in layered greens
    for tx, ty, tr, col in [
        (100, 240, 34, (82, 128, 68)), (96, 380, 38, (96, 144, 78)),
        (560, 470, 46, (68, 112, 58)), (625, 585, 38, (108, 148, 76)),
        (485, 625, 32, (132, 164, 84)), (250, 635, 40, (76, 122, 66)),
        (315, 340, 24, (118, 158, 86)), (435, 355, 22, (112, 152, 82)),
    ]:
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=col + (215,), outline=(44, 74, 38, 255), width=2)

    # Right legend & section diagram column
    d.rectangle([714, 128, 976, 440], fill=(252, 250, 245, 255), outline=(140, 134, 120, 255), width=2)
    d.text((734, 146), "PLANTING PALETTE", font=load_font(22, serif=False, bold=True), fill=(48, 64, 44, 255))
    legend = [
        ((68, 112, 58), "American Beech Grove"),
        ((108, 148, 76), "Native Perennial Matrix"),
        ((186, 122, 152), "Spring Ephemeral Beds"),
        ((232, 224, 204), "Limestone Courtyard Walk"),
        ((166, 78, 56), "Historic HORT Footprint"),
    ]
    ly = 192
    for col, lbl in legend:
        d.rectangle([732, ly, 760, ly + 22], fill=col + (255,), outline=(52, 52, 52, 255), width=1)
        d.text((770, ly + 2), lbl, font=load_font(15, serif=False, bold=False), fill=(52, 52, 48, 255))
        ly += 42

    # Elevation vignette at bottom right
    d.rectangle([714, 464, 976, 716], fill=(235, 242, 246, 255), outline=(140, 134, 120, 255), width=2)
    d.rectangle([714, 650, 976, 716], fill=(142, 168, 114, 255))
    d.rectangle([754, 558, 936, 650], fill=(158, 74, 54, 255), outline=(68, 32, 24, 255), width=2)
    d.polygon([(744, 558), (946, 558), (916, 522), (774, 522)], fill=(138, 62, 46, 255), outline=(62, 28, 22, 255))
    d.text((736, 478), "COURTYARD SECTION", font=load_font(20, serif=False, bold=True), fill=(48, 64, 44, 255))
    img.save(os.path.join(OUT_DIR, "hort_la_masterplan.png"))


def make_chalkboard():
    """Slate-green academic chalkboard for HORT 117 Lecture Hall."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (36, 62, 48, 255))
    d = ImageDraw.Draw(img)
    # Subtle chalk dust wash
    for y in range(0, H, 4):
        v = int(4 * math.sin(y * 0.04))
        d.line([(0, y), (W, y)], fill=(36 + v, 62 + v, 48 + v, 255), width=4)
    f_h = load_font(27, serif=False, bold=True)
    f_b = load_font(21, serif=False, bold=False)
    d.text((48, 38), "HORT 101 / 301 — PLANT PHYSIOLOGY & PROPAGATION", font=f_h, fill=(232, 236, 226, 235))
    d.line([(48, 82), (976, 82)], fill=(195, 206, 192, 180), width=2)
    d.text((54, 108), "1. Photosynthesis & Carbon Assimilation:", font=f_b, fill=(238, 232, 182, 235))
    d.text((84, 144), "6 CO2  +  6 H2O  +  hv   ->   C6H12O6  +  6 O2", font=load_font(24, serif=True, bold=True), fill=(242, 244, 238, 240))
    d.text((54, 202), "2. Meristematic Differentiation & Vascular Transport:", font=f_b, fill=(238, 232, 182, 235))
    d.text((84, 238), "• Xylem: water & mineral translocation", font=f_b, fill=(224, 232, 222, 225))
    d.text((84, 274), "• Phloem: sucrose sink-source transport", font=f_b, fill=(224, 232, 222, 225))
    d.text((84, 310), "• Cambium: graft union callus formation", font=f_b, fill=(224, 232, 222, 225))
    d.text((54, 376), "3. Controlled-Environment Greenhouse Lab (HGRH)", font=f_b, fill=(196, 232, 204, 230))
    # Neat chalk cross-section diagram of dicot stem on right
    cx, cy = 855, 275
    d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], outline=(232, 238, 228, 220), width=4)
    d.ellipse([cx - 65, cy - 65, cx + 65, cy + 65], outline=(228, 222, 168, 200), width=3)
    for k in range(8):
        ang = k * math.pi / 4.0
        bx = cx + int(54 * math.cos(ang))
        by = cy + int(54 * math.sin(ang))
        d.ellipse([bx - 13, by - 13, bx + 13, by + 13], outline=(238, 242, 234, 220), width=3)
    d.text((cx - 56, cy + 100), "Dicot Stem", font=f_b, fill=(226, 232, 222, 220))
    img.save(os.path.join(OUT_DIR, "hort_chalkboard_lecture.png"))


if __name__ == "__main__":
    make_portal_inscription()
    make_lobby_directory()
    make_botanical_exhibit()
    make_la_masterplan()
    make_chalkboard()
    print("[HORT TEXTURES] Generated 5 anti-aliased RGBA PNGs in", OUT_DIR)
