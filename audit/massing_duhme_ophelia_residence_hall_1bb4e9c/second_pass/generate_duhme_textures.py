"""Generate 10 high-resolution self-contained RGBA PNG textures for Duhme (Ophelia) Residence Hall."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size: int, bold: bool = True, serif: bool = True):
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


def draw_centered(draw, text, cx, cy, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw * 0.5 - bbox[0], cy - th * 0.5 - bbox[1]), text, font=font, fill=fill)


def make_plaque_bronze():
    # Matches real bronze DUHME HALL plaque left of the South Tudor arch (purdue_duhme_sq.jpg, sv_01)
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (58, 42, 26, 255))
    dr = ImageDraw.Draw(img)
    # Subtle metallic border
    dr.rectangle([16, 16, w - 17, h - 17], outline=(196, 164, 96, 255), width=10)
    dr.rectangle([34, 34, w - 35, h - 35], outline=(150, 122, 68, 255), width=4)
    # Corner rosettes
    for rx in (52, w - 52):
        for ry in (52, h - 52):
            dr.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], fill=(196, 164, 96, 255))
    draw_centered(dr, "DUHME", w * 0.5, h * 0.36, get_font(102, True, True), (222, 194, 122, 255))
    draw_centered(dr, "HALL", w * 0.5, h * 0.65, get_font(96, True, True), (222, 194, 122, 255))
    draw_centered(dr, "EST. 1934", w * 0.5, h * 0.84, get_font(34, False, True), (192, 164, 102, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Plaque_Bronze.png"))


def make_tudor_crest():
    # Deeply carved Indiana limestone Gothic quatrefoil + Tudor rose relief panel for the cantilevered oriel spandrels (sv_09)
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (186, 174, 152, 255))
    dr = ImageDraw.Draw(img)
    # Deeply recessed gothic square mold w/ strong shadow/highlight bevels
    dr.rectangle([14, 14, w - 15, h - 15], outline=(98, 90, 76, 255), width=18)
    dr.rectangle([34, 34, w - 35, h - 35], fill=(154, 143, 124, 255), outline=(212, 200, 178, 255), width=8)
    cx, cy = w * 0.5, h * 0.5
    # Deep carved quatrefoil lobes w/ dark shadow recess
    for ang in (0, 90, 180, 270):
        lx = cx + 82 * math.cos(math.radians(ang))
        ly = cy + 82 * math.sin(math.radians(ang))
        dr.ellipse([lx - 98, ly - 98, lx + 98, ly + 98], fill=(122, 112, 96, 255), outline=(78, 70, 58, 255), width=10)
        dr.ellipse([lx - 80, ly - 80, lx + 80, ly + 80], fill=(164, 152, 132, 255), outline=(100, 92, 78, 255), width=5)
    # Inner raised carved heraldic shield
    shield_sh = [(cx - 70, cy - 82), (cx + 78, cy - 82), (cx + 78, cy + 20), (cx + 6, cy + 100), (cx - 70, cy + 20)]
    dr.polygon(shield_sh, fill=(84, 76, 64, 255))
    shield = [(cx - 74, cy - 88), (cx + 74, cy - 88), (cx + 74, cy + 14), (cx, cy + 94), (cx - 74, cy + 14)]
    dr.polygon(shield, fill=(198, 186, 164, 255), outline=(88, 80, 68, 255))
    # Carved Tudor rose petals at center w/ crisp dark outlines
    for k in range(5):
        a = math.radians(k * 72 - 90)
        px, py = cx + 28 * math.cos(a), cy - 8 + 28 * math.sin(a)
        dr.ellipse([px - 23, py - 23, px + 23, py + 23], fill=(214, 202, 180, 255), outline=(92, 84, 70, 255), width=5)
    dr.ellipse([cx - 17, cy - 25, cx + 17, cy + 9], fill=(158, 146, 124, 255), outline=(82, 74, 62, 255), width=5)
    img.save(os.path.join(OUT_DIR, "DUHME_Tudor_Crest.png"))


def make_stained_glass():
    # Tudor Friendship stained-glass transom window in Duhme Entry Lobby
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (38, 34, 30, 255))
    dr = ImageDraw.Draw(img)
    # Diamond leaded warm amber/cream/gold/ruby/sage panes
    step = 64
    palette = [
        (228, 198, 134, 255), (214, 178, 112, 255), (236, 218, 172, 255),
        (182, 86, 68, 255), (124, 152, 126, 255), (222, 186, 120, 255)
    ]
    for r in range(-1, h // step + 2):
        for c in range(-1, w // step + 2):
            cx = c * step + (step // 2 if r % 2 else 0)
            cy = r * step
            pts = [(cx, cy - step), (cx + step // 2, cy), (cx, cy + step), (cx - step // 2, cy)]
            col = palette[(r * 5 + c * 3) % len(palette)]
            dr.polygon(pts, fill=col, outline=(36, 32, 28, 255))
    # Central Purdue Windsor Gothic medallion
    cx, cy = w * 0.5, h * 0.5
    dr.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], fill=(176, 48, 42, 255), outline=(34, 30, 26, 255), width=10)
    dr.ellipse([cx - 92, cy - 92, cx + 92, cy + 92], fill=(232, 188, 86, 255), outline=(34, 30, 26, 255), width=8)
    draw_centered(dr, "W", cx, cy - 6, get_font(104, True, True), (58, 38, 24, 255))
    # Outer lead border
    dr.rectangle([10, 10, w - 11, h - 11], outline=(34, 30, 26, 255), width=16)
    img.save(os.path.join(OUT_DIR, "DUHME_Stained_Glass.png"))


def make_earhart_tribute():
    # Custom Amelia Earhart tribute wall display in Duhme Hall Reading Room (1935-1937 resident)
    w, h = 1024, 680
    img = Image.new("RGBA", (w, h), (238, 230, 212, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([18, 18, w - 19, h - 19], outline=(98, 72, 42, 255), width=8)
    dr.rectangle([34, 34, w - 35, h - 35], outline=(176, 144, 82, 255), width=3)
    # Top sepia banner
    dr.rectangle([48, 48, w - 49, 148], fill=(64, 44, 30, 255))
    draw_centered(dr, "AMELIA EARHART", w * 0.5, 84, get_font(48, True, True), (236, 206, 134, 255))
    draw_centered(dr, "OPHELIA DUHME HALL RESIDENT  •  1935 – 1937", w * 0.5, 126, get_font(22, False, True), (222, 212, 190, 255))
    # Left sepia archival portrait frame
    dr.rectangle([72, 178, 376, 560], fill=(74, 58, 44, 255), outline=(146, 118, 70, 255), width=6)
    # Stylized vintage aviator silhouette portrait (tasteful sepia illustration)
    dr.ellipse([156, 230, 292, 378], fill=(214, 192, 158, 255))  # face
    dr.arc([148, 218, 300, 340], 180, 360, fill=(96, 72, 48, 255), width=28)  # aviator cap
    dr.ellipse([178, 266, 216, 294], fill=(120, 96, 68, 255), outline=(54, 40, 28, 255), width=4)  # goggles L
    dr.ellipse([232, 266, 270, 294], fill=(120, 96, 68, 255), outline=(54, 40, 28, 255), width=4)  # goggles R
    dr.polygon([(118, 554), (156, 396), (292, 396), (330, 554)], fill=(88, 60, 38, 255))  # flight jacket
    dr.polygon([(192, 396), (256, 396), (236, 480), (208, 476)], fill=(238, 230, 212, 255))  # scarf
    # Right historic text & Lockheed Electra twin-engine silhouette
    draw_centered(dr, "PURDUE AERONAUTICAL ADVISOR", 686, 218, get_font(26, True, True), (94, 40, 32, 255))
    draw_centered(dr, "“Adventure is worthwhile in itself.”", 686, 292, get_font(32, True, True), (48, 36, 26, 255))
    lines = [
        "While serving as Purdue's counselor on careers",
        "for women and advisor in aeronautics, Amelia",
        "Earhart lived here in Ophelia Duhme Hall —",
        "Purdue's first women's residence hall (1934).",
    ]
    for i, ln in enumerate(lines):
        draw_centered(dr, ln, 686, 364 + i * 36, get_font(22, False, True), (64, 52, 40, 255))
    # Minimalist gold Lockheed Electra 10E silhouette
    ax, ay = 686, 542
    dr.rectangle([ax - 150, ay - 6, ax + 150, ay + 6], fill=(148, 114, 54, 255))  # wings
    dr.polygon([(ax - 18, ay - 44), (ax + 18, ay - 44), (ax + 10, ay + 54), (ax - 10, ay + 54)], fill=(148, 114, 54, 255))  # fuselage
    dr.rectangle([ax - 46, ay + 42, ax + 46, ay + 50], fill=(148, 114, 54, 255))  # tailplane
    dr.rectangle([ax - 62, ay - 22, ax - 48, ay + 10], fill=(120, 88, 38, 255))  # eng L
    dr.rectangle([ax + 48, ay - 22, ax + 62, ay + 10], fill=(120, 88, 38, 255))  # eng R
    draw_centered(dr, "PURDUE UNIVERSITY ARCHIVES & WINDSOR HALLS", w * 0.5, 622, get_font(18, True, False), (112, 94, 68, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Earhart_Tribute.png"))


def make_windsor_dir():
    w, h = 768, 1024
    img = Image.new("RGBA", (w, h), (36, 28, 22, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([20, 20, w - 21, h - 21], outline=(198, 166, 98, 255), width=8)
    dr.rectangle([40, 40, w - 41, 210], fill=(108, 32, 28, 255))
    draw_centered(dr, "OPHELIA DUHME HALL", w * 0.5, 98, get_font(44, True, True), (238, 212, 146, 255))
    draw_centered(dr, "WINDSOR RESIDENCE HALLS  •  EST. 1934", w * 0.5, 162, get_font(22, False, False), (232, 224, 206, 255))
    entries = [
        ("LEVEL 4", "Attic Gable Study & Dormer Suites"),
        ("LEVEL 3", "Oriel Bay Lounge & Residential Wings"),
        ("LEVEL 2", "Oriel Bay Study & Residential Wings"),
        ("LEVEL 1", "Grand Lobby • Main Living Room"),
        ("", "Amelia Earhart Reading Room"),
        ("GROUND", "Rec Lounge • Laundry • Music Room"),
        ("", "Windsor Dining Tunnel Connector"),
    ]
    y = 285
    f_l = get_font(28, True, False)
    f_r = get_font(24, False, False)
    for left, right in entries:
        if left:
            dr.text((70, y), left, font=f_l, fill=(214, 182, 108, 255))
        dr.text((230, y + 3), right, font=f_r, fill=(236, 230, 218, 255))
        y += 88 if left else 64
    draw_centered(dr, "209 N. RUSSELL ST.  •  WEST LAFAYETTE, IN", w * 0.5, 944, get_font(20, False, False), (186, 168, 128, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Windsor_Dir.png"))


def make_tunnel_sign():
    w, h = 1024, 256
    img = Image.new("RGBA", (w, h), (44, 34, 26, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([12, 12, w - 13, h - 13], outline=(206, 174, 102, 255), width=6)
    draw_centered(dr, "WINDSOR TUNNEL  ↑", w * 0.5, 92, get_font(56, True, False), (238, 212, 140, 255))
    draw_centered(dr, "SHEALY HALL  •  WOOD HALL  •  WINDSOR DINING COURT", w * 0.5, 178, get_font(26, False, False), (228, 224, 214, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Tunnel_Sign.png"))


def make_floral_upholstery():
    # Photo-matched R&G Collaborative 2008 crimson-orange-gold maple leaf upholstery fabric (rgcollaborative_image1.jpg)
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (222, 168, 86, 255))
    dr = ImageDraw.Draw(img)
    # Repeating stylized autumn maple/botanical pattern in rich crimson, terracotta, burnt orange & gold
    cols = [(168, 34, 24, 255), (198, 62, 28, 255), (138, 24, 20, 255), (218, 128, 46, 255)]
    for gy in range(8):
        for gx in range(8):
            cx = (gx + 0.5 + (0.35 if gy % 2 else 0.0)) * (w / 8.0)
            cy = (gy + 0.5) * (h / 8.0)
            col = cols[(gx * 3 + gy * 5) % len(cols)]
            ang0 = ((gx * 47 + gy * 71) % 360)
            for lobe in range(5):
                a = math.radians(ang0 + lobe * 72)
                lx = cx + 16 * math.cos(a)
                ly = cy + 16 * math.sin(a)
                dr.ellipse([lx - 13, ly - 13, lx + 13, ly + 13], fill=col)
            dr.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=col)
    img.save(os.path.join(OUT_DIR, "DUHME_Floral_Upholstery.png"))


def make_carpet_amber():
    # Photo-matched warm amber-gold swirling medallion carpet (rgcollaborative_image1.jpg)
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (196, 134, 52, 255))
    dr = ImageDraw.Draw(img)
    for r in range(4):
        for c in range(4):
            cx = c * 128 + 64
            cy = r * 128 + 64
            dr.arc([cx - 58, cy - 58, cx + 58, cy + 58], 0, 360, fill=(224, 168, 76, 255), width=6)
            dr.arc([cx - 38, cy - 38, cx + 38, cy + 38], 30, 300, fill=(166, 102, 34, 255), width=5)
            dr.arc([cx - 88, cy - 88, cx + 88, cy + 88], 180, 330, fill=(212, 152, 64, 255), width=4)
    img.save(os.path.join(OUT_DIR, "DUHME_Carpet_Amber.png"))


def make_purdue_art():
    # Refined museum-matted architectural etching: "WINDSOR COURTYARD • 1934"
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (238, 232, 220, 255))
    dr = ImageDraw.Draw(img)
    # Double linen mat border
    dr.rectangle([18, 18, w - 19, h - 19], outline=(168, 156, 136, 255), width=3)
    dr.rectangle([54, 42, w - 55, h - 84], fill=(226, 218, 202, 255), outline=(92, 76, 58, 255), width=4)
    # Subtle sepia architectural wash sky & lawn
    dr.rectangle([58, 46, w - 59, 286], fill=(214, 212, 204, 255))
    dr.rectangle([58, 286, w - 59, h - 88], fill=(184, 182, 166, 255))
    # Crisp fine-line Tudor elevation etching (Walter Scholer 1934 style!)
    ink = (64, 52, 42, 255)
    soft = (112, 96, 80, 255)
    cx = w * 0.5
    # Central pointed gable & flanking wings in sepia ink linework
    dr.polygon([(cx - 115, 290), (cx - 115, 168), (cx, 78), (cx + 115, 168), (cx + 115, 290)], fill=(176, 138, 118, 255), outline=ink)
    dr.polygon([(cx - 260, 290), (cx - 260, 178), (cx - 115, 168), (cx - 115, 290)], fill=(166, 132, 114, 255), outline=ink)
    dr.polygon([(cx + 115, 290), (cx + 115, 168), (cx + 260, 178), (cx + 260, 290)], fill=(166, 132, 114, 255), outline=ink)
    # Steep slate roof hatching
    dr.polygon([(cx - 275, 178), (cx - 115, 168), (cx - 95, 122), (cx - 235, 122)], fill=(96, 98, 102, 255), outline=ink)
    dr.polygon([(cx + 115, 168), (cx + 275, 178), (cx + 235, 122), (cx + 95, 122)], fill=(96, 98, 102, 255), outline=ink)
    # Limestone oriel bay & pointed Tudor archway
    dr.rectangle([cx - 32, 138, cx + 32, 242], fill=(224, 218, 204, 255), outline=ink, width=3)
    dr.rectangle([cx - 22, 148, cx + 22, 182], fill=(82, 86, 92, 255), outline=ink, width=2)
    dr.rectangle([cx - 22, 198, cx + 22, 232], fill=(82, 86, 92, 255), outline=ink, width=2)
    dr.pieslice([cx - 24, 252, cx + 24, 312], 180, 360, fill=(72, 56, 44, 255), outline=ink, width=3)
    # Fine architectural hatching & caption
    for wx in (-220, -172, -82, 54, 144, 192):
        for wy in (192, 242):
            dr.rectangle([cx + wx, wy, cx + wx + 28, wy + 34], fill=(96, 100, 104, 255), outline=(228, 222, 210, 255), width=2)
    # Diamond courtyard path lines
    dr.line([(cx, 294), (cx - 120, h - 88)], fill=soft, width=2)
    dr.line([(cx, 294), (cx + 120, h - 88)], fill=soft, width=2)
    draw_centered(dr, "OPHELIA DUHME HALL  •  WINDSOR COURTYARD  •  EST. 1934", cx, h - 46, get_font(20, True, True), ink)
    img.save(os.path.join(OUT_DIR, "DUHME_Purdue_Art.png"))


def make_art_bell_tower():
    # Refined museum-matted gold & charcoal architectural engraving: "PURDUE BELL TOWER"
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (238, 234, 224, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([18, 18, w - 19, h - 19], outline=(176, 152, 98, 255), width=3)
    dr.rectangle([54, 42, w - 55, h - 84], fill=(38, 42, 48, 255), outline=(182, 150, 82, 255), width=4)
    gold = (214, 182, 104, 255)
    soft_g = (154, 130, 76, 255)
    cx = w * 0.5
    # Architectural sky grid lines
    for gy in range(86, 390, 48):
        dr.line([(62, gy), (w - 63, gy)], fill=(52, 56, 62, 255), width=1)
    # Iconic Purdue Bell Tower silhouette in fine gold linework
    dr.rectangle([cx - 56, 134, cx + 56, 404], fill=(56, 52, 48, 255), outline=gold, width=3)
    dr.rectangle([cx - 66, 124, cx + 66, 138], fill=(176, 146, 82, 255), outline=gold, width=2)
    # Open carillon belfry & pyramid spire
    dr.rectangle([cx - 44, 86, cx + 44, 124], outline=gold, width=3)
    dr.polygon([(cx - 46, 86), (cx, 54), (cx + 46, 86)], fill=(176, 146, 82, 255), outline=gold)
    # Clock dial & vertical brick pilasters
    dr.ellipse([cx - 28, 152, cx + 28, 208], fill=(232, 226, 210, 255), outline=gold, width=4)
    dr.line([(cx, 180), (cx, 160)], fill=(38, 42, 48, 255), width=4)
    dr.line([(cx, 180), (cx + 16, 180)], fill=(38, 42, 48, 255), width=4)
    for px in (-38, -14, 14, 38):
        dr.line([(cx + px, 224), (cx + px, 396)], fill=soft_g, width=2)
    # Arched base portal
    dr.pieslice([cx - 24, 330, cx + 24, 404], 180, 360, fill=(28, 30, 34, 255), outline=gold, width=3)
    # Flanking minimalist campus trees
    for sx in (-170, 170):
        dr.ellipse([cx + sx - 44, 276, cx + sx + 44, 364], outline=soft_g, width=2)
        dr.line([(cx + sx, 364), (cx + sx, 404)], fill=soft_g, width=3)
    draw_centered(dr, "PURDUE BELL TOWER  •  WEST LAFAYETTE, INDIANA", cx, h - 46, get_font(20, True, True), (52, 44, 34, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Art_BellTower.png"))


def make_art_botanical():
    # Refined museum-matted botanical plate: "LIRIODENDRON TULIPIFERA • INDIANA STATE TREE"
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (242, 238, 228, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([18, 18, w - 19, h - 19], outline=(136, 148, 124, 255), width=3)
    dr.rectangle([54, 42, w - 55, h - 84], fill=(234, 230, 218, 255), outline=(92, 104, 82, 255), width=3)
    cx = w * 0.5
    stem = (78, 92, 62, 255)
    leaf1 = (104, 128, 84, 255)
    leaf2 = (132, 152, 104, 255)
    petal = (206, 172, 82, 255)
    # Graceful curved botanical stem & tulip poplar leaves
    dr.line([(cx - 140, 388), (cx - 20, 230), (cx + 90, 118)], fill=stem, width=6)
    dr.line([(cx - 42, 260), (cx + 120, 290)], fill=stem, width=4)
    dr.line([(cx + 12, 198), (cx - 125, 154)], fill=stem, width=4)
    # Stylized symmetrical botanical leaves
    for (lx, ly, r, col) in [
        (cx - 135, 150, 56, leaf1), (cx + 135, 294, 54, leaf2),
        (cx - 96, 300, 48, leaf2), (cx + 96, 196, 46, leaf1),
    ]:
        dr.polygon([(lx, ly - r), (lx + r * 0.78, ly - r * 0.15), (lx + r * 0.45, ly + r * 0.78),
                    (lx - r * 0.45, ly + r * 0.78), (lx - r * 0.78, ly - r * 0.15)], fill=col, outline=stem)
        dr.line([(lx, ly - r * 0.8), (lx, ly + r * 0.75)], fill=stem, width=2)
    # Golden tulip-poplar blossom at upper branch tip
    bx, by = cx + 92, 114
    for dx, dy in [(-24, -10), (0, -24), (24, -10)]:
        dr.ellipse([bx + dx - 22, by + dy - 30, bx + dx + 22, by + dy + 22], fill=petal, outline=(142, 108, 42, 255), width=3)
    draw_centered(dr, "LIRIODENDRON TULIPIFERA  •  WINDSOR GARDENS PLATE IV", cx, h - 46, get_font(19, True, True), (64, 72, 54, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Art_Botanical.png"))


def make_art_aviation():
    # Refined vintage navy blueprint print: "LOCKHEED ELECTRA 10E • PURDUE AERONAUTICS 1936"
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (236, 232, 222, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([18, 18, w - 19, h - 19], outline=(58, 78, 108, 255), width=3)
    dr.rectangle([50, 38, w - 51, h - 82], fill=(28, 48, 78, 255), outline=(218, 212, 194, 255), width=4)
    line_c = (224, 232, 242, 255)
    grid_c = (44, 70, 106, 255)
    # Blueprint technical grid
    for gx in range(74, w - 54, 36):
        dr.line([(gx, 42), (gx, h - 86)], fill=grid_c, width=1)
    for gy in range(62, h - 86, 36):
        dr.line([(54, gy), (w - 55, gy)], fill=grid_c, width=1)
    cx, cy = w * 0.5, 226
    # Crisp top-down blueprint planform of Amelia Earhart's twin-engine Electra 10E!
    dr.polygon([(cx - 24, cy - 115), (cx + 24, cy - 115), (cx + 14, cy + 125), (cx - 14, cy + 125)], outline=line_c, width=4)
    dr.polygon([(cx - 245, cy - 16), (cx + 245, cy - 16), (cx + 235, cy + 28), (cx - 235, cy + 28)], outline=line_c, width=4)
    dr.rectangle([cx - 82, cy + 104, cx + 82, cy + 126], outline=line_c, width=3)  # tailplane
    dr.rectangle([cx - 84, cy + 94, cx - 74, cy + 134], fill=line_c)  # twin rudder L
    dr.rectangle([cx + 74, cy + 94, cx + 84, cy + 134], fill=line_c)  # twin rudder R
    for ex in (-88, 88):
        dr.rectangle([cx + ex - 16, cy - 48, cx + ex + 16, cy + 22], outline=line_c, width=3)  # engine nacelles
        dr.line([(cx + ex - 28, cy - 54), (cx + ex + 28, cy - 54)], fill=(224, 188, 92, 255), width=3)  # prop arcs
    draw_centered(dr, "PURDUE AERONAUTICS  •  LOCKHEED ELECTRA 10E  •  1936", cx, h - 46, get_font(19, True, True), (36, 48, 66, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Art_Aviation.png"))


def make_exit_sign():
    w, h = 512, 256
    img = Image.new("RGBA", (w, h), (22, 24, 26, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([14, 14, w - 15, h - 15], fill=(18, 20, 22, 255), outline=(218, 222, 226, 255), width=8)
    draw_centered(dr, "EXIT", w * 0.5, h * 0.5, get_font(128, True, False), (235, 38, 32, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Exit_Sign.png"))


if __name__ == "__main__":
    make_plaque_bronze()
    make_tudor_crest()
    make_stained_glass()
    make_earhart_tribute()
    make_windsor_dir()
    make_tunnel_sign()
    make_floral_upholstery()
    make_carpet_amber()
    make_purdue_art()
    make_art_bell_tower()
    make_art_botanical()
    make_art_aviation()
    make_exit_sign()
    print(f"Generated 13 Duhme Hall RGBA textures in {OUT_DIR}")
