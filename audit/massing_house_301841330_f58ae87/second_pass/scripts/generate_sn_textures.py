import math, os, random
from PIL import Image, ImageDraw, ImageFont

BID = "massing_house_301841330_f58ae87"
TEX_DIR = os.path.join("audit", BID, "second_pass", "textures")
os.makedirs(TEX_DIR, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
if not os.path.exists(FONT_SANS):
    FONT_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def fnt(sz, sans=False):
    return ImageFont.truetype(FONT_SANS if sans else FONT_BOLD, sz)

def save_ss(im, name, scale=2):
    if scale > 1:
        im = im.resize((im.width // scale, im.height // scale), Image.Resampling.LANCZOS)
    im.save(os.path.join(TEX_DIR, name), "PNG")

def draw_star5(dr, cx, cy, r_out, r_in, fill, outline=None, width=2):
    pts = []
    for k in range(10):
        a = -math.pi / 2.0 + k * math.pi / 5.0
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    dr.polygon(pts, fill=fill, outline=outline)
    if outline and width > 1:
        dr.line(pts + [pts[0]], fill=outline, width=width)

# 1. Multi-tone Purdue Red-Brown Running-Bond Brick (1024x1024)
def make_brick():
    W, H = 1024, 1024
    rng = random.Random(1891)
    im = Image.new("RGBA", (W, H), (168, 160, 148, 255))  # light warm mortar
    dr = ImageDraw.Draw(im)
    rows = 24; cols = 8
    rh = H // rows; cw = W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + off + 3; y0 = r * rh + 3
            x1 = (c + 1) * cw + off - 3; y1 = (r + 1) * rh - 3
            # Realistic red-brown & occasional clinker brick variation matching gsv_01..04
            t = rng.random()
            if t < 0.14:
                col = (92 + rng.randint(-8, 8), 54 + rng.randint(-6, 6), 44 + rng.randint(-5, 5), 255)
            elif t < 0.35:
                col = (146 + rng.randint(-10, 10), 74 + rng.randint(-7, 7), 56 + rng.randint(-6, 6), 255)
            else:
                col = (128 + rng.randint(-10, 10), 62 + rng.randint(-7, 7), 48 + rng.randint(-6, 6), 255)
            dr.rectangle([x0, y0, x1, y1], fill=col)
            # Subtle brick speckle
            ax0, ax1 = max(0, x0), min(W - 1, x1)
            ay0, ay1 = max(0, y0), min(H - 1, y1)
            if ax1 > ax0 and ay1 > ay0:
                for _ in range(10):
                    sx = rng.randint(ax0, ax1)
                    sy = rng.randint(ay0, ay1)
                    d = rng.randint(-14, 10)
                    dr.point((sx, sy), fill=(max(0, col[0]+d), max(0, col[1]+d), max(0, col[2]+d), 255))
    im.save(os.path.join(TEX_DIR, "sn_brick_red.png"))

# 2. Rough-Cut Coursed Pale Indiana Limestone Plinth & Surrounds (1024x1024)
def make_limestone():
    W, H = 1024, 1024
    rng = random.Random(1990)
    im = Image.new("RGBA", (W, H), (148, 144, 136, 255))
    dr = ImageDraw.Draw(im)
    y = 0; row = 0
    while y < H:
        rh = rng.choice([76, 92, 108])
        y1 = min(H, y + rh)
        x = -(row % 2) * 85
        while x < W:
            bw = rng.choice([180, 220, 260, 310])
            x1 = x + bw
            base = rng.randint(196, 218)
            col = (base + rng.randint(-4, 4), base - 3 + rng.randint(-3, 3), base - 11 + rng.randint(-4, 4), 255)
            dr.rectangle([x + 3, y + 3, x1 - 3, y1 - 3], fill=col)
            # Rock-faced horizontal chisel striations
            for sy in range(y + 10, y1 - 8, 14):
                sh = rng.randint(-8, 6)
                dr.line([(x + 8, sy), (x1 - 8, sy)], fill=(base+sh, base-3+sh, base-11+sh, 255), width=2)
            x = x1
        y = y1; row += 1
    im.save(os.path.join(TEX_DIR, "sn_limestone_plinth.png"))

# 3. Charcoal Architectural Roof Shingles (1024x1024)
def make_slate():
    W, H = 1024, 1024
    rng = random.Random(42)
    im = Image.new("RGBA", (W, H), (36, 39, 43, 255))
    dr = ImageDraw.Draw(im)
    rows = 16; rh = H // rows
    for r in range(rows):
        y0 = r * rh; y1 = (r + 1) * rh
        x = -(r % 2) * 48
        while x < W:
            tw = rng.choice([96, 128, 160])
            v = rng.randint(48, 66)
            dr.rectangle([x + 2, y0 + 2, x + tw - 2, y1 - 3], fill=(v, v + 2, v + 5, 255))
            dr.line([(x + 2, y1 - 3), (x + tw - 2, y1 - 3)], fill=(26, 28, 32, 255), width=3)
            x += tw
    im.save(os.path.join(TEX_DIR, "sn_slate_shingle.png"))

# 4. Pale Grey-Tan LVT Wood Plank Floor (Blue Room & Dining Room — Spring 2022 photo!)
def make_plank(name, base_rgb, seed):
    W, H = 1024, 1024
    rng = random.Random(seed)
    im = Image.new("RGBA", (W, H), (base_rgb[0] - 24, base_rgb[1] - 24, base_rgb[2] - 22, 255))
    dr = ImageDraw.Draw(im)
    rows = 12; rh = H // rows
    for r in range(rows):
        y0 = r * rh; y1 = (r + 1) * rh
        x = -(r % 3) * 170
        while x < W:
            pw = rng.choice([340, 420, 512])
            d = rng.randint(-12, 12)
            col = (max(0, min(255, base_rgb[0]+d)), max(0, min(255, base_rgb[1]+d)), max(0, min(255, base_rgb[2]+d)), 255)
            dr.rectangle([x + 2, y0 + 2, x + pw - 2, y1 - 2], fill=col)
            for gy in range(y0 + 6, y1 - 4, 8):
                gd = rng.randint(-7, 7)
                dr.line([(x + 4, gy), (x + pw - 4, gy)], fill=(max(0, min(255, col[0]+gd)), max(0, min(255, col[1]+gd)), max(0, min(255, col[2]+gd)), 255), width=1)
            x += pw
    im.save(os.path.join(TEX_DIR, name))

# 5. Renovated 2F Bathroom Large-Format Horizontal White & Warm-Grey Wall Tile (Spring 2022 page_0!)
def make_bath_wall_tile():
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (165, 164, 160, 255))
    dr = ImageDraw.Draw(im)
    rows = 8; cols = 4
    rh = H // rows; cw = W // cols
    for r in range(rows):
        # Alternating crisp off-white & sleek warm-grey bands matching Spring 2022 2F Bath photo!
        is_grey = (r in (1, 2, 5))
        for c in range(cols):
            x0 = c * cw + 3; y0 = r * rh + 3
            x1 = (c + 1) * cw - 3; y1 = (r + 1) * rh - 3
            col = (182, 180, 174, 255) if is_grey else (240, 240, 237, 255)
            dr.rectangle([x0, y0, x1, y1], fill=col)
    im.save(os.path.join(TEX_DIR, "sn_bath_wall_tile.png"))

# 6. Renovated 2F Bathroom Geometric Grey-and-White Patterned Tile Floor (Spring 2022 page_0!)
def make_bath_floor_geo():
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (228, 229, 232, 255))
    dr = ImageDraw.Draw(im)
    cell = 128
    for r in range(H // cell):
        for c in range(W // cell):
            x0, y0 = c * cell, r * cell
            xm, ym = x0 + cell // 2, y0 + cell // 2
            x1, y1 = x0 + cell, y0 + cell
            dr.rectangle([x0, y0, x1, y1], outline=(165, 168, 174, 255), width=2)
            # Crisp chevron / interlocking geometric grey lines matching Spring 2022 2F Bath floor!
            dr.polygon([(xm, y0 + 12), (x1 - 12, ym), (xm, y1 - 12), (x0 + 12, ym)], outline=(128, 132, 140, 255), fill=(210, 212, 216, 255))
            dr.line([(x0 + 16, y0 + 16), (x1 - 16, y1 - 16)], fill=(150, 154, 162, 255), width=3)
            dr.line([(x1 - 16, y0 + 16), (x0 + 16, y1 - 16)], fill=(150, 154, 162, 255), width=3)
    im.save(os.path.join(TEX_DIR, "sn_bath_floor_geo.png"))

# 7. Commercial Kitchen Terracotta Quarry Tile & White Subway Tile
def make_kitchen_tiles():
    # Quarry tile
    W, H = 1024, 1024
    rng = random.Random(77)
    im = Image.new("RGBA", (W, H), (72, 60, 54, 255))
    dr = ImageDraw.Draw(im)
    n = 8; s = W // n
    for r in range(n):
        for c in range(n):
            d = rng.randint(-8, 8)
            dr.rectangle([c*s+5, r*s+5, (c+1)*s-5, (r+1)*s-5], fill=(156+d, 80+d//2, 60+d//2, 255))
    im.save(os.path.join(TEX_DIR, "sn_quarry_tile.png"))
    # White subway tile
    im2 = Image.new("RGBA", (W, H), (175, 178, 182, 255))
    dr2 = ImageDraw.Draw(im2)
    rows = 16; cols = 8; rh = H // rows; cw = W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2) else 0
        for c in range(-1, cols + 1):
            dr2.rectangle([c*cw+off+3, r*rh+3, (c+1)*cw+off-3, (r+1)*rh-3], fill=(242, 243, 240, 255))
    im2.save(os.path.join(TEX_DIR, "sn_subway_tile.png"))

# 8. Signature Signage & Heraldic Graphics (2x supersampled TrueType!)
def make_signage():
    # A. Dark Forest-Green "1301" Address Plaque above front double doors (gsv_01_zoom!)
    im = Image.new("RGBA", (640, 240), (22, 68, 44, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, 629, 229], outline=(238, 240, 232, 255), width=8)
    dr.text((320, 120), "1301", fill=(246, 248, 242, 255), font=fnt(132, sans=True), anchor="mm")
    save_ss(im, "sn_1301_plaque.png")

    # B. Iconic Black & Gold "Σ Ν" Porch Bench Backrest (gsv_01_zoom!)
    im = Image.new("RGBA", (1200, 480), (28, 30, 34, 255))
    dr = ImageDraw.Draw(im)
    for y in (120, 240, 360):
        dr.line([(0, y), (1200, y)], fill=(18, 19, 22, 255), width=6)
    dr.text((600, 240), "Σ  Ν", fill=(214, 172, 68, 255), font=fnt(310, sans=False), anchor="mm")
    save_ss(im, "sn_bench_letters.png")

    # C. Carved NW Limestone Cornerstone Plaque ("Σ Ν / 1891 • 1990", gsv_01 & gsv_04!)
    im = Image.new("RGBA", (720, 560), (206, 202, 190, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 699, 539], outline=(138, 134, 124, 255), width=10)
    dr.text((360, 210), "Σ Ν", fill=(68, 64, 58, 255), font=fnt(200), anchor="mm")
    dr.text((360, 410), "1891 • 1990", fill=(78, 74, 66, 255), font=fnt(78, sans=True), anchor="mm")
    save_ss(im, "sn_cornerstone.png")

    # D. NW Brick Monument Sign Limestone Tablet ("SIGMA NU / BETA ZETA / 1301", gsv_04!)
    im = Image.new("RGBA", (1280, 720), (212, 208, 196, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, 1255, 695], outline=(136, 132, 122, 255), width=12)
    dr.text((640, 210), "SIGMA NU", fill=(42, 40, 38, 255), font=fnt(156), anchor="mm")
    dr.text((640, 395), "BETA ZETA CHAPTER", fill=(142, 108, 36, 255), font=fnt(72, sans=True), anchor="mm")
    dr.text((640, 545), "1301 TOWER DRIVE  •  EST. 1891", fill=(64, 62, 58, 255), font=fnt(52, sans=True), anchor="mm")
    save_ss(im, "sn_monument_sign.png")

    # E. TRANSPARENT-ALPHA Huge Black Inlaid "Σ Ν" Blue Room Floor Monogram (Spring 2022 page_0 & page_2!)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.text((512, 512), "Σ Ν", fill=(26, 28, 32, 255), font=fnt(470), anchor="mm")
    save_ss(im, "sn_floor_monogram.png")

    # F. Heraldic Sigma Nu Coat of Arms & 5-Pointed White Star Plaque (Black, White & Gold!)
    im = Image.new("RGBA", (1024, 1280), (26, 28, 34, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, 994, 1250], outline=(212, 174, 72, 255), width=16)
    dr.rectangle([58, 58, 966, 1222], outline=(242, 242, 238, 255), width=6)
    dr.text((512, 155), "SIGMA NU", fill=(216, 180, 78, 255), font=fnt(118), anchor="mm")
    dr.text((512, 250), "BETA ZETA CHAPTER • PURDUE UNIVERSITY", fill=(235, 235, 230, 255), font=fnt(36, sans=True), anchor="mm")
    # 5-Pointed White Star badge w/ gold border & black center coil
    draw_star5(dr, 512, 620, 290, 122, fill=(246, 246, 242, 255), outline=(216, 180, 78, 255), width=12)
    dr.ellipse([432, 540, 592, 700], fill=(26, 28, 34, 255), outline=(216, 180, 78, 255), width=10)
    dr.text((512, 620), "ΣΝ", fill=(216, 180, 78, 255), font=fnt(78), anchor="mm")
    dr.text((512, 1020), "LOVE • TRUTH • HONOR", fill=(216, 180, 78, 255), font=fnt(64), anchor="mm")
    dr.text((512, 1125), "FOUNDED 1891 • 1301 TOWER DRIVE", fill=(228, 228, 222, 255), font=fnt(38, sans=True), anchor="mm")
    save_ss(im, "sn_coat_of_arms.png")

    # G. Beta Zeta Chapter Composite Wall
    im = Image.new("RGBA", (1600, 1040), (24, 26, 32, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([22, 22, 1578, 1018], outline=(212, 174, 72, 255), width=12)
    dr.text((800, 92), "SIGMA NU • BETA ZETA CHAPTER", fill=(218, 182, 78, 255), font=fnt(68), anchor="mm")
    dr.text((800, 158), "PURDUE UNIVERSITY • 1301 TOWER DRIVE • 2025–2026", fill=(232, 232, 228, 255), font=fnt(34, sans=True), anchor="mm")
    rng = random.Random(1891)
    for r in range(4):
        for c in range(10):
            x0 = 90 + c * 144; y0 = 215 + r * 190
            dr.rectangle([x0, y0, x0 + 114, y0 + 148], fill=(44, 48, 56, 255), outline=(212, 174, 72, 255), width=3)
            dr.ellipse([x0 + 36, y0 + 22, x0 + 78, y0 + 68], fill=(218, 186, 162, 255))
            dr.polygon([(x0 + 18, y0 + 146), (x0 + 36, y0 + 80), (x0 + 78, y0 + 80), (x0 + 96, y0 + 146)], fill=(26, 28, 34, 255))
            dr.rectangle([x0 + 14, y0 + 154, x0 + 100, y0 + 168], fill=(212, 174, 72, 255))
    save_ss(im, "sn_composite_wall.png")

    # H. Bum Room Wall Mural (Dark Navy & Gold White Star + "BETA ZETA • EST. 1891", Spring 2022 page_2!)
    im = Image.new("RGBA", (1800, 900), (22, 30, 44, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, 1772, 872], outline=(212, 174, 72, 255), width=14)
    draw_star5(dr, 320, 450, 210, 88, fill=(246, 246, 240, 255), outline=(212, 174, 72, 255), width=10)
    dr.ellipse([264, 394, 376, 506], fill=(22, 30, 44, 255), outline=(212, 174, 72, 255), width=8)
    dr.text((320, 450), "ΣΝ", fill=(216, 180, 78, 255), font=fnt(56), anchor="mm")
    dr.text((1120, 300), "SIGMA NU", fill=(218, 182, 78, 255), font=fnt(158), anchor="mm")
    dr.text((1120, 485), "BETA ZETA CHAPTER", fill=(242, 242, 236, 255), font=fnt(86, sans=True), anchor="mm")
    dr.text((1120, 625), "LOVE • TRUTH • HONOR  •  PURDUE EST. 1891", fill=(208, 176, 86, 255), font=fnt(44, sans=True), anchor="mm")
    save_ss(im, "sn_bum_room_mural.png")

    # I. Donor Recognition Plaque ("HONORING OUR LEGACY, SECURING OUR FUTURE", Spring 2022!)
    im = Image.new("RGBA", (1200, 900), (28, 28, 32, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, 1176, 876], outline=(212, 174, 72, 255), width=12)
    dr.text((600, 125), "HONORING OUR LEGACY,", fill=(218, 182, 78, 255), font=fnt(64), anchor="mm")
    dr.text((600, 205), "SECURING OUR FUTURE", fill=(218, 182, 78, 255), font=fnt(64), anchor="mm")
    dr.line([(160, 265), (1040, 265)], fill=(212, 174, 72, 255), width=4)
    for r in range(8):
        y = 325 + r * 62
        dr.rectangle([120, y, 520, y + 26], fill=(202, 174, 96, 255))
        dr.rectangle([680, y, 1080, y + 26], fill=(202, 174, 96, 255))
    save_ss(im, "sn_donor_plaque.png")

    # J. Purdue Bell Tower & Grand Prix Print
    im = Image.new("RGBA", (1024, 800), (242, 238, 228, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, 982, 650], fill=(166, 198, 224, 255))
    dr.rectangle([42, 470, 982, 650], fill=(92, 134, 72, 255))
    # Stylized Purdue Bell Tower silhouette
    dr.rectangle([466, 150, 558, 560], fill=(156, 74, 52, 255))
    dr.polygon([(452, 150), (572, 150), (512, 82)], fill=(198, 186, 160, 255))
    dr.ellipse([488, 210, 536, 258], fill=(242, 238, 228, 255), outline=(48, 44, 40, 255), width=4)
    dr.text((512, 725), "PURDUE UNIVERSITY • WEST LAFAYETTE", fill=(36, 34, 32, 255), font=fnt(40, sans=True), anchor="mm")
    save_ss(im, "sn_purdue_art.png")

    # K. 3F Study Room Whiteboard (MA 265 & ME 270 notes)
    im = Image.new("RGBA", (1280, 720), (246, 248, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, 1268, 708], outline=(168, 174, 182, 255), width=12)
    dr.text((100, 95), "BETA ZETA STUDY ROOM — EXAM REVIEW", fill=(28, 62, 118, 255), font=fnt(46, sans=True))
    dr.line([(90, 165), (1180, 165)], fill=(40, 88, 156, 255), width=4)
    dr.text((110, 225), "• ME 270 Statics: ΣF = 0, ΣM = 0", fill=(32, 36, 44, 255), font=fnt(40, sans=True))
    dr.text((110, 315), "• MA 265 Linear Algebra: Av = λv", fill=(168, 38, 38, 255), font=fnt(40, sans=True))
    dr.text((110, 405), "• Grand Prix Kart #18 — Chassis Alignment Sat 10 AM", fill=(28, 112, 54, 255), font=fnt(38, sans=True))
    dr.text((110, 500), "• Chapter Meeting: Sunday 7:00 PM (Blue Room)", fill=(32, 36, 44, 255), font=fnt(38, sans=True))
    save_ss(im, "sn_whiteboard.png")

    # L. Beta Zeta Purdue Grand Prix Garage Banner (for Workshop int_07!)
    im = Image.new("RGBA", (1400, 640), (20, 22, 28, 255))
    dr = ImageDraw.Draw(im)
    sq = 40
    for r in range(2):
        for c in range(1400 // sq):
            col = (242, 242, 238, 255) if (r + c) % 2 == 0 else (24, 26, 30, 255)
            dr.rectangle([c * sq, r * sq, (c + 1) * sq, (r + 1) * sq], fill=col)
            dr.rectangle([c * sq, 640 - (r + 1) * sq, (c + 1) * sq, 640 - r * sq], fill=col)
    dr.rectangle([18, 92, 1382, 548], outline=(214, 174, 68, 255), width=10)
    dr.text((700, 210), "BETA ZETA GRAND PRIX", fill=(218, 180, 74, 255), font=fnt(94), anchor="mm")
    dr.text((700, 340), "PURDUE RACING TEAM  #18", fill=(244, 244, 240, 255), font=fnt(64, sans=True), anchor="mm")
    dr.text((700, 455), "SIGMA NU FRATERNITY  •  WEST LAFAYETTE, IN", fill=(198, 166, 78, 255), font=fnt(40, sans=True), anchor="mm")
    save_ss(im, "sn_gp_banner.png")

    # M. Open Two-Page Printed Piano Sheet Music (for Blue Room upright piano int_03!)
    im = Image.new("RGBA", (800, 520), (246, 242, 232, 255))
    dr = ImageDraw.Draw(im)
    dr.line([(400, 12), (400, 508)], fill=(176, 170, 158, 255), width=5)
    dr.text((200, 48), "THE WHITE STAR", fill=(32, 32, 36, 255), font=fnt(28), anchor="mm")
    dr.text((600, 48), "HAIL PURDUE!", fill=(32, 32, 36, 255), font=fnt(28), anchor="mm")
    rng_m = random.Random(1891)
    for page_x in (36, 434):
        for sy in (98, 198, 298, 398):
            for l in range(5):
                dr.line([(page_x, sy + l * 10), (page_x + 330, sy + l * 10)], fill=(52, 52, 56, 255), width=2)
            for bx in (0, 110, 220, 330):
                dr.line([(page_x + bx, sy), (page_x + bx, sy + 40)], fill=(42, 42, 46, 255), width=2)
            for ni in range(11):
                nx = page_x + 22 + ni * 28
                ny = sy + rng_m.randint(0, 36)
                dr.ellipse([nx - 6, ny - 4, nx + 6, ny + 4], fill=(24, 24, 28, 255))
                dr.line([(nx + 5, ny), (nx + 5, ny - 26)], fill=(24, 24, 28, 255), width=2)
    save_ss(im, "sn_sheet_music.png")

    # N. Purdue Brightspace / Engineering Notes Laptop Screen UI (for 3F Study Room int_12 & suites!)
    im = Image.new("RGBA", (800, 500), (242, 245, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 800, 64], fill=(28, 36, 52, 255))
    dr.text((26, 32), "PURDUE BRIGHTSPACE  |  ME 270 & MA 265", fill=(224, 188, 86, 255), font=fnt(26, sans=True), anchor="lm")
    dr.rectangle([0, 64, 185, 500], fill=(226, 232, 242, 255))
    for i, lbl in enumerate(["Syllabus", "Lectures", "Problem Sets", "Exam Prep", "Grades"]):
        ry = 94 + i * 54
        dr.rectangle([16, ry, 168, ry + 38], fill=(42, 78, 142, 255) if i == 3 else (246, 248, 252, 255))
        dr.text((28, ry + 19), lbl, fill=(250, 250, 250, 255) if i == 3 else (40, 48, 62, 255), font=fnt(20, sans=True), anchor="lm")
    dr.rectangle([210, 88, 774, 474], fill=(255, 255, 255, 255), outline=(196, 204, 218, 255), width=3)
    dr.text((236, 122), "Statics Equilibrium & Eigenvalue Review", fill=(28, 56, 112, 255), font=fnt(26, sans=True), anchor="lm")
    for ly in (168, 206, 244, 282):
        dr.rectangle([236, ly, 690 if ly != 282 else 540, ly + 14], fill=(120, 134, 156, 255))
    dr.rectangle([236, 324, 744, 450], fill=(236, 242, 250, 255), outline=(88, 126, 186, 255), width=2)
    dr.line([(260, 428), (360, 360), (470, 396), (590, 344), (720, 376)], fill=(38, 102, 188, 255), width=6)
    save_ss(im, "sn_laptop_ui.png")

if __name__ == "__main__":
    make_brick()
    make_limestone()
    make_slate()
    make_plank("sn_lvt_plank.png", (184, 178, 168), 101)
    make_plank("sn_walnut_plank.png", (102, 74, 52), 202)
    make_bath_wall_tile()
    make_bath_floor_geo()
    make_kitchen_tiles()
    make_signage()
    files = sorted(os.listdir(TEX_DIR))
    print(f"Generated {len(files)} Sigma Nu RGBA textures in {TEX_DIR}: {files}")
