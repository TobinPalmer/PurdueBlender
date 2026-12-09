"""Generate crisp packed RGBA textures for R200 Alpha Phi revision_r02:
1. piano_sheet_music.png (512x384): double-page classical score for the L2 baby grand piano.
2. room_plaques_atlas.png (1024x512): 4x4 grid of brushed-bronze room plaques (301..308, 401..408).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "art_textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_sheet_music():
    W, H = 512, 384
    img = Image.new("RGBA", (W, H), (246, 241, 228, 255))
    d = ImageDraw.Draw(img)
    # Subtle paper border & center fold shadow
    d.rectangle([6, 6, W - 7, H - 7], outline=(205, 196, 178, 255), width=2)
    for dx in range(-8, 9):
        alpha = max(0, 28 - abs(dx) * 3)
        d.line([(W // 2 + dx, 6), (W // 2 + dx, H - 7)], fill=(140, 130, 115, alpha))
    d.line([(W // 2, 6), (W // 2, H - 7)], fill=(165, 155, 138, 255), width=2)

    f_title = load_font(16, bold=True)
    f_sub = load_font(11, bold=False)
    d.text((62, 18), "ALPHA PHI HYMN", fill=(42, 32, 26, 255), font=f_title)
    d.text((88, 38), "Andante Cantabile", fill=(88, 74, 62, 255), font=f_sub)
    d.text((314, 18), "DELTA MU CHAPTER", fill=(42, 32, 26, 255), font=f_title)

    # Draw 4 grand staves per page with realistic musical notation
    ink = (36, 32, 28, 255)
    for page_x0, page_x1 in [(26, W // 2 - 20), (W // 2 + 20, W - 26)]:
        for st in range(4):
            y_base = 66 + st * 74
            # Treble + bass 5-line staves
            for sub in (0, 28):
                for ln in range(5):
                    y = y_base + sub + ln * 5
                    d.line([(page_x0, y), (page_x1, y)], fill=(90, 82, 74, 255), width=1)
            # Bar lines
            d.line([(page_x0, y_base), (page_x0, y_base + 48)], fill=ink, width=2)
            for bx in (page_x0 + 72, page_x0 + 144, page_x1):
                d.line([(bx, y_base), (bx, y_base + 48)], fill=ink, width=1)
            # Musical notes & stems
            pattern = [2, 1, 3, 2, 4, 3, 1, 2, 3, 0, 2, 1]
            for idx, npos in enumerate(pattern):
                nx = page_x0 + 18 + idx * 17
                if nx > page_x1 - 12:
                    break
                ny_t = y_base + npos * 5
                d.ellipse([nx - 4, ny_t - 3, nx + 4, ny_t + 3], fill=ink)
                d.line([(nx + 3, ny_t), (nx + 3, ny_t - 16)], fill=ink, width=2)
                ny_b = y_base + 28 + ((npos + 2) % 4) * 5
                d.ellipse([nx - 4, ny_b - 3, nx + 4, ny_b + 3], fill=ink)
                d.line([(nx - 3, ny_b), (nx - 3, ny_b + 15)], fill=ink, width=2)
                if idx % 2 == 1:
                    d.line([(nx - 14, ny_t - 16), (nx + 3, ny_t - 16)], fill=ink, width=3)

    out_p = OUT_DIR / "piano_sheet_music.png"
    img.save(out_p)
    print(f"Saved {out_p}")


def make_room_plaques_atlas():
    # 4 cols x 4 rows = 16 cells (256x128 each):
    # Row 0 (top in image, V=[0.75..1.00]): 301, 302, 303, 304
    # Row 1 (V=[0.50..0.75]):               305, 306, 307, 308
    # Row 2 (V=[0.25..0.50]):               401, 402, 403, 404
    # Row 3 (bottom in image, V=[0.00..0.25]): 405, 406, 407, 408
    W, H = 1024, 512
    cw, ch = 256, 128
    img = Image.new("RGBA", (W, H), (56, 40, 28, 255))
    d = ImageDraw.Draw(img)

    f_num = load_font(56, bold=True)
    f_sub = load_font(16, bold=True)

    rooms = [
        "301", "302", "303", "304",
        "305", "306", "307", "308",
        "401", "402", "403", "404",
        "405", "406", "407", "408",
    ]
    for idx, rnum in enumerate(rooms):
        row = idx // 4
        col = idx % 4
        x0, y0 = col * cw, row * ch
        x1, y1 = x0 + cw, y0 + ch
        # Rich dark brushed-bronze plaque plate with warm brass double border
        d.rectangle([x0 + 4, y0 + 4, x1 - 5, y1 - 5], fill=(48, 34, 24, 255), outline=(196, 158, 92, 255), width=4)
        d.rectangle([x0 + 12, y0 + 12, x1 - 13, y1 - 13], outline=(152, 118, 66, 255), width=2)
        # Corner rivets
        for rx in (x0 + 20, x1 - 21):
            for ry in (y0 + 20, y1 - 21):
                d.ellipse([rx - 3, ry - 3, rx + 3, ry + 3], fill=(214, 178, 110, 255))
        # Subtle Alpha Phi header + bold room number centered
        sub = "ALPHA PHI"
        sb = d.textbbox((0, 0), sub, font=f_sub)
        sw = sb[2] - sb[0]
        d.text((x0 + (cw - sw) // 2, y0 + 18), sub, fill=(208, 172, 108, 255), font=f_sub)

        nb = d.textbbox((0, 0), rnum, font=f_num)
        nw = nb[2] - nb[0]
        nh = nb[3] - nb[1]
        d.text((x0 + (cw - nw) // 2, y0 + 44 + (64 - nh) // 2 - nb[1] // 2), rnum, fill=(242, 224, 178, 255), font=f_num)

    out_p = OUT_DIR / "room_plaques_atlas.png"
    img.save(out_p)
    print(f"Saved {out_p}")


if __name__ == "__main__":
    make_sheet_music()
    make_room_plaques_atlas()
