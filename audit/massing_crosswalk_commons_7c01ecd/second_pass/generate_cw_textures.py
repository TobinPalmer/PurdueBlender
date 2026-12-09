"""2x-Supersampled TrueType RGBA PBR & Signage Texture Generator for
Rank 205: Crosswalk Commons (`massing_crosswalk_commons_7c01ecd`, 925 Hilltop Drive).
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(THIS_DIR, "textures")
os.makedirs(OUT_DIR, exist_ok=True)

FONT_B = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
FONT_R = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]


def get_font(size, bold=True):
    for p in (FONT_B if bold else FONT_R):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save_rgba(im, name):
    p = os.path.join(OUT_DIR, name)
    im.convert("RGBA").save(p, "PNG")
    return p


def draw_centered(d, w, y, text, font, fill):
    bb = d.textbbox((0, 0), text, font=font)
    d.text(((w - (bb[2] - bb[0])) * 0.5, y), text, font=font, fill=fill)


def draw_compass_star(d, cx, cy, r_out, r_in, col_a=(186, 36, 42, 255), col_b=(92, 108, 124, 255)):
    """Authentic Crosswalk Commons 4-point compass-star mark (cw_web_06, cw_web_09, cw_web_14!)."""
    pts_a = []
    for k in range(8):
        ang = k * math.pi / 4.0 - math.pi / 2.0
        r = r_out if k % 2 == 0 else r_in
        pts_a.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts_a, fill=col_a)
    # Diagonal secondary compass rays
    for k in range(4):
        ang = k * math.pi / 2.0 + math.pi / 4.0
        p0 = (cx + r_in * 0.6 * math.cos(ang - 0.35), cy + r_in * 0.6 * math.sin(ang - 0.35))
        p1 = (cx + r_out * 0.65 * math.cos(ang), cy + r_out * 0.65 * math.sin(ang))
        p2 = (cx + r_in * 0.6 * math.cos(ang + 0.35), cy + r_in * 0.6 * math.sin(ang + 0.35))
        d.polygon([p0, p1, p2], fill=col_b)
    d.ellipse([cx - r_in * 0.38, cy - r_in * 0.38, cx + r_in * 0.38, cy + r_in * 0.38], fill=(246, 244, 240, 255))


def make_exterior_materials():
    W, H = 512, 512
    rng = random.Random(2013)

    # 1. Warm Stacked Indiana Ledgestone / Fieldstone (East Tower, Central Pier, Great Room Fireplace Wall!)
    alb = Image.new("RGBA", (W, H), (142, 132, 114, 255))
    bmp = Image.new("RGBA", (W, H), (75, 75, 75, 255))
    da, db = ImageDraw.Draw(alb), ImageDraw.Draw(bmp)
    palette = [(184, 166, 134), (168, 148, 116), (196, 178, 146), (154, 136, 108), (176, 154, 118), (144, 128, 104)]
    y = 0
    while y < H:
        rh = rng.choice([24, 32, 36, 42])
        x = -rng.randint(0, 48)
        while x < W:
            cw = rng.choice([68, 86, 104, 128])
            c = palette[rng.randrange(len(palette))]
            dv = rng.randint(-12, 12)
            col = tuple(max(0, min(255, v + dv)) for v in c) + (255,)
            da.rectangle([x + 2, y + 2, x + cw - 2, min(H - 1, y + rh - 2)], fill=col)
            db.rectangle([x + 2, y + 2, x + cw - 2, min(H - 1, y + rh - 2)], fill=(rng.randint(185, 238),) * 3 + (255,))
            x += cw
        y += rh
    save_rgba(alb, "cw_ledgestone_albedo.png")
    save_rgba(bmp, "cw_ledgestone_bump.png")

    # 2. Warm Tan / Sand-Beige Horizontal Lap Siding (Upper L3-L4 & East Tower Crown, cw_web_09/10!)
    alb = Image.new("RGBA", (W, H), (196, 182, 148, 255))
    bmp = Image.new("RGBA", (W, H), (210, 210, 210, 255))
    da, db = ImageDraw.Draw(alb), ImageDraw.Draw(bmp)
    step = 24
    for r in range(H // step + 1):
        y0 = r * step
        v = rng.randint(-4, 4)
        da.rectangle([0, y0, W, y0 + step - 4], fill=(198 + v, 184 + v, 150 + v, 255))
        da.rectangle([0, y0 + step - 4, W, y0 + step], fill=(148, 136, 108, 255))
        db.rectangle([0, y0, W, y0 + step - 4], fill=(224, 224, 224, 255))
        db.rectangle([0, y0 + step - 4, W, y0 + step], fill=(70, 70, 70, 255))
    save_rgba(alb, "cw_siding_tan_albedo.png")
    save_rgba(bmp, "cw_siding_bump.png")

    # 3. Deep Espresso-Brown Horizontal Clapboard Siding (West Wing L1-L2, cw_web_10 & gsv_03!)
    alb = Image.new("RGBA", (W, H), (76, 58, 46, 255))
    da = ImageDraw.Draw(alb)
    for r in range(H // step + 1):
        y0 = r * step
        v = rng.randint(-4, 4)
        da.rectangle([0, y0, W, y0 + step - 4], fill=(80 + v, 62 + v, 50 + v, 255))
        da.rectangle([0, y0 + step - 4, W, y0 + step], fill=(48, 36, 28, 255))
    save_rgba(alb, "cw_siding_brown_albedo.png")

    # 4. Warm Russet-Red Brick (South Pavilion Piers & North Lower Base, gsv_04 & cw_web_10!)
    alb = Image.new("RGBA", (W, H), (178, 172, 162, 255))
    bmp = Image.new("RGBA", (W, H), (92, 92, 92, 255))
    da, db = ImageDraw.Draw(alb), ImageDraw.Draw(bmp)
    bpal = [(146, 68, 48), (132, 58, 40), (158, 78, 54), (122, 52, 36)]
    rows, cols = 16, 6
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 3, r * rh + 3
            x1, y1 = x0 + cw - 6, y0 + rh - 6
            br = bpal[rng.randrange(len(bpal))]
            dv = rng.randint(-10, 10)
            da.rectangle([x0, y0, x1, y1], fill=tuple(max(0, min(255, v + dv)) for v in br) + (255,))
            db.rectangle([x0, y0, x1, y1], fill=(224, 224, 224, 255))
    save_rgba(alb, "cw_brick_russet_albedo.png")
    save_rgba(bmp, "cw_brick_russet_bump.png")


def make_interior_surfaces():
    W, H = 512, 512
    rng = random.Random(925)

    # 1. Modern Linear Charcoal/Rust Commercial Carpet Tiles (cw_web_08, 13, 15, 17!)
    im = Image.new("RGBA", (W, H), (78, 76, 80, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 16):
        c_row = rng.choice([(68, 66, 72), (88, 84, 86), (112, 86, 76), (76, 78, 84), (98, 94, 92)])
        d.rectangle([0, y, W, y + 14], fill=(*c_row, 255))
    for _ in range(5000):
        x, y = rng.randrange(W), rng.randrange(H)
        v = rng.randint(56, 118)
        d.point((x, y), fill=(v, v - 2, v, 255))
    save_rgba(im, "cw_carpet_pattern.png")

    # 2. Warm Honey-Oak Plank Flooring (Apartment Living/Kitchen & Study)
    im = Image.new("RGBA", (W, H), (176, 132, 84, 255))
    d = ImageDraw.Draw(im)
    for r in range(8):
        y0 = r * 64
        v = rng.randint(-12, 12)
        d.rectangle([0, y0 + 2, W, y0 + 62], fill=(178 + v, 134 + v, 86 + v, 255))
        d.line([(0, y0), (W, y0)], fill=(120, 86, 52, 255), width=2)
    save_rgba(im, "cw_wood_plank.png")

    # 3. Crisp Glossy White Subway Ceramic Tile (ADA Restroom & Suite Bath!)
    im = Image.new("RGBA", (W, H), (186, 190, 194, 255))
    d = ImageDraw.Draw(im)
    rh, cw = 32, 96
    for r in range(H // rh + 1):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, W // cw + 2):
            d.rectangle([c * cw + off + 2, r * rh + 2, (c + 1) * cw + off - 2, (r + 1) * rh - 2], fill=(242, 244, 246, 255))
    save_rgba(im, "cw_subway_tile.png")

    # 4. Crisp 12" Bathroom Ceramic Floor Tile
    im = Image.new("RGBA", (W, H), (228, 226, 222, 255))
    d = ImageDraw.Draw(im)
    for g in range(0, W, 64):
        d.line([(g, 0), (g, H)], fill=(178, 176, 172, 255), width=2)
        d.line([(0, g), (W, g)], fill=(178, 176, 172, 255), width=2)
    save_rgba(im, "cw_tile_floor.png")

    # 5. Crisp 2x4 Acoustic Ceiling Tile (ACT) Grid
    im = Image.new("RGBA", (W, H), (238, 238, 236, 255))
    d = ImageDraw.Draw(im)
    for gx in range(0, W, 128):
        d.line([(gx, 0), (gx, H)], fill=(188, 190, 194, 255), width=3)
    for gy in range(0, H, 64):
        d.line([(0, gy), (W, gy)], fill=(188, 190, 194, 255), width=3)
    save_rgba(im, "cw_act_ceil.png")


def make_signage():
    # 1. Exterior South Tan-Stone Monument Sign (cw_web_06 & cw_web_10 exact match — high midday contrast!)
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (176, 162, 138, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(94, 84, 70, 255), width=8)
    draw_compass_star(d, 155, 225, 88, 30)
    d.text((262, 156), "Crosswalk", font=get_font(108, True), fill=(142, 22, 28, 255))
    d.text((590, 276), "commons", font=get_font(50, True), fill=(48, 54, 62, 255))
    d.line([(64, 382), (W - 64, 382)], fill=(78, 72, 64, 255), width=5)
    draw_centered(d, W, 420, "925 Hilltop Drive", get_font(60, True), (32, 30, 28, 255))
    save_rgba(im, "cw_sign_monument.png")

    # 2. Transparent-Alpha Exterior East Tower & Lobby Wall Logo (cw_web_09 & cw_web_14!)
    W, H = 1024, 320
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_compass_star(d, 135, 160, 82, 26)
    d.text((242, 86), "Crosswalk", font=get_font(108, True), fill=(184, 36, 42, 255))
    d.text((585, 206), "commons", font=get_font(50, False), fill=(72, 80, 88, 255))
    save_rgba(im, "cw_sign_logo_alpha.png")

    # 3. International Community Events & Seminar Board (Lobby / Seminar Room)
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 82], fill=(40, 102, 114, 255))
    d.rectangle([0, 82, W, 92], fill=(184, 54, 44, 255))
    draw_centered(d, W, 20, "CROSSWALK COMMONS  •  COMMUNITY EVENTS", get_font(34, True), (252, 252, 252, 255))
    evts = [
        ("TUE 6:30 PM  —  International Coffee & Conversation (Great Room)", (34, 44, 54)),
        ("THU 7:00 PM  —  Global Cuisine Night (Bistro Lounge & Kitchen)", (148, 52, 38)),
        ("FRI 8:00 PM  —  Ping-Pong & Billiards Tournament (Commons)", (34, 44, 54)),
        ("SUN 5:30 PM  —  Welcome Dinner & Study Group (Seminar Room)", (40, 102, 114)),
    ]
    for i, (txt, col) in enumerate(evts):
        yy = 136 + i * 82
        d.rectangle([42, yy - 8, W - 42, yy + 54], fill=(232, 236, 240, 255), outline=(196, 204, 212, 255), width=2)
        d.text((66, yy + 8), txt, font=get_font(24, True), fill=(*col, 255))
    save_rgba(im, "cw_sign_events.png")

    # 4. Community Laundry Signage (Floor Laundry Room)
    W, H = 1024, 256
    im = Image.new("RGBA", (W, H), (36, 94, 106, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(232, 224, 204, 255), width=6)
    draw_centered(d, W, 56, "CROSSWALK COMMONS", get_font(44, True), (232, 224, 204, 255))
    draw_centered(d, W, 128, "RESIDENT LAUNDRY CENTER", get_font(52, True), (255, 255, 255, 255))
    save_rgba(im, "cw_sign_laundry.png")

    # 5. Apartment / Corridor Framed Purdue International Wall Art
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (34, 54, 72, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(214, 192, 148, 255), width=6)
    draw_compass_star(d, W // 2, 195, 110, 36, (214, 192, 148, 255), (184, 56, 46, 255))
    draw_centered(d, W, 336, "WELCOME HOME TO PURDUE", get_font(38, True), (248, 246, 240, 255))
    draw_centered(d, W, 396, "GLOBAL COMMUNITY  •  WEST LAFAYETTE", get_font(26, True), (214, 192, 148, 255))
    save_rgba(im, "cw_sign_art.png")

    # 5b. Unique Showcase Bedroom Campus Art: Purdue Bell Tower at Golden Hour (distinct from cw_sign_art!)
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (234, 198, 146, 255))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / float(H)
        r = int(42 * (1 - t) + 216 * t) if t < 0.68 else int(58 + 20 * (t - 0.68))
        g = int(68 * (1 - t) + 148 * t) if t < 0.68 else int(76 + 15 * (t - 0.68))
        b = int(108 * (1 - t) + 102 * t) if t < 0.68 else int(56 + 10 * (t - 0.68))
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))
    # Warm golden sun + Purdue Bell Tower silhouette + brick piers + campus trees
    d.ellipse([510, 128, 616, 234], fill=(252, 224, 146, 255))
    d.rectangle([336, 98, 432, 376], fill=(138, 62, 46, 255))
    d.rectangle([348, 80, 420, 104], fill=(178, 166, 142, 255))
    d.polygon([(384, 42), (350, 82), (418, 82)], fill=(96, 110, 104, 255))
    d.ellipse([362, 126, 406, 170], fill=(242, 234, 210, 255), outline=(62, 54, 46, 255), width=3)
    for px in (354, 376, 398):
        d.rectangle([px, 192, px + 14, 342], fill=(82, 40, 32, 255))
    for tx, tr in [(120, 62), (210, 52), (565, 58), (660, 68)]:
        d.ellipse([tx - tr, 300 - tr // 2, tx + tr, 368], fill=(44, 72, 46, 255))
    d.rectangle([0, 392, W, H], fill=(28, 38, 50, 255))
    d.rectangle([18, 18, W - 18, H - 18], outline=(232, 214, 172, 255), width=6)
    draw_centered(d, W, 412, "PURDUE BELL TOWER  •  WEST LAFAYETTE", get_font(30, True), (248, 242, 226, 255))
    draw_centered(d, W, 456, "BOILER UP  •  EST. 1869", get_font(22, True), (214, 192, 148, 255))
    save_rgba(im, "cw_sign_art_campus.png")

    # 6. Smart TV / Reception Monitor UI (generous horizontal margins -> zero edge clipping!)
    W, H = 640, 384
    im = Image.new("RGBA", (W, H), (22, 30, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 62], fill=(40, 102, 114, 255))
    draw_centered(d, W, 19, "CROSSWALK COMMONS  •  925 HILLTOP DR", get_font(20, True), (252, 252, 252, 255))
    draw_compass_star(d, 118, 205, 58, 18)
    d.text((202, 130), "RESIDENT PORTAL", font=get_font(30, True), fill=(242, 246, 250, 255))
    d.text((202, 182), "Suites 101 - 408  •  Wi-Fi Active", font=get_font(21, False), fill=(196, 214, 224, 255))
    d.text((202, 224), "Next Bus Loop 15:  4 min", font=get_font(23, True), fill=(112, 236, 152, 255))
    d.text((202, 268), "Office Hours:  9 AM - 5 PM", font=get_font(21, False), fill=(214, 192, 148, 255))
    save_rgba(im, "cw_sign_monitor.png")

    # 7. Illuminated EXIT Sign
    W, H = 384, 160
    im = Image.new("RGBA", (W, H), (24, 28, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], fill=(185, 24, 28, 255), outline=(240, 240, 240, 255), width=4)
    draw_centered(d, W, 32, "EXIT", get_font(86, True), (255, 255, 255, 255))
    save_rgba(im, "cw_sign_exit.png")


if __name__ == "__main__":
    make_exterior_materials()
    make_interior_surfaces()
    make_signage()
    print(f"[CW TEX] Generated {len(os.listdir(OUT_DIR))} RGBA textures in {OUT_DIR}")
