"""Generate 2x-supersampled antialiased TrueType RGBA textures for R150 Chauncey Cooperative (revision_r01)."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_chauncey_cooperative_fid805/second_pass/revision_r01/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def _font(size, bold=False, serif=False, italic=False):
    candidates = []
    if serif and italic:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold Italic.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
        ]
    elif serif and bold:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        ]
    elif serif:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        ]
    elif bold:
        candidates += [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    else:
        candidates += [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _save_2x(name, w, h, draw_fn):
    img = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    draw_fn(d, w * 2, h * 2)
    out = img.resize((w, h), Image.Resampling.LANCZOS)
    out.save(os.path.join(OUT_DIR, name))
    print("Saved:", name, out.size)


# 1. Porch Pediment "CHAUNCEY" (S02B, S03C)
def _porch_pediment(d, W, H):
    d.rectangle([0, 0, W, H], fill=(238, 238, 234, 255))
    # Subtle clapboard horizontal shadow lines matching white siding
    for y in range(44, H, 56):
        d.rectangle([0, y, W, y + 4], fill=(214, 214, 210, 255))
    f = _font(int(H * 0.28), bold=True, serif=True)
    txt = "CHAUNCEY"
    bb = d.textbbox((0, 0), txt, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - tw) // 2, int(H * 0.54) - th // 2), txt, fill=(22, 24, 28, 255), font=f)


# 2. Vertical "2 1 5" column numerals (S02B, S02C)
def _column_215(d, W, H):
    d.rectangle([0, 0, W, H], fill=(240, 240, 236, 255))
    f = _font(int(H * 0.22), bold=True, serif=True)
    for idx, ch in enumerate(("2", "1", "5")):
        bb = d.textbbox((0, 0), ch, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        cy = int(H * (0.20 + idx * 0.28))
        d.text(((W - tw) // 2, cy - th // 2), ch, fill=(20, 22, 26, 255), font=f)


# 3. Reddish-Brown Lawn Monument Sign "CHAUNCEY / COOPERATIVE / EST. 1937" (S01, S02B-C)
def _lawn_sign(d, W, H):
    d.rectangle([0, 0, W, H], fill=(108, 42, 40, 255))
    # Subtle horizontal wood plank grain grooves
    for y in range(H // 4, H, H // 4):
        d.rectangle([0, y - 3, W, y + 3], fill=(84, 30, 28, 255))
    # Subtle inset bevel frame
    d.rectangle([28, 28, W - 28, H - 28], outline=(136, 58, 54, 255), width=8)
    lines = [
        ("CHAUNCEY", int(H * 0.22), 0.24),
        ("COOPERATIVE", int(H * 0.145), 0.52),
        ("EST. 1937", int(H * 0.175), 0.77),
    ]
    for txt, sz, yfrac in lines:
        f = _font(sz, bold=True, serif=True)
        bb = d.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        tx = (W - tw) // 2
        ty = int(H * yfrac) - th // 2
        d.text((tx + 4, ty + 4), txt, fill=(58, 20, 18, 255), font=f)
        d.text((tx, ty), txt, fill=(242, 240, 234, 255), font=f)


# 4. 1F Chapter Room Golden-Yellow Wall Mural on Slate-Blue Wall (S05A!)
def _chapter_mural(d, W, H):
    d.rectangle([0, 0, W, H], fill=(56, 90, 122, 255))
    f1 = _font(int(H * 0.34), bold=True, serif=True, italic=True)
    f2 = _font(int(H * 0.15), bold=True, serif=True, italic=True)
    t1 = "Chauncey"
    t2 = "Cooperative  est. 1937"
    bb1 = d.textbbox((0, 0), t1, font=f1)
    bb2 = d.textbbox((0, 0), t2, font=f2)
    d.text(((W - (bb1[2] - bb1[0])) // 2 + 5, int(H * 0.14) + 5), t1, fill=(32, 52, 74, 255), font=f1)
    d.text(((W - (bb1[2] - bb1[0])) // 2, int(H * 0.14)), t1, fill=(214, 162, 42, 255), font=f1)
    d.text(((W - (bb2[2] - bb2[0])) // 2 + 3, int(H * 0.62) + 3), t2, fill=(32, 52, 74, 255), font=f2)
    d.text(((W - (bb2[2] - bb2[0])) // 2, int(H * 0.62)), t2, fill=(214, 162, 42, 255), font=f2)


# 5. Framed Vintage House Composite Portrait (S05A)
def _house_composite(d, W, H):
    d.rectangle([0, 0, W, H], fill=(238, 233, 222, 255))
    d.rectangle([28, 28, W - 28, H - 28], outline=(168, 146, 108, 255), width=6)
    f_hd = _font(int(H * 0.052), bold=True, serif=True)
    f_sub = _font(int(H * 0.036), serif=True)
    t1 = "CHAUNCEY COOPERATIVE HOUSE"
    t2 = "PURDUE UNIVERSITY  •  EST. 1937"
    bb1 = d.textbbox((0, 0), t1, font=f_hd)
    bb2 = d.textbbox((0, 0), t2, font=f_sub)
    d.text(((W - (bb1[2] - bb1[0])) // 2, 56), t1, fill=(42, 36, 30, 255), font=f_hd)
    d.text(((W - (bb2[2] - bb2[0])) // 2, 128), t2, fill=(92, 78, 60, 255), font=f_sub)
    # 3 rows x 7 sepia/portrait ovals (21 members) cleanly centered below subtitle
    cols = [(72, 68, 64), (86, 78, 70), (62, 66, 74), (94, 82, 72)]
    for row in range(3):
        ry = 290 + row * 225
        for col in range(7):
            rx = 152 + col * 162
            d.rectangle([rx - 48, ry - 60, rx + 48, ry + 60], fill=(215, 208, 196, 255), outline=(120, 108, 92, 255), width=3)
            c = cols[(row * 7 + col) % len(cols)]
            d.ellipse([rx - 20, ry - 38, rx + 20, ry + 2], fill=(176, 152, 132, 255))
            d.chord([rx - 36, ry + 4, rx + 36, ry + 70], 180, 360, fill=(*c, 255))
            d.rectangle([rx - 36, ry + 68, rx + 36, ry + 78], fill=(135, 125, 112, 255))


# 6. Cooperative House Jobs Weekly Duty Board
def _house_jobs(d, W, H):
    d.rectangle([0, 0, W, H], fill=(32, 46, 38, 255))
    d.rectangle([20, 20, W - 20, H - 20], outline=(160, 128, 84, 255), width=14)
    f_hd = _font(int(H * 0.078), bold=True, serif=False)
    f_row = _font(int(H * 0.042), bold=False, serif=False)
    title = "CHAUNCEY HOUSE JOBS"
    bb = d.textbbox((0, 0), title, font=f_hd)
    d.text(((W - (bb[2] - bb[0])) // 2, 58), title, fill=(235, 200, 92, 255), font=f_hd)
    d.line([70, 165, W - 70, 165], fill=(215, 220, 210, 255), width=4)
    rows = [
        ("KITCHEN & DINNER CREW", "MON - THU  5:00 PM"),
        ("DISHWASHING & PANTRY", "DAILY ROTATION"),
        ("LIVING & CHAPTER ROOMS", "FRI HOUSE CLEANUP"),
        ("FRONT PORCH & LAWN", "SAT 10:00 AM"),
        ("HOUSE CHAPTER MEETING", "SUN  7:00 PM"),
    ]
    for i, (job, tm) in enumerate(rows):
        y = 215 + i * 126
        d.text((86, y), job, fill=(232, 236, 230, 255), font=f_row)
        bb2 = d.textbbox((0, 0), tm, font=f_row)
        d.text((W - 86 - (bb2[2] - bb2[0]), y), tm, fill=(172, 206, 188, 255), font=f_row)
        d.line([80, y + 84, W - 80, y + 84], fill=(64, 86, 72, 255), width=2)


# 7. Purdue Boilermakers / Chauncey Framed Poster (FRUP & Member Bedrooms)
def _frup_poster(d, W, H):
    d.rectangle([0, 0, W, H], fill=(20, 22, 26, 255))
    d.rectangle([36, 36, W - 36, H - 36], outline=(206, 168, 72, 255), width=12)
    d.rectangle([62, 62, W - 62, H - 62], outline=(136, 112, 52, 255), width=4)
    f1 = _font(int(H * 0.110), bold=True, serif=True)
    f2 = _font(int(H * 0.072), bold=True, serif=False)
    f3 = _font(int(H * 0.036), bold=True, serif=True)
    # Stylized Old Gold shield badge
    cx, cy = W // 2, int(H * 0.46)
    d.polygon([(cx - 190, cy - 170), (cx + 190, cy - 170), (cx + 165, cy + 95), (cx, cy + 210), (cx - 165, cy + 95)],
              fill=(206, 168, 72, 255), outline=(245, 225, 160, 255))
    d.polygon([(cx - 160, cy - 140), (cx + 160, cy - 140), (cx + 140, cy + 75), (cx, cy + 175), (cx - 140, cy + 75)],
              fill=(26, 28, 34, 255))
    fp = _font(int(H * 0.18), bold=True, serif=True)
    bbp = d.textbbox((0, 0), "P", font=fp)
    d.text((cx - (bbp[2] - bbp[0]) // 2, cy - (bbp[3] - bbp[1]) // 2 - 22), "P", fill=(216, 178, 78, 255), font=fp)
    for txt, fnt, yf, col in [
        ("PURDUE", f1, 0.15, (242, 240, 234, 255)),
        ("BOILERMAKERS", f2, 0.74, (216, 178, 78, 255)),
        ("CHAUNCEY COOPERATIVE  •  1937", f3, 0.85, (200, 200, 198, 255)),
    ]:
        bb = d.textbbox((0, 0), txt, font=fnt)
        d.text(((W - (bb[2] - bb[0])) // 2, int(H * yf) - (bb[3] - bb[1]) // 2), txt, fill=col, font=fnt)


# 8. Living Room / FRUP TV Broadcast Screen
def _tv_screen(d, W, H):
    # Deep stadium evening sky + green turf + broadcast scorebug
    d.rectangle([0, 0, W, int(H * 0.42)], fill=(28, 46, 78, 255))
    d.rectangle([0, int(H * 0.42), W, H], fill=(38, 108, 52, 255))
    # Yard lines
    for x in range(120, W, 160):
        d.line([x, int(H * 0.44), x - 90, H], fill=(220, 232, 218, 255), width=5)
    # Stadium upper deck lights
    for lx in (240, 520, 760, 1040):
        d.rectangle([lx - 45, 70, lx + 45, 115], fill=(252, 248, 224, 255))
    # Bottom broadcast scorebug bar
    d.rectangle([60, H - 140, W - 60, H - 36], fill=(18, 20, 26, 245), outline=(206, 168, 72, 255), width=4)
    f = _font(int(H * 0.068), bold=True, serif=False)
    d.text((100, H - 112), "PURDUE  28", fill=(216, 178, 78, 255), font=f)
    d.text((510, H - 112), "ROSS-ADE", fill=(238, 240, 244, 255), font=f)
    d.text((920, H - 112), "Q4  2:14", fill=(130, 215, 160, 255), font=f)


_save_2x("CC_Porch_Pediment.png", 1024, 384, _porch_pediment)
_save_2x("CC_Column_215.png", 256, 640, _column_215)
_save_2x("CC_Lawn_Sign.png", 1024, 640, _lawn_sign)
_save_2x("CC_Chapter_Mural.png", 1024, 384, _chapter_mural)
_save_2x("CC_House_Composite.png", 640, 512, _house_composite)
_save_2x("CC_House_Jobs_Board.png", 640, 480, _house_jobs)
_save_2x("CC_FRUP_Poster_Purdue.png", 512, 640, _frup_poster)
_save_2x("CC_TV_Screen.png", 640, 384, _tv_screen)
