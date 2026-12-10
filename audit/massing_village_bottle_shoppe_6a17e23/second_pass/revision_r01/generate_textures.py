"""Generate 8 crisp 2x-supersampled RGBA textures for R230 Village Bottle Shoppe (revision_r01)."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

OUT = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_village_bottle_shoppe_6a17e23/second_pass/revision_r01/textures"
os.makedirs(OUT, exist_ok=True)


def get_font(size, bold=True, serif=False):
    cands = []
    if serif:
        cands += [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        ]
    else:
        cands += [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_centered(draw, box, text, font, fill, pad_x=24):
    x0, y0, x1, y1 = box
    max_w = max(40, (x1 - x0) - 2 * pad_x)
    # Auto-fit font size if text exceeds box width
    f = font
    bb = draw.textbbox((0, 0), text, font=f)
    tw = bb[2] - bb[0]
    if tw > max_w and hasattr(f, "path") and hasattr(f, "size"):
        new_sz = max(16, int(f.size * (max_w / float(tw)) * 0.96))
        try:
            f = ImageFont.truetype(f.path, new_sz)
            bb = draw.textbbox((0, 0), text, font=f)
            tw = bb[2] - bb[0]
        except Exception:
            pass
    th = bb[3] - bb[1]
    tx = x0 + (x1 - x0 - tw) / 2 - bb[0]
    ty = y0 + (y1 - y0 - th) / 2 - bb[1]
    draw.text((tx, ty), text, font=f, fill=fill)


def save_2x(img_2x, fname):
    w, h = img_2x.size
    out = img_2x.resize((w // 2, h // 2), Image.LANCZOS)
    path = os.path.join(OUT, fname)
    out.save(path, "PNG")
    print("SAVED", fname, out.size)


# 1. ADA Parking Wall Sign (512x768) matching P01
def make_ada_parking():
    W, H = 1024, 1536
    im = Image.new("RGBA", (W, H), (242, 245, 248, 255))
    d = ImageDraw.Draw(im)
    # Blue rounded inner field
    d.rounded_rectangle([36, 36, W - 36, H - 36], radius=54, fill=(14, 78, 166, 255), outline=(14, 78, 166, 255), width=8)
    d.rounded_rectangle([62, 62, W - 62, H - 62], radius=38, outline=(244, 246, 250, 255), width=18)
    # Classic ISA Wheelchair icon centered in upper 66%
    cx, cy = W // 2, 530
    d.ellipse([cx - 56, cy - 275, cx + 56, cy - 163], fill=(246, 248, 252, 255))
    # Spine + thigh + shin
    d.line([(cx - 10, cy - 150), (cx + 12, cy + 55)], fill=(246, 248, 252, 255), width=52)
    d.line([(cx + 4, cy + 45), (cx + 185, cy + 45)], fill=(246, 248, 252, 255), width=48)
    d.line([(cx + 178, cy + 32), (cx + 228, cy + 225)], fill=(246, 248, 252, 255), width=48)
    d.line([(cx + 218, cy + 215), (cx + 282, cy + 200)], fill=(246, 248, 252, 255), width=40)
    # Arm
    d.line([(cx + 4, cy - 60), (cx + 148, cy - 60)], fill=(246, 248, 252, 255), width=42)
    # Wheel arc
    d.arc([cx - 215, cy - 20, cx + 145, cy + 340], start=25, end=255, fill=(246, 248, 252, 255), width=46)
    # Bottom white bar + PARKING text
    d.rectangle([90, 1080, W - 90, 1380], fill=(14, 78, 166, 255))
    draw_centered(d, (90, 1060, W - 90, 1390), "PARKING", get_font(168, True), (246, 248, 252, 255))
    save_2x(im, "vbs_ada_parking_sign.png")


# 2. Door Decals & Restroom Sign Atlas (1024x512 -> 2x2 grid)
def make_door_decals():
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (245, 245, 242, 255))
    d = ImageDraw.Draw(im)
    # TL (0..1024, 0..512): Red OPEN sign
    d.rectangle([0, 0, 1024, 512], fill=(22, 24, 28, 255))
    d.rounded_rectangle([38, 38, 986, 474], radius=36, fill=(188, 22, 26, 255), outline=(248, 248, 248, 255), width=18)
    draw_centered(d, (40, 40, 984, 340), "OPEN", get_font(230, True), (255, 252, 248, 255))
    draw_centered(d, (40, 330, 984, 460), "VILLAGE BOTTLE SHOPPE", get_font(56, True), (255, 232, 180, 255))

    # TR (1024..2048, 0..512): WE CARD / 21+ sign
    d.rectangle([1024, 0, 2048, 512], fill=(246, 246, 244, 255))
    d.rounded_rectangle([1060, 36, 2012, 476], radius=28, fill=(246, 246, 244, 255), outline=(180, 24, 28, 255), width=22)
    d.rectangle([1084, 58, 1988, 210], fill=(180, 24, 28, 255))
    draw_centered(d, (1084, 62, 1988, 208), "WE CARD", get_font(120, True), (255, 255, 255, 255))
    draw_centered(d, (1084, 225, 1988, 355), "MUST BE 21 TO ENTER", get_font(76, True), (28, 30, 34, 255))
    draw_centered(d, (1084, 355, 1988, 455), "VALID PHOTO ID REQUIRED", get_font(54, True), (150, 24, 28, 255))

    # BL (0..1024, 512..1024): Store Hours Transom Decal
    d.rectangle([0, 512, 1024, 1024], fill=(248, 248, 245, 255))
    d.rectangle([30, 542, 994, 994], outline=(35, 42, 52, 255), width=14)
    draw_centered(d, (40, 558, 984, 648), "1832 NORTHWESTERN AVE", get_font(62, True), (168, 24, 28, 255))
    d.line([(90, 658), (934, 658)], fill=(40, 44, 52, 255), width=6)
    draw_centered(d, (40, 678, 984, 765), "MON - SAT:  9:00 AM - 11:00 PM", get_font(54, True), (25, 28, 34, 255))
    draw_centered(d, (40, 770, 984, 855), "SUNDAY:  12:00 PM - 8:00 PM", get_font(54, True), (25, 28, 34, 255))
    draw_centered(d, (40, 875, 984, 965), "BEER  •  WINE  •  SPIRITS  •  KEGS", get_font(48, True), (50, 62, 78, 255))

    # BR (1024..2048, 512..1024): ADA RESTROOM Plaque
    d.rectangle([1024, 512, 2048, 1024], fill=(26, 36, 52, 255))
    d.rounded_rectangle([1066, 554, 2006, 982], radius=30, fill=(22, 56, 112, 255), outline=(235, 238, 242, 255), width=14)
    draw_centered(d, (1080, 610, 1992, 810), "RESTROOM", get_font(128, True), (248, 250, 252, 255))
    draw_centered(d, (1080, 815, 1992, 935), "ALL GENDER  •  ADA ACCESSIBLE", get_font(48, True), (210, 224, 242, 255))
    save_2x(im, "vbs_door_decals.png")


# 3. Glowing Neon Beer Signs Atlas (1024x512 -> 3 horizontal panels: Shiner, BUD LIGHT, Yuengling)
def make_neon_signs():
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (14, 16, 22, 255))
    d = ImageDraw.Draw(im)
    # Top-left: Shiner BOCK (warm gold/amber neon)
    d.rounded_rectangle([36, 48, 990, 480], radius=36, fill=(18, 16, 18, 255), outline=(255, 196, 62, 255), width=14)
    draw_centered(d, (60, 70, 966, 310), "Shiner", get_font(185, True, serif=True), (255, 208, 78, 255))
    draw_centered(d, (60, 310, 966, 450), "BOCK BEER", get_font(94, True), (255, 128, 48, 255))
    # Top-right: BUD LIGHT (crisp electric blue/white neon)
    d.rounded_rectangle([1058, 48, 2012, 480], radius=36, fill=(12, 18, 34, 255), outline=(72, 172, 255, 255), width=16)
    draw_centered(d, (1080, 95, 1990, 435), "BUD LIGHT", get_font(162, True), (195, 232, 255, 255))
    # Bottom full-width: Yuengling Traditional Lager (emerald green & crimson neon)
    d.rounded_rectangle([120, 540, 1928, 976], radius=40, fill=(14, 22, 18, 255), outline=(64, 230, 128, 255), width=16)
    draw_centered(d, (150, 565, 1898, 795), "Yuengling", get_font(192, True, serif=True), (112, 250, 162, 255))
    draw_centered(d, (150, 800, 1898, 945), "AMERICA'S OLDEST BREWERY", get_font(78, True), (255, 86, 86, 255))
    save_2x(im, "vbs_neon_signs.png")


# 4. Cooler Bank 3-Panel Illuminated Header Atlas (1536x768 -> 3 stacked 6:1 panels -> ZERO text stretching!)
def make_cooler_header():
    W, H = 3072, 1536
    im = Image.new("RGBA", (W, H), (96, 20, 26, 255))
    d = ImageDraw.Draw(im)
    titles = [
        "ICE COLD DOMESTIC & IMPORT BEER",
        "CRAFT BREWS  •  HARD SELTZERS  •  CIDERS",
        "CHILLED FINE WINES  •  CHAMPAGNE",
    ]
    ph = H // 3
    for i, txt in enumerate(titles):
        y0, y1 = i * ph, (i + 1) * ph
        d.rectangle([28, y0 + 24, W - 28, y1 - 24], fill=(96, 20, 26, 255), outline=(228, 192, 118, 255), width=12)
        d.rectangle([48, y0 + 44, W - 48, y1 - 44], outline=(188, 148, 78, 255), width=4)
        draw_centered(d, (80, y0 + 50, W - 80, y1 - 50), txt, get_font(126, True, serif=True), (252, 244, 222, 255), pad_x=40)
    save_2x(im, "vbs_cooler_header.png")


# 5. Walk-In Beer Cave Marquee Sign (1024x384)
def make_beer_cave_marquee():
    W, H = 2048, 768
    im = Image.new("RGBA", (W, H), (14, 38, 72, 255))
    d = ImageDraw.Draw(im)
    # Frosty gradient strips
    for y in range(H):
        t = y / float(H)
        r = int(14 + 18 * (1.0 - t))
        g = int(38 + 46 * (1.0 - t))
        b = int(78 + 58 * (1.0 - t))
        d.line([(0, y), (W, y)], fill=(r, g, b, 255))
    d.rounded_rectangle([34, 34, W - 34, H - 34], radius=34, outline=(180, 226, 255, 255), width=18)
    d.rounded_rectangle([62, 62, W - 62, H - 62], radius=22, outline=(220, 48, 48, 255), width=8)
    draw_centered(d, (80, 88, W - 80, 430), "ICE COLD BEER CAVE", get_font(168, True), (242, 250, 255, 255))
    d.rectangle([160, 455, W - 160, 472], fill=(158, 218, 255, 255))
    draw_centered(d, (100, 495, W - 100, 680), "34°F WALK-IN COOLER  •  KEGS  •  CASES  •  CRAFT", get_font(66, True), (255, 226, 132, 255), pad_x=36)
    save_2x(im, "vbs_beer_cave_marquee.png")


# 6. Aisle & Wall Category Signs Atlas (1024x1024 -> 2 cols x 4 rows)
def make_aisle_headers():
    W, H = 2048, 2048
    im = Image.new("RGBA", (W, H), (44, 24, 22, 255))
    d = ImageDraw.Draw(im)
    labels = [
        ("AISLE 1", "BOURBON & WHISKEY", (92, 26, 24)),
        ("AISLE 2", "VODKA • GIN • RUM", (28, 48, 78)),
        ("AISLE 3", "TEQUILA & LIQUEURS", (98, 52, 20)),
        ("AISLE 4", "FINE WINES", (82, 18, 38)),
        ("AISLE 5", "CRAFT BEER & SELTZERS", (26, 68, 42)),
        ("WEST WALL RESERVE", "FINE WINE & RARE SPIRITS", (62, 22, 28)),
        ("CHECKOUT", "WE CARD — MUST BE 21+", (138, 22, 26)),
        ("VILLAGE BOTTLE SHOPPE", "WEST LAFAYETTE • EST. PURDUE", (46, 30, 22)),
    ]
    cw, ch = W // 2, H // 4
    for idx, (sub, main, bg) in enumerate(labels):
        col, row = idx % 2, idx // 2
        x0, y0 = col * cw, row * ch
        x1, y1 = x0 + cw, y0 + ch
        d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], fill=(*bg, 255), outline=(228, 192, 118, 255), width=12)
        draw_centered(d, (x0 + 44, y0 + 48, x1 - 44, y0 + 185), sub, get_font(60, True), (235, 202, 132, 255), pad_x=28)
        draw_centered(d, (x0 + 44, y0 + 195, x1 - 44, y1 - 48), main, get_font(74, True, serif=True), (252, 248, 238, 255), pad_x=28)
    save_2x(im, "vbs_aisle_headers.png")


# 7. POS Touchscreen & Office CCTV Monitor Atlas (1024x512 -> Left POS, Right CCTV)
def make_pos_cctv():
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (22, 26, 34, 255))
    d = ImageDraw.Draw(im)
    # Left half: POS Register UI
    d.rectangle([20, 20, 1004, 1004], fill=(242, 244, 248, 255))
    d.rectangle([20, 20, 1004, 136], fill=(138, 22, 26, 255))
    draw_centered(d, (30, 24, 994, 130), "VILLAGE BOTTLE SHOPPE — POS #1", get_font(48, True), (255, 255, 255, 255))
    # Receipt items panel
    d.rectangle([42, 160, 560, 810], fill=(255, 255, 255, 255), outline=(190, 196, 204, 255), width=4)
    lines = [
        "1x Woodford Reserve 750ml   $36.99",
        "1x Sun King Sunlight 12pk   $18.99",
        "1x Josh Cellars Cab 750ml   $14.99",
        "1x Bell's Two Hearted 6pk   $11.99",
        "----------------------------------",
        "SUBTOTAL                    $82.96",
        "IN SALES TAX (7%)            $5.81",
        "TOTAL DUE                   $88.77",
    ]
    f_mono = get_font(25, True)
    for i, ln in enumerate(lines):
        col = (140, 22, 26, 255) if "TOTAL DUE" in ln else (32, 36, 44, 255)
        d.text((54, 184 + i * 74), ln, font=f_mono, fill=col)
    # Quick-key keypad on right
    btn_labels = ["ID 21+", "BEER", "WINE", "SPIRITS", "KEG", "ICE", "CASH", "CARD", "PAY"]
    for i, bl in enumerate(btn_labels):
        r, c = i // 3, i % 3
        bx0, by0 = 584 + c * 134, 160 + r * 142
        bg = (36, 132, 68, 255) if bl == "PAY" else ((180, 32, 32, 255) if bl == "ID 21+" else (48, 66, 94, 255))
        d.rounded_rectangle([bx0, by0, bx0 + 122, by0 + 126], radius=14, fill=bg)
        draw_centered(d, (bx0, by0, bx0 + 122, by0 + 126), bl, get_font(32, True), (255, 255, 255, 255))
    d.rounded_rectangle([42, 838, 982, 976], radius=14, fill=(28, 122, 62, 255))
    draw_centered(d, (42, 838, 982, 976), "AGE VERIFIED (21+)  •  READY FOR PAYMENT", get_font(44, True), (255, 255, 255, 255))

    # Right half: 4-Camera Security CCTV Quad Feed
    d.rectangle([1044, 20, 2028, 1004], fill=(14, 18, 24, 255))
    cams = [
        ("CAM 01 - FRONT ENTRY", (38, 48, 56)),
        ("CAM 02 - CHECKOUT POS", (46, 44, 38)),
        ("CAM 03 - MAIN AISLES", (42, 46, 48)),
        ("CAM 04 - BEER CAVE", (32, 44, 54)),
    ]
    for i, (title, tone) in enumerate(cams):
        r, c = i // 2, i % 2
        x0, y0 = 1064 + c * 476, 40 + r * 476
        x1, y1 = x0 + 462, y0 + 462
        d.rectangle([x0, y0, x1, y1], fill=(*tone, 255), outline=(88, 102, 118, 255), width=4)
        # Subtle shelf/floor perspective lines
        d.line([(x0 + 40, y1 - 30), (x0 + 190, y0 + 190)], fill=(96, 106, 116, 255), width=5)
        d.line([(x1 - 40, y1 - 30), (x1 - 190, y0 + 190)], fill=(96, 106, 116, 255), width=5)
        d.rectangle([x0 + 12, y0 + 12, x1 - 12, y0 + 68], fill=(10, 14, 20, 220))
        d.text((x0 + 24, y0 + 22), title, font=get_font(28, True), fill=(116, 242, 148, 255))
        d.ellipse([x1 - 46, y0 + 26, x1 - 24, y0 + 48], fill=(235, 42, 42, 255))
    save_2x(im, "vbs_pos_cctv_screens.png")


# 8. Beverage Case Packaging Atlas (1024x512 -> 3x2 grid of authentic brewery/wine carton graphics)
def make_case_labels():
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (235, 232, 225, 255))
    d = ImageDraw.Draw(im)
    packs = [
        ("SUN KING", "CREAM ALE • 12 PK", (212, 152, 28), (34, 24, 16)),
        ("LIGHT LAGER", "COLD BREWED • 24 PK", (26, 78, 152), (242, 246, 252)),
        ("MIDWEST IPA", "HOPPY CRAFT • 12 PK", (32, 92, 48), (244, 236, 198)),
        ("RESERVE RED", "CABERNET • 6 BTL", (96, 20, 32), (246, 228, 186)),
        ("AMBER LAGER", "TRADITIONAL • 12 PK", (148, 36, 24), (252, 238, 206)),
        ("HARD SELTZER", "VARIETY PACK • 12 PK", (228, 236, 244), (24, 52, 98)),
    ]
    cw, ch = W // 3, H // 2
    for i, (t1, t2, bg, fg) in enumerate(packs):
        c, r = i % 3, i // 3
        x0, y0 = c * cw, r * ch
        x1, y1 = x0 + cw, y0 + ch
        d.rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 10], fill=(*bg, 255), outline=(*fg, 255), width=10)
        d.rectangle([x0 + 28, y0 + 28, x1 - 28, y1 - 28], outline=(*fg, 180), width=4)
        draw_centered(d, (x0 + 36, y0 + 70, x1 - 36, y0 + 290), t1, get_font(86, True, serif=(i in (0, 3, 4))), (*fg, 255))
        draw_centered(d, (x0 + 36, y0 + 300, x1 - 36, y1 - 60), t2, get_font(48, True), (*fg, 255))
    save_2x(im, "vbs_case_labels.png")


if __name__ == "__main__":
    make_ada_parking()
    make_door_decals()
    make_neon_signs()
    make_cooler_header()
    make_beer_cave_marquee()
    make_aisle_headers()
    make_pos_cctv()
    make_case_labels()
    print("ALL 8 VBS TEXTURES GENERATED.")
