"""Generate packed RGBA PNG textures for Maclure Cooperative (128 Wiggins St.)."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join("audit", "maclure_cooperative", "second_pass", "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def get_serif(size, bold=True):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return get_font(size, bold=bold)


def make_boulder_sign():
    # Transparent RGBA engraved lettering: MACLURE / est. 1966
    im = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1 = get_font(126, bold=True)
    f2 = get_font(104, bold=True)
    for txt, font, y in [("MACLURE", f1, 105), ("est. 1966", f2, 265)]:
        bb = d.textbbox((0, 0), txt, font=font)
        w = bb[2] - bb[0]
        x = (1024 - w) // 2
        # Subtle carved shadow outline
        d.text((x + 3, y + 3), txt, font=font, fill=(10, 10, 10, 180))
        d.text((x, y), txt, font=font, fill=(22, 22, 20, 255))
    im.save(os.path.join(OUT_DIR, "maclure_boulder_sign.png"))


def make_tagboard():
    im = Image.new("RGBA", (512, 768), (156, 102, 54, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 496, 752], outline=(98, 58, 26, 255), width=8)
    f_hdr = get_serif(44, bold=True)
    f_sub = get_font(24, bold=True)
    f_sm = get_font(18, bold=False)
    for txt, f, y, col in [
        ("MACLURE", f_hdr, 36, (42, 22, 10, 255)),
        ("FIRE SAFETY TAGBOARD", f_sub, 92, (72, 36, 18, 255)),
        ("IN HOUSE          OUT", f_sub, 136, (30, 30, 28, 255)),
    ]:
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((512 - (bb[2] - bb[0])) // 2, y), txt, font=f, fill=col)
    d.line([40, 174, 472, 174], fill=(80, 46, 20, 255), width=3)
    d.line([256, 174, 256, 720], fill=(80, 46, 20, 255), width=2)
    # Draw rows of brass pegs and name tags
    for row in range(11):
        y = 198 + row * 46
        for col_i, x0 in enumerate((62, 158, 290, 386)):
            d.ellipse([x0, y, x0 + 14, y + 14], fill=(215, 175, 80, 255), outline=(90, 65, 25, 255))
            if (row + col_i) % 3 != 0:
                tag_col = (242, 236, 224, 255) if col_i < 2 else (216, 175, 170, 255)
                d.rounded_rectangle([x0 - 12, y + 12, x0 + 48, y + 36], radius=4, fill=tag_col, outline=(95, 70, 50, 255))
    im.save(os.path.join(OUT_DIR, "maclure_tagboard.png"))


def make_composite():
    # Authentic maroon-matted Purdue Maclure Cooperative member composite (11_1F)
    im = Image.new("RGBA", (1024, 768), (88, 38, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([22, 22, 1002, 746], outline=(196, 162, 104, 255), width=5)
    f_t = get_serif(44, bold=True)
    f_s = get_serif(28, bold=False)
    for txt, f, y in [("Maclure Cooperative", f_t, 165), ("Purdue University  •  2020–2021", f_s, 224)]:
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((1024 - (bb[2] - bb[0])) // 2, y), txt, font=f, fill=(240, 228, 204, 255))
    # Draw classic oval portrait rows
    skin_tones = [(228, 196, 172), (214, 178, 152), (195, 156, 130), (235, 206, 184)]
    hair_tones = [(62, 42, 28), (140, 98, 52), (42, 32, 26), (112, 64, 38), (186, 154, 96)]
    rows = [(8, 58), (7, 305), (8, 525)]
    idx = 0
    for count, y0 in rows:
        gap = 104
        x_start = (1024 - (count - 1) * gap) // 2
        for c in range(count):
            cx = x_start + c * gap
            cy = y0 + 52
            d.ellipse([cx - 32, cy - 42, cx + 32, cy + 42], fill=(224, 218, 210, 255), outline=(212, 182, 128, 255), width=3)
            st = skin_tones[idx % len(skin_tones)]
            ht = hair_tones[(idx * 3) % len(hair_tones)]
            d.ellipse([cx - 22, cy - 28, cx + 22, cy + 16], fill=(*ht, 255))
            d.ellipse([cx - 14, cy - 22, cx + 14, cy + 8], fill=(*st, 255))
            d.pieslice([cx - 24, cy + 8, cx + 24, cy + 46], 180, 360, fill=(58, 34, 42, 255))
            idx += 1
    im.save(os.path.join(OUT_DIR, "maclure_composite.png"))


def make_duties_board():
    im = Image.new("RGBA", (768, 512), (184, 142, 98, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, 756, 500], outline=(82, 54, 32, 255), width=10)
    # Pinned white flyers & duties schedule
    cards = [
        (42, 42, 340, 260, (248, 246, 240, 255), "WEEKLY DUTIES", ["Kitchen Crew: Mon / Wed", "Dining & Study: Tue / Thu", "2F Bath & Hall: Fri", "Basement BUM: Sat"]),
        (370, 42, 724, 240, (242, 224, 226, 255), "PROUD TO BE A", ["LADY OF MACLURE!", "Est. 1966 • 128 Wiggins St.", "Purdue Cooperative Council"]),
        (42, 282, 390, 468, (232, 240, 236, 255), "HOUSE CALENDAR", ["Chapter Meeting: Sun 7pm", "Formal Dinner: Thu 6pm", "Study Night: Tue 8pm"]),
        (414, 262, 724, 468, (248, 244, 228, 255), "CAMPUS RESOURCES", ["Purdue FSCL Office", "Academic Success Center", "Co-op Council Events"]),
    ]
    fh = get_font(22, bold=True)
    fb = get_font(17, bold=False)
    for x0, y0, x1, y1, bg, title, lines in cards:
        d.rectangle([x0, y0, x1, y1], fill=bg, outline=(160, 148, 136, 255), width=2)
        d.ellipse([(x0 + x1) // 2 - 6, y0 + 6, (x0 + x1) // 2 + 6, y0 + 18], fill=(180, 42, 42, 255))
        d.text((x0 + 16, y0 + 26), title, font=fh, fill=(44, 38, 42, 255))
        for i, ln in enumerate(lines):
            d.text((x0 + 16, y0 + 62 + i * 28), ln, font=fb, fill=(68, 62, 64, 255))
    im.save(os.path.join(OUT_DIR, "maclure_duties_board.png"))


def make_welcome_board():
    # Black felt letterboard (08_1F)
    im = Image.new("RGBA", (512, 512), (242, 240, 236, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([34, 34, 478, 478], fill=(32, 32, 34, 255))
    for y in range(44, 472, 16):
        d.line([38, y, 474, y], fill=(44, 44, 48, 255), width=2)
    f = get_font(44, bold=True)
    for txt, y in [("WELCOME", 136), ("TO", 206), ("MACLURE", 276), ("EST. 1966", 352)]:
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((512 - (bb[2] - bb[0])) // 2, y), txt, font=f, fill=(242, 240, 235, 255))
    im.save(os.path.join(OUT_DIR, "maclure_welcome_board.png"))


def make_chalkboard():
    im = Image.new("RGBA", (512, 768), (118, 80, 48, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, 484, 740], fill=(34, 38, 36, 255))
    fh = get_serif(42, bold=True)
    fb = get_font(26, bold=False)
    for txt, f, y, col in [
        ("LATE PLATES", fh, 64, (238, 236, 224, 255)),
        ("& DINNER MENU", get_font(28, bold=True), 118, (210, 220, 200, 255)),
        ("Mon: Baked Ziti & Salad", fb, 210, (226, 228, 222, 255)),
        ("Tue: Taco Bar", fb, 266, (226, 228, 222, 255)),
        ("Wed: Chicken Alfredo", fb, 322, (226, 228, 222, 255)),
        ("Thu: Formal Dinner 6pm", fb, 378, (242, 222, 170, 255)),
        ("Fri: Homemade Pizza", fb, 434, (226, 228, 222, 255)),
        ("Sign up by 4:30 PM!", get_font(28, bold=True), 560, (238, 198, 186, 255)),
    ]:
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((512 - (bb[2] - bb[0])) // 2, y), txt, font=f, fill=col)
    im.save(os.path.join(OUT_DIR, "maclure_chalkboard.png"))


def make_exit_sign():
    im = Image.new("RGBA", (512, 256), (235, 235, 232, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 496, 240], fill=(22, 22, 24, 255), outline=(210, 210, 205, 255), width=6)
    f = get_font(132, bold=True)
    bb = d.textbbox((0, 0), "EXIT", font=f)
    d.text(((512 - (bb[2] - bb[0])) // 2, 54), "EXIT", font=f, fill=(255, 42, 34, 255))
    im.save(os.path.join(OUT_DIR, "maclure_exit_sign.png"))


def make_art_home():
    # Crisp botanical & home art for living/study/guest rooms
    im = Image.new("RGBA", (512, 640), (246, 242, 236, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, 494, 622], outline=(168, 146, 118, 255), width=6)
    # Minimalist terracotta/sage botanical arch & leaves
    d.pieslice([116, 92, 396, 372], 180, 360, fill=(214, 174, 158, 255))
    d.rectangle([116, 232, 396, 446], fill=(214, 174, 158, 255))
    d.line([256, 446, 256, 162], fill=(56, 86, 68, 255), width=8)
    for y, s in [(210, -1), (255, 1), (300, -1), (345, 1), (390, -1)]:
        d.ellipse([256 + (10 if s > 0 else -78), y - 22, 256 + (78 if s > 0 else -10), y + 22], fill=(82, 118, 92, 255))
    f = get_serif(34, bold=True)
    for txt, y in [("HOME SWEET", 494), ("MACLURE", 540)]:
        bb = d.textbbox((0, 0), txt, font=f)
        d.text(((512 - (bb[2] - bb[0])) // 2, y), txt, font=f, fill=(64, 58, 54, 255))
    im.save(os.path.join(OUT_DIR, "maclure_art_home.png"))


if __name__ == "__main__":
    make_boulder_sign()
    make_tagboard()
    make_composite()
    make_duties_board()
    make_welcome_board()
    make_chalkboard()
    make_exit_sign()
    make_art_home()
    print("Generated 8 Maclure RGBA textures in", OUT_DIR)
