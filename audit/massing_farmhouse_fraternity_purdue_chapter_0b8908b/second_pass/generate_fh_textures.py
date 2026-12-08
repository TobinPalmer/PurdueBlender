"""Generate high-resolution anti-aliased TrueType graphics for FarmHouse Fraternity (Purdue Chapter).
All generated PNGs are packed directly into modular/buildings/massing_farmhouse_fraternity_purdue_chapter_0b8908b.blend
via bpy.data.images.load() + .pack() so the exported .blend has 0 external links.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT, exist_ok=True)


def _font(size: int, bold: bool = True, serif: bool = True):
    cands = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if serif and bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
        if serif
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    )
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _center_text(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - w // 2 - bb[0], cy - h // 2 - bb[1]), text, font=font, fill=fill)


def gen_monument_sign():
    """Arched Indiana limestone monument sign: FarmHouse / Fraternity / Purdue Chapter / 1952."""
    w, h = 1024, 768
    im = Image.new("RGBA", (w, h), (206, 194, 174, 255))
    d = ImageDraw.Draw(im)
    # Subtle natural Indiana limestone grain & mottling
    for y in range(0, h, 4):
        v = int(6 * math.sin(y * 0.045) + 4 * math.cos(y * 0.11))
        d.line([(0, y), (w, y)], fill=(206 + v, 194 + v, 174 + v, 255), width=4)
    # Subtle beveled border inset
    d.rectangle([18, 18, w - 18, h - 18], outline=(172, 160, 140, 255), width=4)
    f1 = _font(148, bold=True, serif=True)
    f2 = _font(104, bold=True, serif=True)
    f3 = _font(72, bold=True, serif=True)
    f4 = _font(64, bold=True, serif=True)
    # Subtle carved shadow + crisp black engraved serif lettering
    for off, col in (((3, 3), (232, 222, 206, 255)), ((0, 0), (28, 30, 32, 255))):
        _center_text(d, w // 2 + off[0], 240 + off[1], "FarmHouse", f1, col)
        _center_text(d, w // 2 + off[0], 395 + off[1], "Fraternity", f2, col)
        _center_text(d, w // 2 + off[0], 545 + off[1], "Purdue Chapter", f3, col)
        _center_text(d, w // 2 + off[0], 642 + off[1], "1952", f4, col)
    im.save(os.path.join(OUT, "FH_Monument_Sign.png"))


def gen_belt_farmhouse():
    """Carved 'FARMHOUSE' on 1F Indiana limestone belt course."""
    w, h = 1024, 192
    im = Image.new("RGBA", (w, h), (212, 202, 184, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, h, 3):
        v = int(4 * math.sin(y * 0.09))
        d.line([(0, y), (w, y)], fill=(212 + v, 202 + v, 184 + v, 255), width=3)
    d.line([(0, 8), (w, 8)], fill=(178, 168, 150, 255), width=4)
    d.line([(0, h - 8), (w, h - 8)], fill=(170, 160, 142, 255), width=4)
    f = _font(102, bold=True, serif=True)
    _center_text(d, w // 2 + 2, h // 2 + 2, "F A R M H O U S E", f, (235, 227, 212, 255))
    _center_text(d, w // 2, h // 2, "F A R M H O U S E", f, (38, 36, 34, 255))
    im.save(os.path.join(OUT, "FH_Belt_FarmHouse.png"))


def gen_portico_pediment():
    """White beadboard SE portico frieze/pediment graphic ('FH' + '1028')."""
    w, h = 1024, 512
    im = Image.new("RGBA", (w, h), (242, 241, 236, 255))
    d = ImageDraw.Draw(im)
    # Crisp vertical beadboard grooves
    for x in range(16, w, 24):
        d.line([(x, 0), (x, h)], fill=(214, 213, 208, 255), width=2)
    f_fh = _font(148, bold=True, serif=True)
    f_num = _font(74, bold=True, serif=True)
    _center_text(d, w // 2, 248, "FH", f_fh, (40, 44, 48, 255))
    _center_text(d, w // 2, 438, "1028", f_num, (42, 45, 48, 255))
    im.save(os.path.join(OUT, "FH_Portico_Pediment.png"))


def gen_crest_shield():
    """Brushed-silver/limestone FarmHouse Coat-of-Arms Crest ('1905 / FARMHOUSE') on brick-toned backing."""
    w, h = 768, 896
    im = Image.new("RGBA", (w, h), (112, 52, 42, 255))
    d = ImageDraw.Draw(im)
    # Subtle matching brick courses behind crest so edges blend cleanly into SE gable
    bh, bw = 26, 72
    for row, y in enumerate(range(0, h, bh)):
        off = (bw // 2) if row % 2 else 0
        d.line([(0, y), (w, y)], fill=(158, 152, 142, 255), width=2)
        for x in range(-off, w, bw):
            v = ((row * 17 + x * 13) % 21) - 10
            d.rectangle([x + 2, y + 2, x + bw - 2, y + bh - 2], fill=(116 + v, 54 + v // 2, 44 + v // 2, 255))
    cx = w // 2
    # Knight helmet crest at top
    d.ellipse([cx - 56, 48, cx + 56, 174], fill=(214, 212, 206, 255), outline=(64, 62, 60, 255), width=6)
    d.polygon([(cx - 46, 148), (cx + 46, 148), (cx + 68, 210), (cx - 68, 210)],
              fill=(206, 204, 198, 255), outline=(64, 62, 60, 255))
    # Main Heraldic Shield
    shield = [
        (cx - 210, 210), (cx + 210, 210), (cx + 210, 485),
        (cx + 150, 610), (cx, 705), (cx - 150, 610), (cx - 210, 485),
    ]
    d.polygon(shield, fill=(218, 216, 210, 255), outline=(56, 54, 52, 255))
    # Inner shield border
    shield_in = [
        (cx - 186, 232), (cx + 186, 232), (cx + 186, 476),
        (cx + 132, 590), (cx, 678), (cx - 132, 590), (cx - 186, 476),
    ]
    d.polygon(shield_in, fill=(192, 190, 184, 255), outline=(62, 60, 58, 255))
    # Diagonal heraldic bend with 3 FarmHouse stars
    d.polygon([(cx - 184, 236), (cx - 102, 236), (cx + 184, 522), (cx + 184, 604), (cx - 184, 318)],
              fill=(228, 226, 220, 255), outline=(56, 54, 52, 255))
    for sx, sy in ((cx - 105, 310), (cx, 415), (cx + 100, 515)):
        pts = []
        for k in range(10):
            a = math.radians(-90 + k * 36)
            r = 28 if k % 2 == 0 else 12
            pts.append((sx + r * math.cos(a), sy + r * math.sin(a)))
        d.polygon(pts, fill=(44, 46, 48, 255))
    # Emblem symbols: Lamp of learning (upper right) & sickle/wheat sheaf (lower left)
    d.ellipse([cx + 42, 275, cx + 152, 332], fill=(64, 66, 68, 255))
    d.polygon([(cx + 84, 332), (cx + 114, 332), (cx + 124, 360), (cx + 74, 360)], fill=(64, 66, 68, 255))
    d.arc([cx - 148, 430, cx - 44, 555], start=180, end=35, fill=(52, 54, 56, 255), width=14)
    d.ellipse([cx - 32, 552, cx + 32, 628], fill=(78, 76, 70, 255), outline=(44, 42, 40, 255), width=4)
    # Scroll ribbon at bottom reading '19  FARMHOUSE  05'
    d.rounded_rectangle([cx - 255, 675, cx + 255, 795], radius=36,
                        fill=(224, 222, 216, 255), outline=(52, 50, 48, 255), width=7)
    _center_text(d, cx, 735, "19  FARMHOUSE  05", _font(48, bold=True, serif=True), (38, 40, 42, 255))
    im.save(os.path.join(OUT, "FH_Crest_Shield.png"))


def gen_fh_flag():
    """Green & White FarmHouse Fraternity Flag (gold 'FH' on green hoist, shield on white fly)."""
    w, h = 768, 512
    im = Image.new("RGBA", (w, h), (242, 242, 240, 255))
    d = ImageDraw.Draw(im)
    # Hunter green left half (FarmHouse official colors: Green, Gold & White!)
    d.rectangle([0, 0, w // 2, h], fill=(24, 110, 56, 255))
    _center_text(d, w // 4, h // 2, "FH", _font(176, bold=True, serif=True), (222, 184, 52, 255))
    # Simplified dark-green shield emblem on right white half
    cx, cy = 3 * w // 4, h // 2
    sh = [(cx - 88, cy - 110), (cx + 88, cy - 110), (cx + 88, cy + 25), (cx, cy + 115), (cx - 88, cy + 25)]
    d.polygon(sh, fill=(235, 235, 232, 255), outline=(28, 92, 50, 255))
    d.line([(cx - 84, cy - 104), (cx + 84, cy + 22)], fill=(28, 92, 50, 255), width=14)
    _center_text(d, cx, cy + 148, "1905", _font(42, bold=True, serif=True), (24, 92, 50, 255))
    im.save(os.path.join(OUT, "FH_Flag_GreenWhite.png"))


def gen_basketball_court():
    """NW Courtyard Green & Yellow-Gold 'FH' Basketball Court surface (matching ext_nw_courtyard_arcade_kjg.jpg!)."""
    w, h = 1024, 1536
    im = Image.new("RGBA", (w, h), (44, 108, 78, 255))
    d = ImageDraw.Draw(im)
    # Subtle modular sport-tile grid texture
    for x in range(0, w, 32):
        d.line([(x, 0), (x, h)], fill=(40, 100, 72, 255), width=1)
    for y in range(0, h, 32):
        d.line([(0, y), (w, y)], fill=(40, 100, 72, 255), width=1)
    gold = (224, 196, 48, 255)
    # Outer boundary lines
    m = 56
    d.rectangle([m, m, w - m, h - m], outline=gold, width=10)
    # Half-court line & center circle
    d.line([(m, h // 2), (w - m, h // 2)], fill=gold, width=10)
    r_mid = 148
    d.ellipse([w // 2 - r_mid, h // 2 - r_mid, w // 2 + r_mid, h // 2 + r_mid], outline=gold, width=10)
    _center_text(d, w // 2, h // 2, "FH", _font(148, bold=True, serif=True), gold)
    # Top & Bottom keys + 3-point arcs
    kw, kh = 260, 340
    for is_top in (True, False):
        if is_top:
            d.rectangle([w // 2 - kw // 2, m, w // 2 + kw // 2, m + kh], outline=gold, width=10)
            d.arc([w // 2 - 130, m + kh - 130, w // 2 + 130, m + kh + 130], 0, 180, fill=gold, width=10)
            d.arc([w // 2 - 360, m - 220, w // 2 + 360, m + 460], 10, 170, fill=gold, width=10)
        else:
            d.rectangle([w // 2 - kw // 2, h - m - kh, w // 2 + kw // 2, h - m], outline=gold, width=10)
            d.arc([w // 2 - 130, h - m - kh - 130, w // 2 + 130, h - m - kh + 130], 180, 360, fill=gold, width=10)
            d.arc([w // 2 - 360, h - m - 460, w // 2 + 360, h - m + 220], 190, 350, fill=gold, width=10)
    im.save(os.path.join(OUT, "FH_Court_Surface.png"))


def gen_chapter_banner():
    """Forest-green & gold FarmHouse Chapter Room crest banner."""
    w, h = 1024, 640
    im = Image.new("RGBA", (w, h), (22, 68, 40, 255))
    d = ImageDraw.Draw(im)
    gold = (218, 178, 62, 255)
    cream = (242, 238, 224, 255)
    d.rectangle([28, 28, w - 28, h - 28], outline=gold, width=10)
    d.rectangle([48, 48, w - 48, h - 48], outline=gold, width=3)
    _center_text(d, w // 2, 160, "FARMHOUSE FRATERNITY", _font(64, bold=True, serif=True), gold)
    _center_text(d, w // 2, 290, "PURDUE CHAPTER", _font(86, bold=True, serif=True), cream)
    d.line([(210, 372), (w - 210, 372)], fill=gold, width=4)
    _center_text(d, w // 2, 448, "BUILDERS OF MEN  •  EST. 1952", _font(42, bold=True, serif=True), gold)
    _center_text(d, w // 2, 530, "1028 MITCH DANIELS BLVD  •  WEST LAFAYETTE", _font(30, bold=False, serif=False), cream)
    im.save(os.path.join(OUT, "FH_Chapter_Banner.png"))


def gen_composite_frame():
    """Classic fraternity brother composite portrait board."""
    w, h = 1024, 768
    im = Image.new("RGBA", (w, h), (236, 230, 214, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], outline=(24, 76, 44, 255), width=8)
    _center_text(d, w // 2, 72, "FARMHOUSE FRATERNITY  •  PURDUE", _font(44, bold=True, serif=True), (24, 72, 42, 255))
    # 4 rows x 9 oval portraits
    for r in range(4):
        for c in range(9):
            px = 92 + c * 105
            py = 180 + r * 138
            tone = 120 + ((r * 19 + c * 31) % 60)
            d.ellipse([px - 32, py - 42, px + 32, py + 42], fill=(42, 46, 52, 255), outline=(182, 152, 72, 255), width=3)
            d.ellipse([px - 14, py - 24, px + 14, py + 4], fill=(tone + 40, tone + 16, tone - 2, 255))
            d.pieslice([px - 24, py + 2, px + 24, py + 50], 180, 360, fill=(28, 42, 34, 255))
    im.save(os.path.join(OUT, "FH_Composite_Frame.png"))


def gen_landscape_art():
    """Warm Indiana rural countryside oil painting (matching Parlor hallway art in int_f1_parlor_lounge_kjg.jpg!)."""
    w, h = 768, 512
    im = Image.new("RGBA", (w, h), (186, 198, 206, 255))
    d = ImageDraw.Draw(im)
    for y in range(240):
        t = y / 240.0
        d.line([(0, y), (w, y)], fill=(int(142 + 68 * t), int(164 + 48 * t), int(186 + 24 * t), 255))
    # Golden autumn meadow & tree-lined Indiana country road
    for y in range(240, h):
        t = (y - 240) / (h - 240)
        d.line([(0, y), (w, y)], fill=(int(108 - 34 * t), int(96 - 30 * t), int(58 - 20 * t), 255))
    # Winding country lane
    d.polygon([(w // 2 - 22, 250), (w // 2 + 22, 250), (w // 2 + 150, h), (w // 2 - 140, h)], fill=(154, 142, 118, 255))
    # Tree groves left & right
    for tx, ty, rx, ry, col in [
        (110, 210, 120, 110, (54, 72, 46, 255)),
        (230, 225, 95, 90, (78, 86, 48, 255)),
        (640, 205, 130, 118, (48, 66, 44, 255)),
        (535, 228, 92, 84, (96, 84, 46, 255)),
    ]:
        d.ellipse([tx - rx, ty - ry, tx + rx, ty + ry], fill=col)
    im.save(os.path.join(OUT, "FH_Landscape_Art.png"))


def gen_exit_sign():
    """Glowing red EXIT sign over courtyard French doors (matching int_f1_parlor_lounge_kjg.jpg!)."""
    w, h = 256, 128
    im = Image.new("RGBA", (w, h), (225, 226, 228, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, w - 10, h - 10], fill=(246, 246, 246, 255), outline=(140, 142, 146, 255), width=6)
    _center_text(d, w // 2, h // 2, "EXIT", _font(72, bold=True, serif=False), (218, 28, 28, 255))
    im.save(os.path.join(OUT, "FH_Exit_Sign.png"))


if __name__ == "__main__":
    gen_monument_sign()
    gen_belt_farmhouse()
    gen_portico_pediment()
    gen_crest_shield()
    gen_fh_flag()
    gen_basketball_court()
    gen_chapter_banner()
    gen_composite_frame()
    gen_landscape_art()
    gen_exit_sign()
    print("Generated 10 FarmHouse TrueType textures in", OUT)
