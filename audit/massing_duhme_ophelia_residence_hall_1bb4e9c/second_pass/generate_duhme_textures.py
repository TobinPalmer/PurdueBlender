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
    # Framed Purdue Windsor Courtyard & Tudor Gable painting
    w, h = 768, 512
    img = Image.new("RGBA", (w, h), (168, 198, 224, 255))
    dr = ImageDraw.Draw(img)
    # Soft sky gradient bands
    for i in range(6):
        dr.rectangle([0, i * 44, w, (i + 1) * 44], fill=(154 + i * 10, 186 + i * 8, 218 + i * 4, 255))
    # Courtyard lawn & diamond walkway
    dr.rectangle([0, 290, w, h], fill=(92, 126, 72, 255))
    dr.polygon([(w * 0.45, 290), (w * 0.55, 290), (w * 0.68, h), (w * 0.32, h)], fill=(208, 198, 178, 255))
    # Iconic Windsor Tudor brick gable silhouette in background
    dr.rectangle([210, 170, 558, 300], fill=(132, 64, 48, 255))
    dr.polygon([(270, 170), (384, 72), (498, 170)], fill=(138, 68, 52, 255), outline=(218, 210, 192, 255))
    # Slate roof wings
    dr.polygon([(170, 170), (285, 170), (320, 118), (205, 118)], fill=(66, 68, 72, 255))
    dr.polygon([(483, 170), (598, 170), (563, 118), (448, 118)], fill=(66, 68, 72, 255))
    # Stone oriel bay accent
    dr.rectangle([358, 152, 410, 248], fill=(214, 206, 188, 255))
    dr.rectangle([366, 166, 402, 200], fill=(64, 72, 82, 255))
    dr.rectangle([366, 212, 402, 242], fill=(64, 72, 82, 255))
    # Autumn Purdue oak trees flanking
    for tx, ty, tr, tc in [(120, 220, 74, (176, 108, 42, 255)), (648, 212, 78, (152, 62, 34, 255)), (200, 258, 48, (94, 124, 58, 255)), (576, 254, 52, (194, 146, 52, 255))]:
        dr.rectangle([tx - 8, ty + 32, tx + 8, 340], fill=(74, 54, 38, 255))
        dr.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=tc)
    img.save(os.path.join(OUT_DIR, "DUHME_Purdue_Art.png"))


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
    make_exit_sign()
    print(f"Generated 10 Duhme Hall RGBA textures in {OUT_DIR}")
