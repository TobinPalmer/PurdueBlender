"""2x-Supersampled TrueType RGBA PBR & Aviation Signage Texture Generator for
Rank 197: Niswonger Aviation Technology Building (`niswonger_aviation_tech`, NISW).
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(THIS_DIR, "textures")
os.makedirs(OUT_DIR, exist_ok=True)

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_CANDIDATES_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def get_font(size, bold=True):
    for p in (FONT_CANDIDATES_BOLD if bold else FONT_CANDIDATES_REG):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save_rgba(im, name):
    p = os.path.join(OUT_DIR, name)
    im.convert("RGBA").save(p, "PNG")
    return p


def draw_centered(d, w, y, text, font, fill):
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    d.text(((w - tw) * 0.5, y), text, font=font, fill=fill)


def make_brick_pair():
    """Variegated red-orange Purdue Aviation running-bond brick matching msktd_04 & msktd_06."""
    W, H = 512, 512
    rng = random.Random(1934)
    alb = Image.new("RGBA", (W, H), (178, 174, 166, 255))
    bmp = Image.new("RGBA", (W, H), (95, 95, 95, 255))
    da, db = ImageDraw.Draw(alb), ImageDraw.Draw(bmp)
    palette = [(152, 66, 44), (138, 56, 38), (166, 78, 52), (124, 50, 36), (144, 62, 42)]
    rows, cols = 16, 6
    rh, cw = H // rows, W // cols
    m = 3
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + m, r * rh + m
            x1, y1 = x0 + cw - 2 * m, y0 + rh - 2 * m
            br = palette[rng.randrange(len(palette))]
            dv = rng.randint(-12, 12)
            col = tuple(max(0, min(255, v + dv)) for v in br) + (255,)
            da.rectangle([x0, y0, x1, y1], fill=col)
            db.rectangle([x0, y0, x1, y1], fill=(224, 224, 224, 255))
            xa, xb = max(0, x0), min(W - 1, x1)
            ya, yb = max(0, y0), min(H - 1, y1)
            if xb > xa and yb > ya:
                for _ in range(18):
                    da.point((rng.randint(xa, xb), rng.randint(ya, yb)),
                             fill=(max(0, col[0] - 20), max(0, col[1] - 16), max(0, col[2] - 14), 255))
    save_rgba(alb, "nisw_brick_red_albedo.png")
    save_rgba(bmp, "nisw_brick_red_bump.png")


def make_architectural_surfaces():
    # 1. Indiana Limestone ashlar
    W, H = 512, 512
    rng = random.Random(2009)
    im = Image.new("RGBA", (W, H), (218, 212, 198, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 128):
        d.line([(0, y), (W, y)], fill=(182, 176, 162, 255), width=2)
    for _ in range(2600):
        c = rng.randint(196, 232)
        d.point((rng.randrange(W), rng.randrange(H)), fill=(c, c - 4, c - 12, 255))
    save_rgba(im, "nisw_limestone.png")

    # 2. Polished speckled Atrium Terrazzo (msktd_06)
    im = Image.new("RGBA", (W, H), (206, 202, 194, 255))
    d = ImageDraw.Draw(im)
    for g in range(0, W, 128):
        d.line([(g, 0), (g, H)], fill=(176, 172, 165, 255), width=2)
        d.line([(0, g), (W, g)], fill=(176, 172, 165, 255), width=2)
    chips = [(138, 134, 126), (176, 172, 166), (232, 228, 222), (108, 106, 104), (168, 150, 128)]
    for _ in range(4200):
        x, y = rng.randrange(W), rng.randrange(H)
        sz = rng.randint(1, 3)
        d.rectangle([x, y, x + sz, y + sz], fill=(*chips[rng.randrange(len(chips))], 255))
    save_rgba(im, "nisw_terrazzo.png")

    # 3. Atrium Cafe Checkerboard Charcoal/Slate Floor Tile (msktd_02)
    im = Image.new("RGBA", (W, H), (96, 100, 106, 255))
    d = ImageDraw.Draw(im)
    step = 64
    for r in range(H // step):
        for c in range(W // step):
            col = (118, 122, 128, 255) if (r + c) % 2 == 0 else (76, 80, 86, 255)
            d.rectangle([c * step + 1, r * step + 1, (c + 1) * step - 1, (r + 1) * step - 1], fill=col)
    save_rgba(im, "nisw_tile_cafe_check.png")

    # 4. Crisp 12" Restroom Ceramic Tile Grid
    im = Image.new("RGBA", (W, H), (234, 236, 238, 255))
    d = ImageDraw.Draw(im)
    for g in range(0, W, 64):
        d.line([(g, 0), (g, H)], fill=(182, 186, 192, 255), width=2)
        d.line([(0, g), (W, g)], fill=(182, 186, 192, 255), width=2)
    save_rgba(im, "nisw_tile_restroom.png")

    # 5. Crisp 2x4 Acoustic Ceiling Tile (ACT) Grid
    im = Image.new("RGBA", (W, H), (236, 236, 234, 255))
    d = ImageDraw.Draw(im)
    for gx in range(0, W, 128):
        d.line([(gx, 0), (gx, H)], fill=(190, 192, 196, 255), width=3)
    for gy in range(0, H, 64):
        d.line([(0, gy), (W, gy)], fill=(190, 192, 196, 255), width=3)
    save_rgba(im, "nisw_act_ceil.png")

    # 6. Charcoal Commercial Carpet
    im = Image.new("RGBA", (W, H), (62, 66, 72, 255))
    d = ImageDraw.Draw(im)
    for _ in range(7000):
        v = rng.randint(48, 82)
        d.point((rng.randrange(W), rng.randrange(H)), fill=(v, v + 2, v + 5, 255))
    save_rgba(im, "nisw_carpet_charcoal.png")

    # 7. Silver Standing-Seam Roof / White Corrugated Deck Texture (msktd_04 & msktd_06)
    im = Image.new("RGBA", (W, H), (214, 218, 222, 255))
    d = ImageDraw.Draw(im)
    for gx in range(0, W, 32):
        d.rectangle([gx, 0, gx + 4, H], fill=(166, 172, 178, 255))
        d.rectangle([gx + 4, 0, gx + 7, H], fill=(238, 240, 242, 255))
    save_rgba(im, "nisw_standing_seam.png")


def make_signage_and_displays():
    # 1. Exterior West Corner Charcoal Band Nameplate: "NISWONGER / AVIATION TECHNOLOGY" (msktd_04!)
    W, H = 1024, 256
    im = Image.new("RGBA", (W, H), (28, 30, 34, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=(140, 144, 148, 255))
    d.rectangle([0, H - 8, W, H], fill=(140, 144, 148, 255))
    d.text((540, 56), "NISWONGER", font=get_font(68, True), fill=(238, 240, 242, 255))
    d.text((544, 144), "AVIATION TECHNOLOGY", font=get_font(34, True), fill=(214, 218, 222, 255))
    save_rgba(im, "nisw_sign_west_nameplate.png")

    # 2. Historic 1934 Atrium Wall Lettering: "PURDUE UNIVERSITY AIRPORT" (TRANSPARENT ALPHA over brick, msktd_06!)
    W, H = 1536, 192
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_centered(d, W, 38, "PURDUE  UNIVERSITY  AIRPORT", get_font(84, True), (238, 234, 224, 255))
    save_rgba(im, "nisw_sign_historic_airport.png")

    # 3. School of Aviation & Transportation Technology Suite Branding
    W, H = 1024, 384
    im = Image.new("RGBA", (W, H), (24, 26, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(206, 184, 136, 255), width=8)
    draw_centered(d, W, 56, "PURDUE POLYTECHNIC INSTITUTE", get_font(42, True), (206, 184, 136, 255))
    draw_centered(d, W, 132, "SCHOOL OF AVIATION &", get_font(56, True), (250, 250, 250, 255))
    draw_centered(d, W, 208, "TRANSPORTATION TECHNOLOGY", get_font(54, True), (250, 250, 250, 255))
    draw_centered(d, W, 294, "NISWONGER AVIATION TECHNOLOGY BUILDING  •  KLAF", get_font(28, True), (195, 202, 212, 255))
    save_rgba(im, "nisw_sign_satt_lobby.png")

    # 4. Flight Operations Departure & Weather Status Display Board
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (14, 20, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 74], fill=(206, 184, 136, 255))
    d.text((28, 18), "KLAF FLIGHT OPERATIONS  •  PURDUE UNIVERSITY AIRPORT", font=get_font(30, True), fill=(18, 20, 24, 255))
    rows = [
        ("N412PU  PA-28 ARCHER", "RWY 28", "TRAINING", "DEPARTED", (90, 235, 130)),
        ("N518PU  PA-44 SEMINOLE", "RWY 28", "IFR X-CTY", "BOARDING", (255, 210, 75)),
        ("N704PU  CIRRUS SR20",   "RWY 23", "SOLO FLT", "ON TIME",  (90, 235, 130)),
        ("N920PU  PHENOM 100",    "RWY 10", "JET SIM",  "PREFLIGHT",(115, 205, 255)),
        ("METAR KLAF 1554Z  27009KT 10SM FEW045 21/11 A3004", "", "", "", (220, 228, 240)),
    ]
    for i, (ac, rwy, msn, st, col) in enumerate(rows):
        yy = 104 + i * 86
        d.rectangle([20, yy - 8, W - 20, yy + 64], fill=(22, 30, 46, 255))
        d.text((34, yy + 8), ac, font=get_font(28 if i < 4 else 24, True), fill=(242, 245, 250, 255))
        if rwy:
            d.text((430, yy + 8), rwy, font=get_font(28, True), fill=(206, 184, 136, 255))
            d.text((590, yy + 8), msn, font=get_font(28, True), fill=(185, 198, 218, 255))
            d.text((800, yy + 8), st, font=get_font(28, True), fill=(*col, 255))
    save_rgba(im, "nisw_sign_flight_board.png")

    # 5. ATC TRACON Radar Vector Display Scope (int_06)
    W, H = 640, 640
    im = Image.new("RGBA", (W, H), (8, 16, 14, 255))
    d = ImageDraw.Draw(im)
    cx, cy = W // 2, H // 2
    for r in (70, 140, 210, 280):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(24, 96, 56, 255), width=2)
    d.line([(cx - 290, cy), (cx + 290, cy)], fill=(20, 74, 44, 255), width=1)
    d.line([(cx, cy - 290), (cx, cy + 290)], fill=(20, 74, 44, 255), width=1)
    # Runway 10/28 & 5/23 centerlines
    d.line([(cx - 110, cy - 18), (cx + 110, cy + 18)], fill=(80, 235, 140, 255), width=4)
    d.line([(cx - 70, cy + 55), (cx + 70, cy - 55)], fill=(80, 235, 140, 255), width=3)
    targets = [(195, 215, "PUR412 035"), (435, 190, "FDX727 050"), (240, 445, "N518PU 028"), (460, 410, "UAL204 070")]
    for tx, ty, lbl in targets:
        d.rectangle([tx - 5, ty - 5, tx + 5, ty + 5], fill=(110, 255, 150, 255))
        d.line([(tx + 6, ty - 6), (tx + 28, ty - 24)], fill=(90, 240, 140, 255), width=2)
        d.text((tx + 30, ty - 34), lbl, font=get_font(18, True), fill=(130, 255, 170, 255))
    d.text((20, 18), "KLAF TRACON  •  APP/DEP 123.85", font=get_font(22, True), fill=(110, 245, 160, 255))
    save_rgba(im, "nisw_sign_atc_radar.png")

    # 6. Glass-Cockpit PFD / MFD Avionics Display (int_05, int_07)
    W, H = 640, 400
    im = Image.new("RGBA", (W, H), (14, 18, 24, 255))
    d = ImageDraw.Draw(im)
    # Left PFD artificial horizon
    d.rectangle([28, 36, 304, 198], fill=(38, 122, 206, 255))
    d.rectangle([28, 198, 304, 360], fill=(128, 76, 34, 255))
    d.line([(28, 198), (304, 198)], fill=(255, 255, 255, 255), width=3)
    d.polygon([(140, 198), (166, 184), (192, 198)], outline=(255, 220, 40, 255), width=3)
    d.rectangle([28, 36, 82, 360], fill=(18, 24, 32, 255))
    d.rectangle([250, 36, 304, 360], fill=(18, 24, 32, 255))
    d.text((34, 182), "124", font=get_font(24, True), fill=(90, 250, 130, 255))
    d.text((254, 182), "2800", font=get_font(22, True), fill=(90, 250, 130, 255))
    # Right MFD navigation & engine gauges
    d.rectangle([332, 36, 612, 360], fill=(16, 24, 34, 255), outline=(72, 112, 152, 255), width=2)
    d.ellipse([392, 92, 552, 252], outline=(220, 230, 240, 255), width=2)
    d.line([(472, 92), (472, 252)], fill=(255, 65, 220, 255), width=3)
    d.text((352, 290), "HDG 280   KLAF ILS 28", font=get_font(22, True), fill=(110, 240, 165, 255))
    save_rgba(im, "nisw_sign_pfd_cockpit.png")

    # 7. Flight Simulator Wrap-Around Runway 28 Approach Visual (int_05, int_06)
    W, H = 1280, 512
    im = Image.new("RGBA", (W, H), (112, 168, 224, 255))
    d = ImageDraw.Draw(im)
    for y in range(256):
        t = y / 256.0
        d.line([(0, y), (W, y)], fill=(int(72 + 115 * t), int(134 + 86 * t), int(214 + 34 * t), 255))
    d.rectangle([0, 256, W, H], fill=(64, 96, 52, 255))
    # Perspective runway approaching KLAF Runway 28
    d.polygon([(604, 256), (676, 256), (880, 512), (400, 512)], fill=(48, 52, 56, 255))
    for k in range(7):
        y0 = 266 + k * 34
        d.rectangle([636, y0, 644, y0 + 18], fill=(244, 244, 244, 255))
    # PAPI approach lights (2 white, 2 red = on glidepath!)
    for ix, col in enumerate([(255, 255, 240), (255, 255, 240), (255, 50, 40), (255, 50, 40)]):
        d.ellipse([470 + ix * 24, 340, 484 + ix * 24, 354], fill=(*col, 255))
    save_rgba(im, "nisw_sign_runway_sim.png")

    # 8. Lecture Hall Aviation Aerodynamics Projection Slide (int_04, msktd_03!)
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (244, 246, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 74], fill=(24, 28, 34, 255))
    d.rectangle([0, 74, W, 84], fill=(206, 184, 136, 255))
    d.text((34, 18), "AT 308  •  AERODYNAMICS & FLIGHT PERFORMANCE", font=get_font(32, True), fill=(252, 252, 252, 255))
    # Clean airfoil cross-section diagram + lift equation
    pts = [(120, 310), (200, 240), (360, 232), (560, 275), (690, 312), (520, 336), (260, 344), (120, 310)]
    d.polygon(pts, fill=(206, 184, 136, 255), outline=(28, 34, 44, 255))
    d.line([(60, 310), (740, 310)], fill=(42, 118, 210, 255), width=3)
    d.text((120, 420), "L = 1/2 * rho * V^2 * S * C_L      |      D = 1/2 * rho * V^2 * S * C_D", font=get_font(30, True), fill=(28, 36, 52, 255))
    d.text((740, 160), "CL max = 1.62", font=get_font(28, True), fill=(176, 48, 32, 255))
    d.text((740, 220), "Alpha = 6.5 deg", font=get_font(28, True), fill=(36, 72, 136, 255))
    d.text((740, 280), "Mach = 0.74", font=get_font(28, True), fill=(36, 72, 136, 255))
    save_rgba(im, "nisw_sign_lecture_slide.png")

    # 9. Framed Aviation Heritage Jet Photo (Atrium champagne ACM column, msktd_06!)
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (54, 88, 136, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 320, W, H], fill=(168, 174, 180, 255))
    # Stylized front-on Purdue Embraer Phenom jet silhouette
    d.ellipse([206, 190, 306, 300], fill=(242, 244, 248, 255), outline=(42, 46, 54, 255), width=3)
    d.polygon([(208, 248), (44, 276), (44, 290), (212, 274)], fill=(228, 232, 238, 255), outline=(42, 46, 54, 255))
    d.polygon([(304, 248), (468, 276), (468, 290), (300, 274)], fill=(228, 232, 238, 255), outline=(42, 46, 54, 255))
    d.polygon([(246, 192), (256, 98), (266, 192)], fill=(206, 184, 136, 255), outline=(42, 46, 54, 255))
    d.polygon([(222, 220), (290, 220), (282, 244), (230, 244)], fill=(28, 42, 62, 255))
    draw_centered(d, W, 440, "PURDUE AVIATION FLEET", get_font(28, True), (28, 32, 38, 255))
    save_rgba(im, "nisw_sign_heritage_photo.png")

    # 10. Illuminated EXIT sign
    W, H = 384, 160
    im = Image.new("RGBA", (W, H), (24, 28, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], fill=(185, 24, 28, 255), outline=(240, 240, 240, 255), width=4)
    draw_centered(d, W, 32, "EXIT", get_font(86, True), (255, 255, 255, 255))
    save_rgba(im, "nisw_sign_exit.png")

    # 11. 4 Crisp International Flags hanging in the Atrium (representing Purdue's global aviation student body!)
    # USA
    W, H = 384, 256
    im = Image.new("RGBA", (W, H), (246, 246, 246, 255))
    d = ImageDraw.Draw(im)
    for k in range(0, 13, 2):
        d.rectangle([0, int(k * H / 13), W, int((k + 1) * H / 13)], fill=(176, 28, 38, 255))
    d.rectangle([0, 0, int(W * 0.42), int(H * 7 / 13)], fill=(26, 46, 102, 255))
    save_rgba(im, "nisw_flag_usa.png")
    # Purdue Boiler Gold & Black Aviation Flag
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(206, 184, 136, 255), width=8)
    draw_centered(d, W, 54, "PURDUE", get_font(68, True), (206, 184, 136, 255))
    draw_centered(d, W, 142, "AVIATION", get_font(54, True), (244, 244, 244, 255))
    save_rgba(im, "nisw_flag_purdue.png")
    # India tricolor
    im = Image.new("RGBA", (W, H), (250, 250, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H // 3], fill=(238, 128, 36, 255))
    d.rectangle([0, 2 * H // 3, W, H], fill=(28, 132, 62, 255))
    d.ellipse([W // 2 - 28, H // 2 - 28, W // 2 + 28, H // 2 + 28], outline=(28, 42, 124, 255), width=5)
    save_rgba(im, "nisw_flag_india.png")
    # Japan
    im = Image.new("RGBA", (W, H), (250, 250, 250, 255))
    d = ImageDraw.Draw(im)
    d.ellipse([W // 2 - 64, H // 2 - 64, W // 2 + 64, H // 2 + 64], fill=(188, 22, 38, 255))
    save_rgba(im, "nisw_flag_japan.png")


if __name__ == "__main__":
    make_brick_pair()
    make_architectural_surfaces()
    make_signage_and_displays()
    print(f"[NISW TEX] Generated {len(os.listdir(OUT_DIR))} RGBA textures in {OUT_DIR}")
