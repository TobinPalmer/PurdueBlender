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
    # Refined museum-grade archival sepia/bronze tribute plaque for Amelia Earhart (1935-1937 Duhme Hall resident)
    w, h = 1024, 680
    img = Image.new("RGBA", (w, h), (236, 228, 210, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([16, 16, w - 17, h - 17], outline=(78, 56, 36, 255), width=10)
    dr.rectangle([34, 34, w - 35, h - 35], outline=(172, 138, 76, 255), width=4)
    dr.rectangle([48, 48, w - 49, 152], fill=(56, 38, 26, 255))
    draw_centered(dr, "AMELIA EARHART", w * 0.5, 86, get_font(52, True, True), (234, 202, 128, 255))
    draw_centered(dr, "OPHELIA DUHME HALL RESIDENT  •  1935 – 1937", w * 0.5, 130, get_font(22, False, True), (222, 212, 192, 255))
    # Left archival engraving panel: Compass Rose & Transatlantic Chart (zero clipart!)
    dr.rectangle([68, 178, 412, 570], fill=(46, 36, 28, 255), outline=(172, 138, 76, 255), width=5)
    dr.rectangle([82, 192, 398, 556], outline=(112, 92, 62, 255), width=2)
    for gx in range(114, 390, 44):
        dr.line([(gx, 196), (gx, 552)], fill=(66, 54, 42, 255), width=1)
    for gy in range(224, 550, 44):
        dr.line([(86, gy), (394, gy)], fill=(66, 54, 42, 255), width=1)
    rcx, rcy = 240, 348
    gold = (216, 182, 102, 255)
    soft_g = (154, 126, 72, 255)
    dr.ellipse([rcx - 104, rcy - 104, rcx + 104, rcy + 104], outline=soft_g, width=3)
    dr.ellipse([rcx - 86, rcy - 86, rcx + 86, rcy + 86], outline=gold, width=2)
    for deg in range(0, 360, 45):
        a = math.radians(deg)
        r_out = 102 if (deg % 90 == 0) else 72
        a1 = math.radians(deg - 12)
        a2 = math.radians(deg + 12)
        pts_s = [(rcx, rcy), (rcx + 22 * math.cos(a1), rcy + 22 * math.sin(a1)),
                 (rcx + r_out * math.cos(a), rcy + r_out * math.sin(a)),
                 (rcx + 22 * math.cos(a2), rcy + 22 * math.sin(a2))]
        dr.polygon(pts_s, fill=gold if (deg % 90 == 0) else soft_g, outline=(46, 36, 28, 255))
    dr.ellipse([rcx - 18, rcy - 18, rcx + 18, rcy + 18], fill=(56, 38, 26, 255), outline=gold, width=3)
    draw_centered(dr, "N", rcx, rcy - 122, get_font(20, True, True), gold)
    draw_centered(dr, "LOCKHEED ELECTRA 10E", rcx, 496, get_font(18, True, True), gold)
    draw_centered(dr, "PURDUE RESEARCH FOUNDATION", rcx, 524, get_font(14, False, True), (204, 192, 168, 255))
    draw_centered(dr, "PURDUE AERONAUTICAL ADVISOR", 704, 214, get_font(26, True, True), (104, 36, 28, 255))
    dr.line([(500, 240), (908, 240)], fill=(172, 138, 76, 255), width=2)
    draw_centered(dr, "“Adventure is worthwhile in itself.”", 704, 282, get_font(31, True, True), (48, 36, 26, 255))
    lines = [
        "While serving as Purdue's counselor on careers",
        "for women and advisor in aeronautics, Amelia",
        "Earhart lived here in Ophelia Duhme Hall —",
        "Purdue's first women's residence hall (1934).",
    ]
    for i, ln in enumerate(lines):
        draw_centered(dr, ln, 704, 346 + i * 36, get_font(22, False, True), (62, 50, 38, 255))
    ax, ay = 704, 528
    dr.polygon([(ax - 165, ay - 6), (ax + 165, ay - 6), (ax + 152, ay + 12), (ax - 152, ay + 12)], fill=(142, 108, 48, 255))
    dr.polygon([(ax - 16, ay - 46), (ax + 16, ay - 46), (ax + 10, ay + 54), (ax - 10, ay + 54)], fill=(142, 108, 48, 255))
    dr.rectangle([ax - 48, ay + 42, ax + 48, ay + 52], fill=(142, 108, 48, 255))
    dr.rectangle([ax - 64, ay - 22, ax - 48, ay + 12], fill=(108, 78, 32, 255))
    dr.rectangle([ax + 48, ay - 22, ax + 64, ay + 12], fill=(108, 78, 32, 255))
    draw_centered(dr, "PURDUE UNIVERSITY ARCHIVES  •  WINDSOR RESIDENCE HALLS", w * 0.5, 622, get_font(18, True, False), (104, 86, 62, 255))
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
    # Refined museum-matted crimson, gold & charcoal Tudor architectural gallery composition (matches 2008 R&G Living Room palette!)
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (238, 232, 220, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([18, 18, w - 19, h - 19], outline=(168, 146, 108, 255), width=3)
    dr.rectangle([50, 38, w - 51, h - 82], fill=(42, 34, 30, 255), outline=(176, 144, 82, 255), width=4)
    cx = w * 0.5
    dr.rectangle([56, 44, w - 57, 178], fill=(54, 42, 36, 255))
    dr.rectangle([56, 178, w - 57, 274], fill=(128, 42, 32, 255))
    dr.rectangle([56, 274, w - 57, 346], fill=(186, 126, 48, 255))
    dr.rectangle([56, 346, w - 57, h - 88], fill=(64, 48, 36, 255))
    gold = (224, 194, 118, 255)
    soft_g = (176, 144, 82, 255)
    for ox in (-190, 0, 190):
        dr.arc([cx + ox - 76, 98, cx + ox + 76, 354], 180, 360, fill=gold, width=4)
        dr.line([(cx + ox - 76, 226), (cx + ox - 76, 390)], fill=soft_g, width=3)
        dr.line([(cx + ox + 76, 226), (cx + ox + 76, 390)], fill=soft_g, width=3)
    dr.ellipse([cx - 46, 148, cx + 46, 240], outline=gold, width=4)
    dr.ellipse([cx - 28, 166, cx + 28, 222], outline=soft_g, width=2)
    for gx in range(88, w - 80, 96):
        dr.line([(gx, 48), (gx, h - 92)], fill=(96, 76, 56, 255), width=1)
    draw_centered(dr, "WINDSOR ARCHES  •  OPHELIA DUHME HALL  •  1934", cx, h - 46, get_font(20, True, True), (58, 46, 36, 255))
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


def make_room_plaques():
    # Crisp 4x4 atlas of engraved bronze/cream Windsor corridor room number plaques (102..408)
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (48, 36, 24, 255))
    dr = ImageDraw.Draw(img)
    nums = [
        "102", "104", "106", "108",
        "202", "204", "206", "208",
        "210", "212", "302", "304",
        "402", "404", "406", "408",
    ]
    cw, ch = w // 4, h // 4
    f_num = get_font(44, True, True)
    f_sub = get_font(13, True, False)
    for idx, num in enumerate(nums):
        r, c = divmod(idx, 4)
        x0, y0 = c * cw, r * ch
        dr.rectangle([x0 + 6, y0 + 6, x0 + cw - 7, y0 + ch - 7], fill=(54, 40, 26, 255), outline=(206, 174, 102, 255), width=4)
        draw_centered(dr, "DUHME", x0 + cw * 0.5, y0 + 30, f_sub, (198, 170, 106, 255))
        draw_centered(dr, num, x0 + cw * 0.5, y0 + 74, f_num, (240, 224, 176, 255))
        for di in range(4):
            dr.ellipse([x0 + 44 + di * 12, y0 + 104, x0 + 49 + di * 12, y0 + 109], fill=(198, 170, 106, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Room_Plaques.png"))


def make_laundry_sign():
    w, h = 768, 320
    img = Image.new("RGBA", (w, h), (44, 34, 26, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([14, 14, w - 15, h - 15], outline=(204, 172, 102, 255), width=6)
    dr.rectangle([28, 28, w - 29, h - 29], outline=(146, 122, 74, 255), width=2)
    draw_centered(dr, "WINDSOR LAUNDRY ROOM", w * 0.5, 118, get_font(46, True, True), (236, 210, 142, 255))
    draw_centered(dr, "OPHELIA DUHME HALL  •  GROUND LEVEL", w * 0.5, 206, get_font(24, False, False), (224, 218, 206, 255))
    img.save(os.path.join(OUT_DIR, "DUHME_Laundry_Sign.png"))


def make_sheet_music():
    w, h = 512, 384
    img = Image.new("RGBA", (w, h), (244, 238, 224, 255))
    dr = ImageDraw.Draw(img)
    ink = (36, 32, 28, 255)
    dr.rectangle([8, 8, w - 9, h - 9], outline=(196, 188, 170, 255), width=3)
    dr.line([(w // 2, 14), (w // 2, h - 14)], fill=(176, 168, 152, 255), width=4)
    draw_centered(dr, "SONATA IN G", w * 0.25, 34, get_font(18, True, True), ink)
    draw_centered(dr, "ALLEGRO", w * 0.75, 34, get_font(18, True, True), ink)
    for page_x0 in (24, w // 2 + 18):
        page_x1 = page_x0 + w // 2 - 42
        for staff_i in range(4):
            sy0 = 66 + staff_i * 76
            for ln in range(5):
                dr.line([(page_x0, sy0 + ln * 9), (page_x1, sy0 + ln * 9)], fill=(86, 80, 72, 255), width=1)
            for m in range(4):
                mx = page_x0 + 22 + m * 52
                dr.line([(mx + 38, sy0), (mx + 38, sy0 + 36)], fill=ink, width=2)
                for ni in range(3):
                    nx = mx + ni * 12
                    ny = sy0 + ((staff_i * 7 + m * 3 + ni * 5) % 5) * 8
                    dr.ellipse([nx - 4, ny - 3, nx + 4, ny + 3], fill=ink)
                    dr.line([(nx + 4, ny), (nx + 4, ny - 18)], fill=ink, width=2)
    img.save(os.path.join(OUT_DIR, "DUHME_Sheet_Music.png"))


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
    make_room_plaques()
    make_laundry_sign()
    make_sheet_music()
    print(f"Generated 16 Duhme Hall RGBA textures in {OUT_DIR}")
