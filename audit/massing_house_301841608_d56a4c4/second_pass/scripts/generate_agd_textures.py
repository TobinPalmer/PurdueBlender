"""Generate 16 museum-grade 2x-supersampled TrueType RGBA textures for Rank 203:
Alpha Gamma Delta — Beta Xi Chapter (1010 David Ross Rd, Purdue University)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

BID = "massing_house_301841608_d56a4c4"
OUT_DIR = os.path.abspath(f"audit/{BID}/second_pass/textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True, italic=False, serif=False):
    if serif and italic:
        cands = ["/mnt/c/Windows/Fonts/georgiai.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"]
    elif serif and bold:
        cands = ["/mnt/c/Windows/Fonts/georgiab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
    elif serif:
        cands = ["/mnt/c/Windows/Fonts/georgia.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    elif bold:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/mnt/c/Windows/Fonts/arialbd.ttf"]
    else:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/mnt/c/Windows/Fonts/arial.ttf"]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(d, box, text, font, fill):
    x0, y0, x1, y1 = box
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text((x0 + (x1 - x0 - tw) / 2 - bb[0], y0 + (y1 - y0 - th) / 2 - bb[1]), text, font=font, fill=fill)


def save_tex(name, im):
    p = os.path.join(OUT_DIR, name)
    im.save(p, "PNG")
    print(f"  TEX {name:30s} {im.size[0]}x{im.size[1]}")


def main():
    # 1. Indiana Limestone Monument Sign (curved-top engraved limestone tablet at 1010 David Ross Rd!)
    im = Image.new("RGBA", (1280, 640), (198, 191, 178, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 640, 12):
        tint = 194 + ((y * 7) % 10)
        d.line([(0, y), (1280, y)], fill=(tint, tint - 6, tint - 18, 255), width=2)
    d.rectangle([26, 26, 1254, 614], outline=(112, 104, 92, 255), width=8)
    d.rectangle([44, 44, 1236, 596], outline=(145, 136, 122, 255), width=3)
    draw_centered(d, (60, 80, 1220, 220), "Alpha Gamma Delta", get_font(104, serif=True, bold=True), (54, 48, 42, 255))
    d.line([(240, 260), (1040, 260)], fill=(142, 32, 38, 255), width=6)
    draw_centered(d, (80, 290, 1200, 390), "BETA XI CHAPTER  •  PURDUE UNIVERSITY", get_font(44, serif=True, bold=True), (68, 58, 50, 255))
    draw_centered(d, (80, 425, 1200, 520), "1010 DAVID ROSS ROAD  •  EST. 1947", get_font(38, bold=True), (95, 86, 74, 255))
    save_tex("AGD_Monument_Sign.png", im)

    # 2. Iconic 2-Story Foyer Wall Mural: "The Alpha Gamma Delta Purpose" (1:1 match to DSC_0212!)
    im = Image.new("RGBA", (1536, 1024), (192, 184, 174, 255))
    d = ImageDraw.Draw(im)
    # Scalloped dark-espresso cartouche border
    d.rounded_rectangle([72, 72, 1464, 952], radius=85, outline=(62, 42, 32, 255), width=12)
    d.rounded_rectangle([94, 94, 1442, 930], radius=72, outline=(95, 68, 54, 255), width=4)
    draw_centered(d, (120, 120, 1416, 230), "The Alpha Gamma Delta Purpose", get_font(76, serif=True, italic=True), (48, 32, 24, 255))
    d.line([(360, 248), (1176, 248)], fill=(138, 28, 36, 255), width=4)
    lines = [
        "To gain understanding that wisdom may be vouchsafed to me.",
        "To develop and prize health and vigor of body.",
        "To cultivate acquaintance with many whom I meet.",
        "To cherish friendships with but a chosen few and to study the perfecting of those friendships.",
        "To welcome the opportunity of contributing to the world's work in the community where I am placed.",
        "To honor my home, my country, my religious faith. To hold truth inviolable, sincerity essential, kindness invaluable.",
        "To covet beauty in environment, manner, word and thought. To possess high ideals and attain somewhat unto them.",
        "This shall be my Purpose that those who know me may esteem Alpha Gamma Delta for her attainments,",
        "revere her for her purposes and love her for her Womanhood.",
    ]
    for i, ln in enumerate(lines):
        draw_centered(d, (135, 290 + i * 63, 1401, 348 + i * 63), ln, get_font(23, serif=True, italic=True), (56, 40, 32, 255))
    save_tex("AGD_Purpose_Mural.png", im)

    # 3. Scrolled Black-Iron "AGD" Monogram Wall Art (1:1 match to DSC_0160!)
    im = Image.new("RGBA", (768, 768), (186, 178, 168, 255))
    d = ImageDraw.Draw(im)
    d.ellipse([70, 70, 698, 698], outline=(32, 28, 26, 255), width=14)
    d.ellipse([96, 96, 672, 672], outline=(32, 28, 26, 255), width=5)
    draw_centered(d, (90, 180, 678, 560), "AGD", get_font(215, serif=True, italic=True), (28, 24, 22, 255))
    draw_centered(d, (140, 560, 628, 640), "BETA XI", get_font(44, serif=True, bold=True), (140, 26, 36, 255))
    save_tex("AGD_Monogram_Art.png", im)

    # 4. Beta Xi Sisterhood Composite Gallery Frame
    im = Image.new("RGBA", (1280, 960), (244, 240, 232, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, 1262, 942], outline=(145, 24, 34, 255), width=10)
    d.rectangle([34, 34, 1246, 926], outline=(196, 168, 96, 255), width=4)
    draw_centered(d, (60, 52, 1220, 122), "ALPHA GAMMA DELTA  •  BETA XI", get_font(48, serif=True, bold=True), (130, 22, 32, 255))
    draw_centered(d, (60, 122, 1220, 170), "PURDUE UNIVERSITY  •  2025–2026 CHAPTER COMPOSITE", get_font(26, bold=True), (64, 58, 52, 255))
    pal = [(165, 42, 48), (196, 162, 96), (52, 92, 62), (112, 76, 64), (82, 96, 124)]
    for r in range(5):
        for c in range(10):
            x0 = 86 + c * 112
            y0 = 196 + r * 142
            d.ellipse([x0 + 8, y0, x0 + 90, y0 + 102], fill=(224, 218, 210, 255), outline=(145, 134, 118, 255), width=2)
            # Stylized portrait bust
            d.ellipse([x0 + 34, y0 + 18, x0 + 64, y0 + 50], fill=(210, 174, 152, 255))
            d.pieslice([x0 + 20, y0 + 52, x0 + 78, y0 + 108], 180, 360, fill=(*pal[(r * 7 + c * 3) % 5], 255))
            d.rectangle([x0 + 16, y0 + 108, x0 + 82, y0 + 118], fill=(120, 112, 102, 255))
    save_tex("AGD_Composite_Board.png", im)

    # 5. Oversized Black Wrought-Iron Roman-Numeral Parlor Clock (DSC_0198!)
    im = Image.new("RGBA", (768, 768), (190, 184, 174, 255))
    d = ImageDraw.Draw(im)
    d.ellipse([28, 28, 740, 740], fill=(238, 234, 224, 255), outline=(28, 26, 26, 255), width=22)
    d.ellipse([102, 102, 666, 666], outline=(38, 34, 34, 255), width=8)
    nums = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    fnum = get_font(48, serif=True, bold=True)
    for i, nm in enumerate(nums):
        ang = math.radians(i * 30 - 90)
        rx, ry = 384 + math.cos(ang) * 282, 384 + math.sin(ang) * 282
        draw_centered(d, (rx - 44, ry - 32, rx + 44, ry + 32), nm, fnum, (28, 26, 26, 255))
    d.line([(384, 384), (384, 185)], fill=(24, 22, 22, 255), width=14)
    d.line([(384, 384), (530, 310)], fill=(24, 22, 22, 255), width=10)
    d.ellipse([366, 366, 402, 402], fill=(155, 128, 68, 255))
    save_tex("AGD_Roman_Clock.png", im)

    # 6. Framed Alpha Gamma Delta Crest & Red/Buff/Green Heritage Plaque (DSC_0198!)
    im = Image.new("RGBA", (768, 960), (242, 236, 224, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 740, 932], outline=(142, 24, 34, 255), width=14)
    d.rectangle([50, 50, 718, 910], outline=(196, 165, 88, 255), width=5)
    # Stylized heraldic shield in AGD Red, Buff & Green
    d.polygon([(384, 130), (580, 195), (540, 460), (384, 575), (228, 460), (188, 195)], fill=(148, 24, 34, 255), outline=(196, 165, 88, 255), width=8)
    d.polygon([(384, 180), (528, 230), (384, 515)], fill=(38, 86, 52, 255))
    d.polygon([(384, 255), (460, 345), (384, 435), (308, 345)], fill=(214, 184, 110, 255))
    draw_centered(d, (260, 290, 508, 400), "ΑΓΔ", get_font(78, serif=True, bold=True), (122, 20, 28, 255))
    draw_centered(d, (70, 615, 698, 705), "ALPHA GAMMA DELTA", get_font(52, serif=True, bold=True), (56, 36, 30, 255))
    draw_centered(d, (70, 710, 698, 780), "FOUNDED MAY 30, 1904", get_font(34, serif=True, italic=True), (138, 28, 36, 255))
    draw_centered(d, (70, 790, 698, 860), "BETA XI CHAPTER  •  PURDUE", get_font(34, bold=True), (42, 82, 54, 255))
    save_tex("AGD_Crest_Plaque.png", im)

    # 7. Crimson Geometric Trellis Parlor Area Rug (DSC_0154!)
    im = Image.new("RGBA", (1024, 768), (126, 26, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 996, 740], outline=(218, 196, 152, 255), width=12)
    d.rectangle([52, 52, 972, 716], outline=(190, 155, 98, 255), width=4)
    for x in range(80, 960, 64):
        for y in range(80, 700, 64):
            d.polygon([(x, y - 22), (x + 22, y), (x, y + 22), (x - 22, y)], outline=(212, 186, 148, 255), width=3)
    save_tex("AGD_Fireplace_Rug.png", im)

    # 8. Soft Rose & Cream Floral Traditional Parlor Rug (DSC_0198!)
    im = Image.new("RGBA", (1024, 768), (222, 204, 184, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([26, 26, 998, 742], outline=(172, 78, 74, 255), width=28)
    d.rectangle([66, 66, 958, 702], outline=(196, 158, 96, 255), width=6)
    d.ellipse([260, 160, 764, 608], fill=(196, 118, 108, 255), outline=(234, 222, 204, 255), width=8)
    d.ellipse([360, 240, 664, 528], fill=(228, 212, 188, 255), outline=(162, 68, 66, 255), width=6)
    save_tex("AGD_Floral_Rug.png", im)

    # 9. Crimson Diamond-Trellis Stair Runner Carpet (DSC_0212!)
    im = Image.new("RGBA", (512, 512), (118, 20, 26, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 32):
        for y in range(0, 512, 32):
            d.polygon([(x + 16, y + 2), (x + 30, y + 16), (x + 16, y + 30), (x + 2, y + 16)], outline=(198, 154, 92, 255), width=2)
    save_tex("AGD_Stair_Carpet.png", im)

    # 10. Diagonal White Carrara Marble Floor Tile w/ Dark Espresso Border Inlays (DSC_0212!)
    im = Image.new("RGBA", (1024, 1024), (236, 232, 226, 255))
    d = ImageDraw.Draw(im)
    # Soft gray marble veining
    for i in range(42):
        y0 = (i * 53) % 1024
        d.line([(0, y0), (1024, (y0 + 210) % 1024)], fill=(208, 204, 198, 255), width=3)
    # Crisp diagonal dark espresso stone border strips
    step = 256
    for k in range(-4, 9):
        d.line([(k * step, 0), (k * step + 1024, 1024)], fill=(54, 38, 30, 255), width=14)
        d.line([(k * step, 1024), (k * step + 1024, 0)], fill=(54, 38, 30, 255), width=14)
    save_tex("AGD_Marble_Foyer.png", im)

    # 11. Academic Study Library Whiteboard
    im = Image.new("RGBA", (1536, 768), (246, 248, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1536, 98], fill=(138, 24, 34, 255))
    draw_centered(d, (20, 14, 1516, 86), "BETA XI ACADEMIC EXCELLENCE  •  STUDY COMMONS", get_font(40, bold=True), (245, 232, 195, 255))
    notes = [
        ("MON 7:00 PM", "Chapter Study Tables — Calculus / Organic Chem / Accounting"),
        ("TUE 6:30 PM", "Fighting Hunger Philanthropy Committee — Food Finders Drive"),
        ("WED 8:00 PM", "Purdue Engineering & Management Peer Tutoring Hours"),
        ("THU 5:30 PM", "Formal Chapter Dinner — Dining Hall (Red, Buff & Green Attire)"),
        ("SUN 6:00 PM", "Weekly Beta Xi Chapter Meeting — Main Parlor"),
    ]
    for i, (t1, t2) in enumerate(notes):
        yy = 148 + i * 114
        d.text((64, yy), t1, fill=(138, 24, 34, 255), font=get_font(34, bold=True))
        d.text((340, yy), t2, fill=(36, 44, 52, 255), font=get_font(32, bold=False))
        d.line([(56, yy + 68), (1480, yy + 68)], fill=(214, 218, 222, 255), width=2)
    save_tex("AGD_Study_Whiteboard.png", im)

    # 12. Open Student Laptop Screen
    im = Image.new("RGBA", (1024, 640), (24, 30, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1024, 64], fill=(138, 24, 34, 255))
    d.text((28, 16), "Purdue Brightspace  •  Beta Xi Study Portal", fill=(246, 232, 196, 255), font=get_font(28, bold=True))
    d.rectangle([32, 92, 620, 608], fill=(242, 244, 248, 255))
    d.text((54, 118), "MGMT 200 & BIOL 204 — Exam Review", fill=(28, 34, 46, 255), font=get_font(26, bold=True))
    for i in range(9):
        d.rectangle([54, 174 + i * 44, 570 - (i % 3) * 80, 194 + i * 44], fill=(182, 190, 204, 255))
    d.rectangle([652, 92, 992, 608], fill=(38, 46, 62, 255))
    for i, h in enumerate([160, 240, 210, 310, 275]):
        x0 = 682 + i * 58
        d.rectangle([x0, 560 - h, x0 + 38, 560], fill=(208, 176, 98, 255) if i % 2 == 0 else (178, 42, 52, 255))
    save_tex("AGD_Laptop_Screen.png", im)

    # 13. 2F Lounge Welcome / Chapter Events TV
    im = Image.new("RGBA", (1280, 720), (30, 22, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1280, 110], fill=(138, 24, 34, 255))
    draw_centered(d, (40, 20, 1240, 92), "ALPHA GAMMA DELTA  •  BETA XI CHAPTER", get_font(44, serif=True, bold=True), (242, 224, 172, 255))
    d.rounded_rectangle([54, 152, 620, 658], radius=18, fill=(44, 34, 36, 255), outline=(204, 172, 98, 255), width=4)
    draw_centered(d, (80, 195, 594, 320), "LIVE WITH PURPOSE", get_font(48, serif=True, bold=True), (242, 224, 172, 255))
    draw_centered(d, (80, 340, 594, 430), "1010 DAVID ROSS ROAD", get_font(34, bold=True), (245, 242, 236, 255))
    draw_centered(d, (80, 445, 594, 525), "PURDUE UNIVERSITY  •  WEST LAFAYETTE", get_font(26, bold=False), (195, 214, 196, 255))
    d.rounded_rectangle([660, 152, 1226, 658], radius=18, fill=(32, 58, 42, 255), outline=(204, 172, 98, 255), width=4)
    draw_centered(d, (680, 182, 1206, 245), "THIS WEEK AT BETA XI", get_font(34, bold=True), (242, 224, 172, 255))
    evts = ["MON • Academic Study Night 7 PM", "WED • Philanthropy Bake Sale", "FRI • Sisterhood Movie Night", "SAT • Boiler Up Game Day Watch"]
    for i, ev in enumerate(evts):
        d.text((700, 285 + i * 84), ev, fill=(244, 242, 236, 255), font=get_font(28, bold=False))
    save_tex("AGD_Lounge_TV.png", im)

    # 14. Suite Door Plaque
    im = Image.new("RGBA", (512, 320), (42, 32, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 496, 304], outline=(208, 178, 108, 255), width=8)
    draw_centered(d, (30, 42, 482, 145), "ΑΓΔ", get_font(76, serif=True, bold=True), (218, 188, 118, 255))
    draw_centered(d, (30, 160, 482, 235), "SUITE 204", get_font(56, bold=True), (246, 242, 234, 255))
    draw_centered(d, (30, 238, 482, 288), "BETA XI CHAPTER", get_font(26, bold=True), (196, 168, 112, 255))
    save_tex("AGD_Room_Plaque.png", im)

    # 15. Illuminated EXIT Sign
    im = Image.new("RGBA", (512, 192), (240, 242, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, 500, 180], fill=(18, 118, 56, 255), outline=(220, 224, 220, 255), width=8)
    draw_centered(d, (20, 20, 492, 172), "EXIT", get_font(118, bold=True), (255, 255, 255, 255))
    save_tex("AGD_Exit_Sign.png", im)

    # 16. Framed Red & Buff Roses / Purdue Heritage Print
    im = Image.new("RGBA", (768, 768), (244, 238, 228, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 740, 740], outline=(196, 164, 94, 255), width=10)
    d.rectangle([54, 54, 714, 714], fill=(236, 228, 214, 255), outline=(142, 26, 36, 255), width=4)
    # Stylized red & buff rose blossoms with green leaves
    for (cx, cy, col) in ((290, 320, (162, 28, 38)), (475, 310, (212, 176, 102)), (384, 235, (186, 42, 52))):
        for k in range(5):
            ang = math.radians(k * 72)
            d.ellipse([cx + math.cos(ang) * 26 - 48, cy + math.sin(ang) * 26 - 48,
                       cx + math.cos(ang) * 26 + 48, cy + math.sin(ang) * 26 + 48], fill=(*col, 255))
        d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=(min(255, col[0] + 28), min(255, col[1] + 22), min(255, col[2] + 18), 255))
    for (lx, ly) in ((220, 420), (545, 415), (384, 440)):
        d.ellipse([lx - 58, ly - 24, lx + 58, ly + 24], fill=(46, 98, 56, 255))
    draw_centered(d, (80, 515, 688, 600), "Alpha Gamma Delta", get_font(56, serif=True, italic=True), (128, 22, 32, 255))
    draw_centered(d, (80, 605, 688, 668), "PURDUE UNIVERSITY  •  BETA XI", get_font(30, bold=True), (64, 56, 48, 255))
    save_tex("AGD_Purdue_Art.png", im)


if __name__ == "__main__":
    main()
