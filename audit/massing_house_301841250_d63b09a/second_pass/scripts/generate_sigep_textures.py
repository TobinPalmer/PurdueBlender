"""Generate 18 crisp 2x-supersampled TrueType RGBA textures for Rank 112:
Sigma Phi Epsilon (massing_house_301841250_d63b09a, 690 Waldron St., Indiana Alpha Chapter)."""

import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_house_301841250_d63b09a/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=False, serif=False):
    cands = []
    if serif:
        cands += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    else:
        cands += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save_2x(img, fname, w, h):
    img.resize((w, h), Image.Resampling.LANCZOS).save(os.path.join(OUT_DIR, fname))


def centered(d, cx, y, txt, font, fill):
    bb = d.textbbox((0, 0), txt, font=font)
    d.text((cx - (bb[2] - bb[0]) // 2, y), txt, font=font, fill=fill)


def make_monument_sign():
    """Carved Indiana limestone NW corner monument sign (gsv_01)."""
    W, H = 1600, 1024
    img = Image.new("RGBA", (W, H), (218, 210, 194, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([42, 42, W - 42, H - 42], outline=(138, 128, 112, 255), width=10)
    centered(d, W // 2, 130, "Σ Φ Ε", get_font(176, bold=True, serif=True), (64, 34, 72, 255))
    d.line([260, 355, W - 260, 355], fill=(148, 36, 42, 255), width=10)
    centered(d, W // 2, 415, "SIGMA PHI EPSILON", get_font(104, bold=True, serif=True), (52, 48, 44, 255))
    centered(d, W // 2, 590, "INDIANA ALPHA CHAPTER", get_font(66, bold=True), (132, 34, 42, 255))
    centered(d, W // 2, 710, "690 WALDRON STREET  •  EST. 1905", get_font(54, bold=True), (82, 76, 68, 255))
    save_2x(img, "ext_monument_sign.png", 800, 512)


def make_north_spe_sign():
    """Bold white ΣΦΕ letters on dark charcoal plaque above North terrace wall (gsv_05)."""
    W, H = 1536, 512
    img = Image.new("RGBA", (W, H), (24, 26, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([22, 22, W - 22, H - 22], outline=(202, 178, 128, 255), width=8)
    centered(d, W // 2, 95, "Σ Φ Ε", get_font(280, bold=True, serif=True), (248, 246, 242, 255))
    save_2x(img, "ext_north_spe.png", 768, 256)


def make_entry_lintel():
    """Carved limestone SIGMA PHI EPSILON lintel over West recessed entry portico (gsv_02/03)."""
    W, H = 1600, 384
    img = Image.new("RGBA", (W, H), (218, 210, 195, 255))
    d = ImageDraw.Draw(img)
    centered(d, W // 2, 110, "SIGMA PHI EPSILON", get_font(108, bold=True, serif=True), (64, 58, 52, 255))
    save_2x(img, "ext_entry_lintel.png", 800, 192)


def make_sigep_crest():
    """Iconic Golden Heart & Purple/Red Sigma Phi Epsilon coat-of-arms crest over front door."""
    W, H = 768, 768
    img = Image.new("RGBA", (W, H), (34, 26, 24, 255))
    d = ImageDraw.Draw(img)
    # Outer gold shield border + purple/red quartered field + golden heart center
    d.rounded_rectangle([38, 38, W - 38, H - 38], radius=90, fill=(78, 28, 92, 255), outline=(218, 186, 108, 255), width=22)
    d.polygon([(120, 240), (384, 150), (648, 240), (580, 560), (384, 665), (188, 560)], fill=(158, 28, 38, 255), outline=(230, 198, 118, 255))
    d.ellipse([240, 235, 395, 395], fill=(230, 196, 104, 255))
    d.ellipse([373, 235, 528, 395], fill=(230, 196, 104, 255))
    d.polygon([(248, 345), (520, 345), (384, 545)], fill=(230, 196, 104, 255))
    centered(d, W // 2, 315, "ΣΦΕ", get_font(94, bold=True, serif=True), (68, 22, 78, 255))
    save_2x(img, "ext_sigep_crest.png", 384, 384)


def make_us_flag():
    """Crisp US Flag with stars canton cleanly on left hoist."""
    W, H = 1280, 768
    img = Image.new("RGBA", (W, H), (242, 240, 234, 255))
    d = ImageDraw.Draw(img)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            d.rectangle([0, int(i * sh), W, int((i + 1) * sh)], fill=(176, 30, 38, 255))
    cw, ch = int(W * 0.42), int(sh * 7)
    d.rectangle([0, 0, cw, ch], fill=(24, 44, 96, 255))
    for r in range(5):
        for c in range(6):
            sx = int(42 + c * (cw - 84) / 5)
            sy = int(38 + r * (ch - 76) / 4)
            d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(246, 246, 244, 255))
    save_2x(img, "ext_flag_us.png", 640, 384)


def make_indiana_flag():
    """Indiana State Flag (royal navy blue w/ golden torch & 19 stars)."""
    W, H = 1280, 768
    img = Image.new("RGBA", (W, H), (18, 42, 108, 255))
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2
    # Golden torch
    d.polygon([(cx - 24, cy - 110), (cx + 24, cy - 110), (cx + 12, cy + 145), (cx - 12, cy + 145)], fill=(236, 198, 64, 255))
    d.ellipse([cx - 38, cy - 170, cx + 38, cy - 95], fill=(246, 206, 72, 255))
    # Ring of 13 outer + 5 inner stars
    for i in range(13):
        a = 2 * math.pi * i / 13
        sx, sy = int(cx + math.cos(a) * 235), int(cy + math.sin(a) * 235)
        d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=(238, 202, 72, 255))
    save_2x(img, "ext_flag_indiana.png", 640, 384)


def make_sigep_flag():
    """Sigma Phi Epsilon Purple, Red & Gold Diagonal Banner Flag (gsv_01, gsv_03)."""
    W, H = 1280, 768
    img = Image.new("RGBA", (W, H), (84, 30, 102, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(0, H), (W, 0), (W, H)], fill=(172, 30, 40, 255))
    d.line([(0, H), (W, 0)], fill=(232, 192, 76, 255), width=92)
    centered(d, W // 2, 285, "Σ Φ Ε", get_font(172, bold=True, serif=True), (248, 244, 232, 255))
    save_2x(img, "ext_flag_sigep.png", 640, 384)


def make_charter_plaque():
    """1905 Indiana Alpha Founding Charter Plaque for Grand Foyer."""
    W, H = 1280, 960
    img = Image.new("RGBA", (W, H), (238, 228, 204, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([38, 38, W - 38, H - 38], outline=(84, 32, 98, 255), width=14)
    d.rectangle([66, 66, W - 66, H - 66], outline=(176, 144, 72, 255), width=6)
    centered(d, W // 2, 118, "SIGMA PHI EPSILON", get_font(86, bold=True, serif=True), (72, 26, 86, 255))
    centered(d, W // 2, 232, "INDIANA ALPHA CHAPTER  •  CHARTERED 1905", get_font(44, bold=True), (146, 30, 38, 255))
    d.line([200, 318, W - 200, 318], fill=(166, 134, 68, 255), width=6)
    lines = [
        "PURDUE UNIVERSITY  •  WEST LAFAYETTE, INDIANA",
        "690 WALDRON STREET  •  BUILT 1922",
        "VIRTUE  •  DILIGENCE  •  BROTHERLY LOVE",
        "BALANCED MAN CHAPTER  •  SOUND MIND, SOUND BODY",
        "BUILDING BALANCED LEADERS FOR OVER A CENTURY",
    ]
    for i, ln in enumerate(lines):
        centered(d, W // 2, 388 + i * 90, ln, get_font(38, bold=(i == 2), serif=(i != 2)), (52, 46, 40, 255))
    save_2x(img, "int_charter_plaque.png", 640, 480)


def make_chapter_composite():
    """Formal Chapter Composite Photo Grid for Dining Hall."""
    W, H = 1536, 1024
    img = Image.new("RGBA", (W, H), (26, 24, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([32, 32, W - 32, H - 32], outline=(206, 178, 114, 255), width=10)
    centered(d, W // 2, 68, "SIGMA PHI EPSILON  •  INDIANA ALPHA  •  PURDUE UNIVERSITY", get_font(48, bold=True, serif=True), (218, 192, 128, 255))
    cols = [(142, 116, 98), (118, 96, 82), (160, 134, 114), (104, 88, 78)]
    for r in range(4):
        for c in range(9):
            px = 136 + c * 144
            py = 190 + r * 185
            d.rounded_rectangle([px, py, px + 108, py + 140], radius=10, fill=(44, 48, 56, 255), outline=(182, 158, 102, 255), width=3)
            d.ellipse([px + 28, py + 22, px + 80, py + 76], fill=(*cols[(r + c) % 4], 255))
            d.pieslice([px + 14, py + 78, px + 94, py + 150], 180, 360, fill=(32, 34, 42, 255))
    save_2x(img, "int_composite.png", 768, 512)


def make_balanced_man_board():
    """Balanced Man Program Display for Study Library & Skylight Mezzanine."""
    W, H = 1536, 896
    img = Image.new("RGBA", (W, H), (24, 20, 32, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, W - 28, H - 28], outline=(214, 184, 108, 255), width=10)
    d.rectangle([28, 28, W - 28, 170], fill=(76, 26, 92, 255))
    centered(d, W // 2, 64, "THE BALANCED MAN PROGRAM  •  ΣΦΕ", get_font(64, bold=True, serif=True), (248, 242, 224, 255))
    cards = [
        ("SOUND MIND", "3.48 Chapter GPA\nFaculty Fellows\nStudy Library", (152, 30, 42)),
        ("SOUND BODY", "Intramural Champs\nVolleyball & Fitness\nWellness Mentors", (86, 32, 104)),
        ("BROTHERHOOD", "Sigma • Phi • Epsilon\nBrother Mentor\nPurdue Alumni Net", (166, 128, 42)),
    ]
    for i, (t, body, col) in enumerate(cards):
        x0 = 76 + i * 476
        d.rounded_rectangle([x0, 235, x0 + 432, 790], radius=22, fill=(36, 32, 46, 255), outline=(*col, 255), width=8)
        d.rectangle([x0 + 24, 265, x0 + 408, 348], fill=(*col, 255))
        centered(d, x0 + 216, 284, t, get_font(44, bold=True), (250, 248, 242, 255))
        for j, line in enumerate(body.split("\n")):
            centered(d, x0 + 216, 425 + j * 96, line, get_font(40), (232, 230, 236, 255))
    save_2x(img, "int_balanced_man.png", 768, 448)


def make_study_whiteboard():
    """Chapter Academic & Study Schedule Whiteboard."""
    W, H = 1600, 800
    img = Image.new("RGBA", (W, H), (242, 244, 246, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(156, 162, 170, 255), width=8)
    d.text((70, 56), "INDIANA ALPHA  •  STUDY LIBRARY & ACADEMIC SCHEDULE", font=get_font(48, bold=True), fill=(74, 26, 88, 255))
    d.line([70, 128, W - 70, 128], fill=(156, 30, 40, 255), width=6)
    items = [
        "MON  7:00 PM  —  Engineering & Calc Peer Tutoring (Library)",
        "TUE  6:30 PM  —  Faculty Fellow Fireside Dinner (Dining Hall)",
        "WED  7:30 PM  —  Balanced Man Challenge Seminar (Loft)",
        "THU  8:00 PM  —  Resume & Career Prep Workshop (Commons)",
        "SUN  6:00 PM  —  Formal Chapter Meeting (3F Chapter Loft)",
    ]
    for i, ln in enumerate(items):
        d.text((88, 184 + i * 108), ln, font=get_font(42), fill=(36, 42, 52, 255))
    save_2x(img, "int_study_whiteboard.png", 800, 400)


def make_chapter_banner():
    """Vertical Purple, Red & Gold Chapter Banner for 3F Chapter Loft."""
    W, H = 896, 1536
    img = Image.new("RGBA", (W, H), (76, 26, 92, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([36, 36, W - 36, H - 36], outline=(224, 192, 108, 255), width=14)
    d.rectangle([68, 68, W - 68, H - 68], outline=(168, 32, 42, 255), width=8)
    centered(d, W // 2, 165, "Σ Φ Ε", get_font(184, bold=True, serif=True), (232, 202, 118, 255))
    d.line([180, 415, W - 180, 415], fill=(224, 192, 108, 255), width=8)
    centered(d, W // 2, 490, "SIGMA PHI", get_font(96, bold=True, serif=True), (248, 245, 238, 255))
    centered(d, W // 2, 620, "EPSILON", get_font(96, bold=True, serif=True), (248, 245, 238, 255))
    centered(d, W // 2, 845, "INDIANA ALPHA", get_font(68, bold=True), (232, 202, 118, 255))
    centered(d, W // 2, 960, "PURDUE UNIVERSITY", get_font(56, bold=True), (236, 232, 224, 255))
    centered(d, W // 2, 1215, "EST. 1905  •  690 WALDRON", get_font(48, bold=True), (218, 196, 148, 255))
    save_2x(img, "int_chapter_banner.png", 448, 768)


def make_campus_art(fname, title, sky_top, sky_bot):
    """Warm framed Purdue campus artwork."""
    W, H = 1280, 960
    img = Image.new("RGBA", (W, H), (*sky_top, 255))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = tuple(int(sky_top[i] * (1 - t) + sky_bot[i] * t) for i in range(3))
        d.line([0, y, W, y], fill=(*c, 255))
    d.rectangle([0, 620, W, H], fill=(42, 64, 40, 255))
    d.rectangle([585, 220, 695, 640], fill=(154, 62, 46, 255))
    d.polygon([(572, 220), (640, 122), (708, 220)], fill=(214, 174, 88, 255))
    d.ellipse([614, 280, 666, 332], fill=(244, 238, 220, 255))
    d.rectangle([170, 440, 470, 640], fill=(142, 68, 52, 255))
    d.rectangle([810, 455, 1110, 640], fill=(166, 152, 134, 255))
    d.rectangle([0, 810, W, H], fill=(24, 22, 26, 255))
    centered(d, W // 2, 855, title, get_font(42, bold=True, serif=True), (222, 198, 142, 255))
    save_2x(img, fname, 640, 480)


def make_laptop_screen():
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (242, 245, 250, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 62], fill=(32, 26, 44, 255))
    d.text((24, 16), "ME 300 Thermodynamics  —  Purdue Engineering Notes", font=get_font(26, bold=True), fill=(218, 192, 124, 255))
    for r in range(7):
        yy = 106 + r * 68
        d.line([40, yy, W - 40, yy], fill=(204, 212, 222, 255), width=2)
        for c in range(3):
            xx = 52 + c * 310
            d.rectangle([xx, yy + 14, xx + 240, yy + 42], fill=(176, 190, 208, 255) if r == 0 else (222, 228, 236, 255))
    save_2x(img, "int_laptop_screen.png", 512, 320)


def make_exit_sign():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (248, 248, 246, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(188, 32, 28, 255), width=18)
    centered(d, W // 2, 108, "EXIT", get_font(260, bold=True), (206, 28, 24, 255))
    save_2x(img, "int_exit_sign.png", 512, 256)


def make_sigep_rug():
    """Woven Purple, Red & Old Gold SigEp Foyer Welcome Rug."""
    W, H = 1280, 768
    img = Image.new("RGBA", (W, H), (68, 24, 82, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([38, 38, W - 38, H - 38], outline=(218, 188, 108, 255), width=18)
    d.rectangle([76, 76, W - 76, H - 76], outline=(156, 30, 40, 255), width=10)
    centered(d, W // 2, 175, "Σ Φ Ε", get_font(210, bold=True, serif=True), (228, 198, 118, 255))
    centered(d, W // 2, 470, "INDIANA ALPHA  •  EST. 1905", get_font(62, bold=True), (244, 238, 224, 255))
    save_2x(img, "int_foyer_rug.png", 640, 384)


def main():
    make_monument_sign()
    make_north_spe_sign()
    make_entry_lintel()
    make_sigep_crest()
    make_us_flag()
    make_indiana_flag()
    make_sigep_flag()
    make_charter_plaque()
    make_chapter_composite()
    make_balanced_man_board()
    make_study_whiteboard()
    make_chapter_banner()
    make_campus_art("int_art_bell_tower.png", "PURDUE BELL TOWER  •  GOLDEN HOUR", (54, 72, 112), (226, 166, 98))
    make_campus_art("int_art_waldron.png", "690 WALDRON STREET  •  INDIANA ALPHA", (48, 86, 128), (192, 146, 112))
    make_campus_art("int_art_autumn.png", "WEST LAFAYETTE CAMPUS  •  AUTUMN", (42, 74, 118), (154, 186, 214))
    make_laptop_screen()
    make_exit_sign()
    make_sigep_rug()
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".png"))
    print(f"Generated {len(files)} RGBA textures in {OUT_DIR}:")
    for f in files:
        im = Image.open(os.path.join(OUT_DIR, f))
        print(f"  {f:28s} {im.size[0]:4d}x{im.size[1]:4d} {im.mode}")


if __name__ == "__main__":
    main()
