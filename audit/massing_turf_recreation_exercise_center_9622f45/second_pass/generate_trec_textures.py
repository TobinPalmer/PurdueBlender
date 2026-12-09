"""Generate crisp, anti-aliased RGBA textures for Rank 167 TREC (packed into .blend during build)."""
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("audit/massing_turf_recreation_exercise_center_9622f45/second_pass/textures")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/mnt/c/Windows/Fonts/arialbd.ttf" if bold else "/mnt/c/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(draw, cx, cy, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fill)


def build_turf_field():
    """
    2048 x 3072 authentic Purdue TREC 60 yd x 40 yd indoor synthetic turf pitch
    matching purduesports_trec_interior_01.jpg, 02.jpg, and 03.jpg:
      - Alternating mowed grass stripes (transverse E-W 5-yard bands)
      - Crisp WHITE full-field soccer pitch (touchlines, endlines, halfway, 18-yd box, 6-yd box, corner arcs, white hash blocks)
      - Crisp PURDUE GOLD / YELLOW multi-sport markings (large center circle, transverse small-sided / flag football lines, creases)
      - Subtle Boilermaker Block P center emblem
    UV mapping: u in [0, 1] maps West->East (36.58 m), v in [0, 1] maps South->North (54.86 m).
    """
    W, H = 2048, 3072
    img = Image.new("RGBA", (W, H), (36, 98, 46, 255))
    d = ImageDraw.Draw(img)

    # 12 alternating 5-yard transverse mowed stripes (60 yards total)
    n_stripes = 12
    pad_x = 96   # ~1.7 m turf margin inside UV border
    pad_y = 110  # ~2.0 m turf margin inside UV border
    fx0, fx1 = pad_x, W - pad_x
    fy0, fy1 = pad_y, H - pad_y
    fw, fh = fx1 - fx0, fy1 - fy0

    for i in range(n_stripes + 2):
        y0 = int(i * H / (n_stripes + 2))
        y1 = int((i + 1) * H / (n_stripes + 2))
        col = (34, 96, 44, 255) if i % 2 == 0 else (44, 112, 52, 255)
        d.rectangle([0, y0, W, y1], fill=col)

    # Subtle vertical longitudinal seam micro-stripes for realistic AstroTurf texture
    for x in range(0, W, 64):
        d.rectangle([x, 0, x + 2, H], fill=(30, 86, 40, 255))

    WHITE = (242, 245, 242, 255)
    GOLD = (226, 186, 56, 255)
    BLACK = (24, 24, 26, 255)
    lw_w = 10
    lw_g = 9

    # --- PURDUE GOLD / YELLOW MULTI-SPORT LINES (seen prominently in interior_01 & 02!) ---
    cx, cy = W // 2, H // 2
    # Outer yellow multi-sport / flag football / lacrosse box slightly inset
    gx0, gx1 = fx0 + 68, fx1 - 68
    gy0, gy1 = fy0 + 96, fy1 - 96
    d.rectangle([gx0, gy0, gx1, gy1], outline=GOLD, width=lw_g)

    # Large GOLD Center Circle (signature feature in purduesports_trec_interior_02.jpg!)
    cr = int(fw * 0.215)
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], outline=GOLD, width=lw_g + 2)
    # Inner faint double-line midfield band (seen in interior_02.jpg!)
    d.line([(fx0, cy - 28), (fx1, cy - 28)], fill=(195, 198, 170, 255), width=5)
    d.line([(fx0, cy + 28), (fx1, cy + 28)], fill=(195, 198, 170, 255), width=5)

    # Transverse Gold 10-yard / small-sided lines & cross-field divisions
    for frac in (0.16, 0.33, 0.67, 0.84):
        yy = int(fy0 + fh * frac)
        d.line([(gx0, yy), (gx1, yy)], fill=GOLD, width=lw_g - 1)

    # Gold transverse goal boxes on East & West sidelines (for 2 cross-field small-sided pitches, seen in interior_02.jpg!)
    for cy_sub in (int(fy0 + fh * 0.25), int(fy0 + fh * 0.75)):
        d.rectangle([gx0, cy_sub - 190, gx0 + 180, cy_sub + 190], outline=GOLD, width=lw_g - 1)
        d.rectangle([gx1 - 180, cy_sub - 190, gx1, cy_sub + 190], outline=GOLD, width=lw_g - 1)

    # Gold corner arcs (seen in interior_03.jpg!)
    arc_r = 72
    d.arc([fx0 - arc_r, fy0 - arc_r, fx0 + arc_r, fy0 + arc_r], 0, 90, fill=GOLD, width=lw_g)
    d.arc([fx1 - arc_r, fy0 - arc_r, fx1 + arc_r, fy0 + arc_r], 90, 180, fill=GOLD, width=lw_g)
    d.arc([fx0 - arc_r, fy1 - arc_r, fx0 + arc_r, fy1 + arc_r], 270, 360, fill=GOLD, width=lw_g)
    d.arc([fx1 - arc_r, fy1 - arc_r, fx1 + arc_r, fy1 + arc_r], 180, 270, fill=GOLD, width=lw_g)

    # --- CRISP WHITE FULL-FIELD SOCCER PITCH LINES (seen in interior_01, 02, 03!) ---
    d.rectangle([fx0, fy0, fx1, fy1], outline=WHITE, width=lw_w)
    # Halfway line + center spot
    d.line([(fx0, cy), (fx1, cy)], fill=WHITE, width=lw_w)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=WHITE)

    # White 18-yard penalty boxes & 6-yard goal boxes at South (top of image) & North (bottom of image)
    pb_w = int(fw * 0.56)
    pb_h = int(fh * 0.145)
    gb_w = int(fw * 0.28)
    gb_h = int(fh * 0.055)
    # Top end
    d.rectangle([cx - pb_w // 2, fy0, cx + pb_w // 2, fy0 + pb_h], outline=WHITE, width=lw_w)
    d.rectangle([cx - gb_w // 2, fy0, cx + gb_w // 2, fy0 + gb_h], outline=WHITE, width=lw_w)
    d.ellipse([cx - 12, fy0 + int(pb_h * 0.72) - 12, cx + 12, fy0 + int(pb_h * 0.72) + 12], fill=WHITE)
    d.arc([cx - 170, fy0 + pb_h - 110, cx + 170, fy0 + pb_h + 110], 18, 162, fill=WHITE, width=lw_w)
    # Bottom end
    d.rectangle([cx - pb_w // 2, fy1 - pb_h, cx + pb_w // 2, fy1], outline=WHITE, width=lw_w)
    d.rectangle([cx - gb_w // 2, fy1 - gb_h, cx + gb_w // 2, fy1], outline=WHITE, width=lw_w)
    d.ellipse([cx - 12, fy1 - int(pb_h * 0.72) - 12, cx + 12, fy1 - int(pb_h * 0.72) + 12], fill=WHITE)
    d.arc([cx - 170, fy1 - pb_h - 110, cx + 170, fy1 - pb_h + 110], 198, 342, fill=WHITE, width=lw_w)

    # White rectangular sideline dash/yard blocks (distinctive detail visible in interior_01.jpg!)
    for i in range(1, 12):
        yy = int(fy0 + fh * i / 12.0)
        d.rectangle([fx0 + 18, yy - 14, fx0 + 54, yy + 14], fill=WHITE)
        d.rectangle([fx1 - 54, yy - 14, fx1 - 18, yy + 14], fill=WHITE)

    # Crisp endzone small hash ticks along both endlines
    for i in range(1, 8):
        xx = int(fx0 + fw * i / 8.0)
        d.rectangle([xx - 12, fy0 + 22, xx + 12, fy0 + 48], fill=WHITE)
        d.rectangle([xx - 12, fy1 - 48, xx + 12, fy1 - 22], fill=WHITE)

    # Crisp Purdue Old Gold / Black Center Block P Emblem cleanly on top of midfield lines
    p_font = load_font(300, bold=True)
    for ox in (-10, -5, 0, 5, 10):
        for oy in (-10, -5, 0, 5, 10):
            if ox * ox + oy * oy <= 120:
                draw_centered(d, cx + ox, cy + oy, "P", p_font, (218, 178, 78, 255))
    draw_centered(d, cx, cy, "P", p_font, (26, 26, 28, 255))

    img.save(OUT_DIR / "trec_turf_field.png")


def build_scoreboard():
    W, H = 1024, 384
    img = Image.new("RGBA", (W, H), (16, 17, 20, 255))
    d = ImageDraw.Draw(img)
    GOLD = (206, 170, 88, 255)
    AMBER = (255, 198, 52, 255)
    RED = (255, 68, 48, 255)
    WHITE = (244, 244, 240, 255)

    d.rectangle([8, 8, W - 8, H - 8], outline=GOLD, width=6)
    d.rectangle([16, 16, W - 16, 84], fill=GOLD)
    draw_centered(d, W // 2, 50, "PURDUE RECWELL  •  TREC INDOOR TURF", load_font(34), (16, 16, 18, 255))

    # Clock box
    d.rectangle([362, 106, 662, 232], fill=(8, 8, 10, 255), outline=(90, 85, 72, 255), width=3)
    draw_centered(d, 512, 168, "14:25", load_font(86), AMBER)

    # Home / Guest boxes
    draw_centered(d, 190, 126, "BOILERMAKERS", load_font(30), WHITE)
    d.rectangle([90, 152, 290, 272], fill=(8, 8, 10, 255), outline=GOLD, width=3)
    draw_centered(d, 190, 212, "03", load_font(84), RED)

    draw_centered(d, 834, 126, "GUEST", load_font(30), WHITE)
    d.rectangle([734, 152, 934, 272], fill=(8, 8, 10, 255), outline=GOLD, width=3)
    draw_centered(d, 834, 212, "01", load_font(84), RED)

    # Period / Half indicator
    draw_centered(d, 512, 260, "HALF", load_font(22), GOLD)
    d.rectangle([462, 278, 562, 344], fill=(8, 8, 10, 255), outline=(90, 85, 72, 255), width=2)
    draw_centered(d, 512, 311, "2", load_font(48), AMBER)

    draw_centered(d, 190, 326, "TURF RECREATION", load_font(20), GOLD)
    draw_centered(d, 834, 326, "EXERCISE CENTER", load_font(20), GOLD)

    img.save(OUT_DIR / "trec_scoreboard.png")


def build_banner():
    W, H = 1024, 320
    img = Image.new("RGBA", (W, H), (20, 20, 22, 255))
    d = ImageDraw.Draw(img)
    GOLD = (207, 174, 96, 255)
    d.rectangle([10, 10, W - 10, H - 10], outline=GOLD, width=8)
    d.rectangle([24, 24, W - 24, H - 24], outline=(110, 92, 52, 255), width=3)
    draw_centered(d, W // 2, 100, "PURDUE RECREATION & WELLNESS", load_font(44), GOLD)
    d.rectangle([110, 146, W - 110, 152], fill=GOLD)
    draw_centered(d, W // 2, 196, "TURF RECREATION EXERCISE CENTER", load_font(38), (245, 244, 240, 255))
    draw_centered(d, W // 2, 256, "BOILER UP  •  HAMMER DOWN", load_font(26), GOLD)
    img.save(OUT_DIR / "trec_banner_boilerup.png")


def build_lobby_welcome():
    W, H = 1024, 384
    img = Image.new("RGBA", (W, H), (26, 27, 30, 255))
    d = ImageDraw.Draw(img)
    GOLD = (207, 174, 96, 255)
    d.rectangle([0, 0, W, 18], fill=GOLD)
    d.rectangle([0, H - 18, W, H], fill=GOLD)
    draw_centered(d, W // 2, 118, "TREC", load_font(120), GOLD)
    draw_centered(d, W // 2, 228, "TURF RECREATION EXERCISE CENTER", load_font(40), (244, 244, 242, 255))
    draw_centered(d, W // 2, 294, "PURDUE UNIVERSITY  •  FRANCE A. CORDOVA RECWELL COMPLEX", load_font(24), (195, 192, 184, 255))
    img.save(OUT_DIR / "trec_lobby_welcome.png")


def build_tv_schedule():
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (18, 20, 24, 255))
    d = ImageDraw.Draw(img)
    GOLD = (212, 176, 94, 255)
    WHITE = (242, 244, 246, 255)
    d.rectangle([0, 0, W, 96], fill=GOLD)
    draw_centered(d, W // 2, 48, "TODAY AT TREC  •  INDOOR TURF SCHEDULE", load_font(36), (18, 18, 20, 255))

    rows = [
        ("08:00 - 12:00", "OPEN RECREATION TURF", "ALL FIELDS"),
        ("12:00 - 14:00", "DROP-IN SOCCER & ULTIMATE", "NORTH / SOUTH"),
        ("14:30 - 16:30", "PURDUE CLUB LACROSSE", "FULL 60x40 YD"),
        ("17:00 - 19:00", "INTRAMURAL FLAG FOOTBALL", "FIELDS 1 & 2"),
        ("19:30 - 22:00", "CLUB SOCCER & OPEN REC", "ALL FIELDS"),
    ]
    f_t = load_font(28, bold=True)
    f_n = load_font(28, bold=False)
    for idx, (tm, act, zone) in enumerate(rows):
        y0 = 122 + idx * 82
        bg = (28, 31, 37, 255) if idx % 2 == 0 else (22, 25, 30, 255)
        d.rectangle([32, y0, W - 32, y0 + 66], fill=bg, outline=(56, 60, 68, 255), width=2)
        d.text((54, y0 + 18), tm, font=f_t, fill=GOLD)
        d.text((310, y0 + 18), act, font=f_n, fill=WHITE)
        d.text((770, y0 + 18), zone, font=f_t, fill=(140, 212, 152, 255))

    img.save(OUT_DIR / "trec_tv_schedule.png")


def build_ext_plaque():
    W, H = 768, 320
    img = Image.new("RGBA", (W, H), (28, 26, 24, 255))
    d = ImageDraw.Draw(img)
    GOLD = (212, 180, 102, 255)
    d.rectangle([10, 10, W - 10, H - 10], outline=GOLD, width=6)
    d.rectangle([22, 22, W - 22, H - 22], outline=(120, 102, 62, 255), width=2)
    draw_centered(d, W // 2, 92, "TREC", load_font(86), GOLD)
    draw_centered(d, W // 2, 178, "TURF RECREATION EXERCISE CENTER", load_font(31), (242, 240, 234, 255))
    d.rectangle([90, 214, W - 90, 218], fill=GOLD)
    draw_centered(d, W // 2, 256, "1252 THIRD STREET  •  PURDUE RECWELL", load_font(24), GOLD)
    img.save(OUT_DIR / "trec_ext_plaque.png")


def build_rules_sign():
    W, H = 760, 860
    img = Image.new("RGBA", (W, H), (242, 240, 235, 255))
    d = ImageDraw.Draw(img)
    GOLD = (196, 158, 72, 255)
    DARK = (24, 24, 26, 255)
    d.rectangle([16, 16, W - 16, H - 16], outline=DARK, width=6)
    d.rectangle([22, 22, W - 22, 152], fill=DARK)
    draw_centered(d, W // 2, 70, "PURDUE RECWELL", load_font(38), GOLD)
    draw_centered(d, W // 2, 118, "TREC TURF FIELD POLICIES", load_font(30), (245, 245, 242, 255))

    rules = [
        "1. VALID PURDUE ID REQUIRED AT CHECK-IN",
        "2. ATHLETIC SHOES OR MOLDED CLEATS ONLY",
        "3. NO METAL CLEATS OR SPIKES ON TURF",
        "4. NO FOOD, GUM, SEEDS, OR SUGARY DRINKS",
        "5. WATER ONLY IN SEALED BOTTLES",
        "6. STORE BAGS IN LOCKERS OR CUBBIES",
        "7. DO NOT HANG ON GOALS OR NETTING",
        "8. RECWELL RESERVATIONS HAVE PRIORITY",
    ]
    f = load_font(22, bold=True)
    for i, r in enumerate(rules):
        y = 204 + i * 72
        d.rectangle([48, y - 6, 58, y + 26], fill=GOLD)
        d.text((76, y - 2), r, font=f, fill=DARK)

    d.rectangle([48, H - 76, W - 48, H - 36], fill=GOLD)
    draw_centered(d, W // 2, H - 56, "EMERGENCY: CALL 911  •  RECWELL DESK", load_font(22), DARK)
    img.save(OUT_DIR / "trec_rules_sign.png")


if __name__ == "__main__":
    build_turf_field()
    build_scoreboard()
    build_banner()
    build_lobby_welcome()
    build_tv_schedule()
    build_ext_plaque()
    build_rules_sign()
    print("Generated 7 TREC RGBA textures in", OUT_DIR)
