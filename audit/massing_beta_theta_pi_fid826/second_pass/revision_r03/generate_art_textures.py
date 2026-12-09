#!/usr/bin/env python3
"""
Generate 8 museum-quality 1024x768 collegiate fine-art & archival heritage textures
for Beta Theta Pi (Beta Mu Chapter, 150 Littleton St, West Lafayette, IN — Est. 1903 / House 1927).

Outputs crisp anti-aliased RGBA PNGs in audit/massing_beta_theta_pi_fid826/second_pass/revision_r03/art_textures/
which the Blender builder loads and packs directly inside massing_beta_theta_pi_fid826.blend (0 external deps).
"""
from __future__ import annotations
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_beta_theta_pi_fid826/second_pass/revision_r03/art_textures"
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 1024, 768

def load_font(size: int, bold: bool = False, italic: bool = False):
    candidates = []
    if bold:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
            "/System/Library/Fonts/Supplemental/Baskerville.ttc",
            "/System/Library/Fonts/Times.ttc",
        ]
    elif italic:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf",
            "/System/Library/Fonts/Times.ttc",
        ]
    else:
        candidates += [
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
            "/System/Library/Fonts/Supplemental/Palatino.ttc",
            "/System/Library/Fonts/Times.ttc",
        ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def fbm_2d(h: int, w: int, octaves: int = 5, base_scale: float = 4.0, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 0.5
    norm = 0.0
    for o in range(octaves):
        gh = max(2, int(base_scale * (2 ** o)))
        gw = max(2, int(base_scale * (w / h) * (2 ** o)))
        grid = rng.random((gh, gw), dtype=np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BICUBIC)
        acc += (np.asarray(im, dtype=np.float32) / 255.0) * amp
        norm += amp
        amp *= 0.52
    return acc / norm

def add_canvas_grain(arr: np.ndarray, strength: float = 0.032, seed: int = 1) -> np.ndarray:
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    weave = (np.sin(xx * 1.45) * 0.5 + np.sin(yy * 1.45) * 0.5) * 0.45
    fine = (fbm_2d(h, w, octaves=3, base_scale=28.0, seed=seed) - 0.5) * 1.4
    out = arr.copy()
    out[:, :, :3] = np.clip(out[:, :, :3] + (weave[:, :, None] + fine[:, :, None]) * strength, 0.0, 1.0)
    return out

def save_rgba(arr: np.ndarray, name: str):
    im = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8), mode="RGBA")
    im.save(os.path.join(OUT_DIR, name))
    print("Saved art:", name, im.size)

def draw_centered_text(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw // 2 - bb[0], cy - th // 2 - bb[1]), text, font=font, fill=fill)

# 1. ORNATE BETA THETA PI HERALDIC COAT OF ARMS (Deep Midnight Velvet + Shaded Gold Leaf)
def make_crest():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    vig = 0.65 + 0.35 * np.exp(-((u - 0.5) ** 2 * 2.8 + (v - 0.48) ** 2 * 2.8))
    noise = fbm_2d(H, W, octaves=5, base_scale=6.0, seed=11)
    arr = np.ones((H, W, 4), dtype=np.float32)
    arr[:, :, 0] = (0.045 + 0.025 * noise) * vig
    arr[:, :, 1] = (0.085 + 0.032 * noise) * vig
    arr[:, :, 2] = (0.175 + 0.045 * noise) * vig

    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)

    gold_hi = (224, 186, 92, 255)
    gold_mid = (188, 148, 62, 255)
    gold_dk = (128, 96, 36, 255)
    burgundy = (138, 36, 48, 255)
    beta_blue = (34, 78, 142, 255)
    cream = (236, 226, 204, 255)

    # Ornate double gold filigree border + corner rosettes
    d.rectangle([38, 34, W - 38, H - 34], outline=gold_mid, width=6)
    d.rectangle([54, 50, W - 54, H - 50], outline=gold_hi, width=2)
    d.rectangle([62, 58, W - 62, H - 58], outline=gold_dk, width=2)
    for cx, cy in ((54, 50), (W - 54, 50), (54, H - 50), (W - 54, H - 50)):
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(22, 36, 66, 255), outline=gold_hi, width=3)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=gold_hi)

    # Subtle radial sunburst behind shield
    cx, cy = W // 2, 365
    for k in range(36):
        ang = 2 * math.pi * k / 36
        r1 = 195 if k % 2 == 0 else 155
        d.line([(cx, cy), (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))], fill=(46, 64, 98, 110), width=2)

    # Classical Tudor Heraldic Shield (smooth curved heater shield!)
    def shield_pts(scale: float = 1.0, dy: float = 0.0):
        pts = [(cx - 145 * scale, 185 + dy), (cx + 145 * scale, 185 + dy), (cx + 145 * scale, 330 + dy)]
        for i in range(1, 21):
            t = i / 20.0
            x = cx + 145 * scale * (1.0 - t ** 1.35)
            y = 330 + dy + 205 * scale * math.sin(t * math.pi * 0.5)
            pts.append((x, y))
        for i in range(1, 21):
            t = i / 20.0
            x = cx - 145 * scale * (t ** 1.35)
            y = 330 + dy + 205 * scale * math.sin((1.0 - t) * math.pi * 0.5)
            pts.append((x, y))
        return pts

    d.polygon(shield_pts(1.06), fill=gold_dk)
    d.polygon(shield_pts(1.03), fill=gold_hi)
    # Clip mask for quartered/chevron shield interior
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(shield_pts(0.96), fill=255)
    interior = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(interior)
    idraw.rectangle([cx - 170, 170, cx + 170, 355], fill=burgundy)
    idraw.rectangle([cx - 170, 355, cx + 170, 560], fill=beta_blue)
    # Gold chevron + double pinstripe
    idraw.polygon([(cx - 165, 398), (cx, 295), (cx + 165, 398), (cx + 165, 444), (cx, 342), (cx - 165, 444)], fill=gold_hi)
    idraw.line([(cx - 165, 405), (cx, 303), (cx + 165, 405)], fill=gold_dk, width=3)
    idraw.line([(cx - 165, 437), (cx, 335), (cx + 165, 437)], fill=gold_dk, width=3)
    # Three crisp 5-pointed gold stars across upper chief
    for sx, sy, sr in ((cx - 74, 245, 22), (cx, 228, 25), (cx + 74, 245, 22)):
        spts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = sr if k % 2 == 0 else sr * 0.42
            spts.append((sx + r * math.cos(a), sy + r * math.sin(a)))
        idraw.polygon(spts, fill=gold_hi, outline=gold_dk)
    # Central Beta diamond badge emblem in lower field
    idraw.polygon([(cx, 386), (cx + 52, 444), (cx, 502), (cx - 52, 444)], fill=gold_hi, outline=gold_dk)
    idraw.polygon([(cx, 400), (cx + 40, 444), (cx, 488), (cx - 40, 444)], fill=(20, 30, 52, 255))
    draw_centered_text(idraw, cx, 443, "ΒΘΠ", load_font(20, bold=True), gold_hi)
    im.paste(interior, (0, 0), mask)

    # Top crown crest wreath & motto scroll banner below
    draw_centered_text(d, cx, 118, "BETA THETA PI", load_font(44, bold=True), gold_hi)
    d.line([(cx - 195, 152), (cx + 195, 152)], fill=gold_mid, width=2)
    # Motto ribbon banner
    d.polygon([(cx - 320, 588), (cx + 320, 588), (cx + 298, 646), (cx - 298, 646)], fill=(26, 44, 78, 255), outline=gold_hi)
    d.rectangle([cx - 284, 595, cx + 284, 639], outline=gold_mid, width=2)
    draw_centered_text(d, cx, 617, "BETA MU CHAPTER  •  PURDUE  •  1903", load_font(23, bold=True), cream)
    draw_centered_text(d, cx, 678, "150 LITTLETON STREET  —  EST. 1927", load_font(18, italic=True), gold_mid)

    out = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.028, seed=12)
    save_rgba(out, "BT_Art_BetaMuCrest.png")

# 2. HISTORIC 1927 SEPIA CHAPTER COMPOSITE (Archival Museum Photography Style)
def make_composite_sepia():
    im = Image.new("RGBA", (W, H), (44, 34, 26, 255))
    d = ImageDraw.Draw(im)
    # Warm aged linen museum mat
    d.rectangle([28, 26, W - 28, H - 26], fill=(224, 214, 194, 255), outline=(140, 118, 86, 255), width=4)
    d.rectangle([48, 44, W - 48, H - 44], fill=(42, 34, 28, 255), outline=(176, 148, 96, 255), width=3)
    d.rectangle([58, 54, W - 58, H - 54], outline=(128, 106, 72, 255), width=1)

    draw_centered_text(d, W // 2, 92, "BETA THETA PI  •  BETA MU CHAPTER", load_font(30, bold=True), (228, 206, 164, 255))
    draw_centered_text(d, W // 2, 128, "PURDUE UNIVERSITY  —  CLASS OF 1927–1928", load_font(18, italic=True), (192, 170, 134, 255))
    d.line([(210, 148), (W - 210, 148)], fill=(166, 138, 92, 255), width=2)

    rng = np.random.default_rng(1927)
    rows, cols = 4, 7
    names = ["H. MILLER", "W. HARPER", "R. BENNETT", "J. COLLINS", "E. FOSTER", "C. MARSHALL", "D. WRIGHT",
             "F. PALMER", "G. ADAMS", "A. CARTER", "T. BROOKS", "M. REYNOLDS", "L. HOWARD", "P. STEWART",
             "K. WARREN", "S. PORTER", "B. WALKER", "N. GRAHAM", "R. BARNES", "J. WALLACE", "W. HAYES",
             "H. RUSSELL", "C. GIBSON", "E. ELLIS", "D. STEVENS", "F. JORDAN", "A. HAMILTON", "G. FISHER"]
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            cx = 128 + c * 128
            cy = 216 + r * 124
            rx, ry = 40, 48
            # Sepia vignette oval backdrop
            d.ellipse([cx - rx - 3, cy - ry - 3, cx + rx + 3, cy + ry + 3], fill=(182, 158, 118, 255))
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(92, 76, 58, 255))
            # Soft portrait silhouette inside oval
            pmask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(pmask).ellipse([cx - rx + 2, cy - ry + 2, cx + rx - 2, cy + ry - 2], fill=255)
            pbuf = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            pd = ImageDraw.Draw(pbuf)
            bg_v = int(88 + rng.integers(-14, 18))
            pd.rectangle([cx - rx, cy - ry, cx + rx, cy + ry], fill=(bg_v + 18, bg_v + 6, bg_v - 10, 255))
            # Vintage 1920s suit jacket, collar & tie
            suit_v = int(34 + rng.integers(-8, 14))
            pd.ellipse([cx - 34, cy + 14, cx + 34, cy + 68], fill=(suit_v + 10, suit_v + 4, suit_v, 255))
            pd.polygon([(cx - 10, cy + 14), (cx + 10, cy + 14), (cx, cy + 44)], fill=(224, 212, 188, 255))
            pd.polygon([(cx - 3, cy + 20), (cx + 3, cy + 20), (cx + 4, cy + 42), (cx - 4, cy + 42)], fill=(54, 42, 34, 255))
            # Neck & shaded sepia face
            skin = int(172 + rng.integers(-18, 18))
            pd.rectangle([cx - 6, cy + 6, cx + 6, cy + 20], fill=(skin - 24, skin - 40, skin - 58, 255))
            pd.ellipse([cx - 14, cy - 22, cx + 14, cy + 12], fill=(skin, skin - 18, skin - 38, 255))
            # Hair part variation
            hv = int(42 + rng.integers(0, 38))
            pd.pieslice([cx - 15, cy - 24, cx + 15, cy + 2], 185, 355, fill=(hv + 14, hv + 6, hv, 255))
            # Subtle eye/brow shadow marks for photographic realism at gallery distance
            pd.ellipse([cx - 7, cy - 8, cx - 3, cy - 5], fill=(64, 50, 38, 255))
            pd.ellipse([cx + 3, cy - 8, cx + 7, cy - 5], fill=(64, 50, 38, 255))
            pd.line([(cx - 4, cy + 3), (cx + 4, cy + 3)], fill=(102, 78, 60, 255), width=1)
            pbuf = pbuf.filter(ImageFilter.GaussianBlur(radius=1.8))
            im.paste(pbuf, (0, 0), pmask)
            # Nameplate caption
            draw_centered_text(d, cx, cy + ry + 11, names[idx % len(names)], load_font(10), (206, 188, 156, 255))

    arr = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.025, seed=27)
    save_rgba(arr, "BT_Art_Composite1927.png")

# 3. MODERN COLOR CHAPTER COMPOSITE (2025-2026 Navy & Gold)
def make_composite_modern():
    im = Image.new("RGBA", (W, H), (24, 34, 54, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 26, W - 28, H - 26], fill=(242, 240, 234, 255), outline=(196, 166, 98, 255), width=4)
    d.rectangle([48, 44, W - 48, H - 44], fill=(22, 36, 62, 255), outline=(210, 178, 96, 255), width=3)

    draw_centered_text(d, W // 2, 88, "BETA THETA PI  •  PURDUE UNIVERSITY", load_font(30, bold=True), (232, 202, 122, 255))
    draw_centered_text(d, W // 2, 124, "BETA MU CHAPTER  —  2025–2026", load_font(20), (222, 228, 238, 255))
    d.line([(230, 146), (W - 230, 146)], fill=(198, 166, 92, 255), width=2)

    rng = np.random.default_rng(2026)
    ties = [(142, 34, 46), (34, 82, 148), (186, 146, 52), (44, 98, 66), (92, 42, 82)]
    skins = [(222, 184, 152), (206, 164, 130), (176, 132, 98), (232, 198, 168), (142, 98, 70)]
    hairs = [(36, 26, 20), (88, 62, 38), (146, 114, 68), (28, 24, 24), (112, 62, 34)]
    for r in range(3):
        for c in range(6):
            cx = 152 + c * 144
            cy = 232 + r * 165
            pw, ph = 46, 58
            d.rectangle([cx - pw - 3, cy - ph - 3, cx + pw + 3, cy + ph + 3], fill=(208, 180, 108, 255))
            d.rectangle([cx - pw, cy - ph, cx + pw, cy + ph], fill=(56, 74, 104, 255))
            # Soft studio backdrop gradient
            pbuf = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            pd = ImageDraw.Draw(pbuf)
            pmask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(pmask).rectangle([cx - pw, cy - ph, cx + pw, cy + ph], fill=255)
            pd.ellipse([cx - 38, cy + 16, cx + 38, cy + 80], fill=(24, 30, 44, 255))
            pd.polygon([(cx - 12, cy + 16), (cx + 12, cy + 16), (cx, cy + 52)], fill=(238, 240, 244, 255))
            tc = ties[(r * 6 + c) % len(ties)]
            pd.polygon([(cx - 3, cy + 24), (cx + 3, cy + 24), (cx + 5, cy + 50), (cx - 5, cy + 50)], fill=(*tc, 255))
            sk = skins[(r * 5 + c * 3) % len(skins)]
            pd.rectangle([cx - 7, cy + 8, cx + 7, cy + 22], fill=(sk[0] - 18, sk[1] - 18, sk[2] - 18, 255))
            pd.ellipse([cx - 16, cy - 26, cx + 16, cy + 14], fill=(*sk, 255))
            hr = hairs[(r * 4 + c * 5) % len(hairs)]
            pd.pieslice([cx - 17, cy - 28, cx + 17, cy + 2], 185, 355, fill=(*hr, 255))
            pd.ellipse([cx - 8, cy - 9, cx - 4, cy - 6], fill=(42, 34, 30, 255))
            pd.ellipse([cx + 4, cy - 9, cx + 8, cy - 6], fill=(42, 34, 30, 255))
            pd.line([(cx - 5, cy + 4), (cx + 5, cy + 4)], fill=(138, 86, 76, 255), width=2)
            pbuf = pbuf.filter(ImageFilter.GaussianBlur(radius=1.5))
            im.paste(pbuf, (0, 0), pmask)
            d.rectangle([cx - 34, cy + ph + 8, cx + 34, cy + ph + 15], fill=(196, 174, 120, 255))

    arr = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.018, seed=2026)
    save_rgba(arr, "BT_Art_Composite2026.png")

# 4. FRAMED COLLEGIATE GREEK LETTERS & MOTTO TYPOGRAPHY PLAQUE
def make_greek_letters():
    arr = np.ones((H, W, 4), dtype=np.float32)
    n = fbm_2d(H, W, octaves=5, base_scale=5.0, seed=44)
    arr[:, :, 0] = 0.90 + 0.05 * (n - 0.5)
    arr[:, :, 1] = 0.87 + 0.05 * (n - 0.5)
    arr[:, :, 2] = 0.80 + 0.06 * (n - 0.5)
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)

    navy = (24, 42, 74, 255)
    gold = (176, 136, 52, 255)
    rose = (164, 78, 92, 255)
    d.rectangle([42, 38, W - 42, H - 38], outline=navy, width=5)
    d.rectangle([56, 52, W - 56, H - 52], outline=gold, width=2)
    d.rectangle([64, 60, W - 64, H - 60], outline=navy, width=1)

    draw_centered_text(d, W // 2, 138, "FOUNDED AT MIAMI UNIVERSITY  •  AUGUST 8, 1839", load_font(20), navy)
    d.line([(210, 174), (W - 210, 174)], fill=gold, width=2)

    # Large refined Greek letters
    draw_centered_text(d, W // 2, 336, "Β Θ Π", load_font(172, bold=True), navy)
    # Three delicate rose-and-gold stars
    for sx in (W // 2 - 90, W // 2, W // 2 + 90):
        spts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = 16 if k % 2 == 0 else 7
            spts.append((sx + r * math.cos(a), 472 + r * math.sin(a)))
        d.polygon(spts, fill=gold)

    draw_centered_text(d, W // 2, 542, "MEN OF PRINCIPLE", load_font(42, bold=True), rose)
    d.line([(260, 586), (W - 260, 586)], fill=gold, width=2)
    draw_centered_text(d, W // 2, 628, "BETA MU CHAPTER  •  PURDUE UNIVERSITY  •  EST. 1903", load_font(22, italic=True), navy)

    out = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.025, seed=45)
    save_rgba(out, "BT_Art_GreekLetters.png")

# 5. IMPRESSIONIST WABASH RIVER VALLEY AUTUMN OIL LANDSCAPE (True fBm atmospheric brushwork)
def make_wabash_oil():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, 1.0 - yy / H  # v=0 bottom, v=1 top
    n1 = fbm_2d(H, W, octaves=6, base_scale=4.0, seed=101)
    n2 = fbm_2d(H, W, octaves=5, base_scale=12.0, seed=202)
    brush = fbm_2d(H, W, octaves=4, base_scale=32.0, seed=303)

    img = np.ones((H, W, 4), dtype=np.float32)
    # Golden-hour Indiana sky with soft volumetric clouds
    sky_t = np.clip((v - 0.44) / 0.56, 0.0, 1.0)
    cld = np.clip((n1 - 0.44) * 2.4 + 0.3 * (n2 - 0.5), 0.0, 1.0) * (1.0 - 0.35 * sky_t)
    img[:, :, 0] = 0.86 - 0.42 * sky_t + 0.14 * cld
    img[:, :, 1] = 0.78 - 0.24 * sky_t + 0.12 * cld
    img[:, :, 2] = 0.68 + 0.10 * sky_t + 0.09 * cld

    # Distant misty Wabash bluff (atmospheric blue-violet perspective)
    h_far = 0.50 + 0.07 * np.sin(u * 3.8 + 0.4) + 0.04 * (n1[H // 2, :] - 0.5)
    m_far = v < h_far
    img[m_far, 0] = 0.44 + 0.06 * n2[m_far]
    img[m_far, 1] = 0.48 + 0.06 * n2[m_far]
    img[m_far, 2] = 0.58 + 0.06 * n2[m_far]

    # Midground rolling autumn oak/maple tree line (rich ochre, burnt sienna, olive, crimson foliage!)
    h_mid = 0.42 + 0.055 * np.sin(u * 5.2 + 1.9) + 0.03 * np.cos(u * 13.0) + 0.035 * (n2[int(H * 0.55), :] - 0.5)
    m_mid = v < h_mid
    canopy = np.clip(n2 * 0.65 + brush * 0.35, 0.0, 1.0)
    shade = 0.55 + 0.45 * np.clip((v - 0.26) / 0.18, 0.0, 1.0)
    img[m_mid, 0] = (0.28 + 0.44 * canopy[m_mid]) * shade[m_mid]
    img[m_mid, 1] = (0.24 + 0.28 * (1.0 - np.abs(canopy[m_mid] - 0.55) * 1.8)) * shade[m_mid]
    img[m_mid, 2] = (0.11 + 0.08 * (1.0 - canopy[m_mid])) * shade[m_mid]

    # Winding reflective Wabash River with golden-sky reflections & painterly horizontal brushstrokes
    riv_top = 0.30 + 0.020 * np.sin(u * 4.2 + 0.4)
    riv_bot = 0.14 + 0.030 * np.sin(u * 3.8 + 1.4)
    m_riv = (v < riv_top) & (v > riv_bot)
    shimmer = (fbm_2d(H, W, octaves=4, base_scale=18.0, seed=404) - 0.5) * 0.12
    glint = np.exp(-((u - 0.56) * 3.4) ** 2) * 0.30
    img[m_riv, 0] = 0.34 + glint[m_riv] + shimmer[m_riv]
    img[m_riv, 1] = 0.42 + glint[m_riv] * 0.85 + shimmer[m_riv]
    img[m_riv, 2] = 0.52 + glint[m_riv] * 0.42 + shimmer[m_riv]

    # Foreground shadowed riverbank & tall golden autumn grasses
    m_fg = v <= riv_bot
    fg_t = np.clip(v / 0.16, 0.0, 1.0)
    img[m_fg, 0] = 0.18 + 0.16 * brush[m_fg] + 0.08 * fg_t[m_fg]
    img[m_fg, 1] = 0.21 + 0.14 * brush[m_fg] + 0.08 * fg_t[m_fg]
    img[m_fg, 2] = 0.10 + 0.05 * brush[m_fg]

    # Atmospheric golden mist along river & horizon for refined tonalist landscape feel
    mist = np.exp(-((v - 0.34) * 5.2) ** 2) * (0.16 + 0.10 * n1)
    img[:, :, 0] = np.clip(img[:, :, 0] + mist * 0.95, 0, 1)
    img[:, :, 1] = np.clip(img[:, :, 1] + mist * 0.88, 0, 1)
    img[:, :, 2] = np.clip(img[:, :, 2] + mist * 0.72, 0, 1)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA")
    im = im.filter(ImageFilter.GaussianBlur(radius=1.2))
    out = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.042, seed=105)
    save_rgba(out, "BT_Art_WabashOil.png")

# 6. ARCHITECTURAL SEPIA INK-AND-WASH ETCHING OF 150 LITTLETON STREET (Museum Print, ZERO Clipart!)
def make_tudor_etching():
    # Warm cotton rag etching paper
    n = fbm_2d(H, W, octaves=5, base_scale=6.0, seed=66)
    arr = np.ones((H, W, 4), dtype=np.float32)
    arr[:, :, 0] = 0.93 + 0.04 * (n - 0.5)
    arr[:, :, 1] = 0.90 + 0.04 * (n - 0.5)
    arr[:, :, 2] = 0.83 + 0.05 * (n - 0.5)
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)

    ink = (54, 42, 34, 255)
    ink_lt = (118, 102, 86, 255)
    wash_sky = (212, 206, 194, 255)
    wash_brick = (198, 166, 144, 255)
    wash_slate = (138, 134, 128, 255)
    wash_lawn = (196, 198, 174, 255)

    # Plate impression border
    d.rectangle([48, 42, W - 48, H - 42], outline=ink_lt, width=2)
    d.rectangle([72, 66, W - 72, H - 118], fill=wash_sky, outline=ink, width=2)
    # Soft engraved sky horizontal hatching
    for y in range(74, 340, 8):
        d.line([(76, y), (W - 76, y)], fill=(196, 188, 174, 120), width=1)
    # Lawn & walkway wash
    d.rectangle([74, 540, W - 74, H - 120], fill=wash_lawn)
    d.polygon([(580, 540), (655, 540), (725, H - 120), (545, H - 120)], fill=(224, 214, 196, 255), outline=ink_lt)

    # Architectural Tudor elevation drawing: North Wing + Central Steep Gable + Limestone Bay + South Entry Wing
    # Main wings walls
    d.rectangle([140, 310, 885, 540], fill=wash_brick, outline=ink, width=2)
    # Main slate roof behind wings
    d.polygon([(125, 310), (175, 222), (850, 222), (900, 310)], fill=wash_slate, outline=ink, width=2)
    # Hatching lines on slate roof
    for y in range(230, 308, 7):
        d.line([(160, y), (865, y)], fill=(102, 98, 92, 200), width=1)
    # Dormers
    for dx in (215, 310, 695, 810):
        d.polygon([(dx - 24, 282), (dx, 246), (dx + 24, 282)], fill=(226, 218, 202, 255), outline=ink)
        d.rectangle([dx - 16, 282, dx + 16, 308], fill=(234, 228, 214, 255), outline=ink)
        d.rectangle([dx - 10, 286, dx + 10, 304], fill=(92, 84, 78, 255), outline=ink)
    # Chimneys
    for cx in (365, 760):
        d.rectangle([cx - 18, 174, cx + 18, 260], fill=wash_brick, outline=ink, width=2)
        d.rectangle([cx - 22, 170, cx + 22, 180], fill=(230, 222, 206, 255), outline=ink)

    # Projecting Central Steep Tudor Gable
    d.rectangle([382, 306, 518, 542], fill=(208, 174, 150, 255), outline=ink, width=2)
    d.polygon([(374, 306), (450, 142), (526, 306)], fill=(208, 174, 150, 255), outline=ink, width=3)
    d.line([(374, 306), (450, 142), (526, 306)], fill=(236, 228, 212, 255), width=5)
    d.line([(374, 306), (450, 142), (526, 306)], fill=ink, width=2)
    # Arched attic gable window
    d.pieslice([432, 222, 468, 258], 180, 360, fill=(84, 76, 70, 255), outline=ink)
    d.rectangle([432, 240, 468, 284], fill=(84, 76, 70, 255), outline=ink)

    # Pale Indiana Limestone 3-Story Stacked Arched Bay
    d.rectangle([518, 294, 594, 542], fill=(234, 226, 210, 255), outline=ink, width=2)
    d.rectangle([512, 284, 600, 296], fill=(238, 232, 218, 255), outline=ink, width=2)
    for wy in (322, 396, 470):
        d.pieslice([536, wy, 576, wy + 34], 180, 360, fill=(76, 70, 66, 255), outline=ink)
        d.rectangle([536, wy + 17, 576, wy + 58], fill=(76, 70, 66, 255), outline=ink)
        d.line([(556, wy + 17), (556, wy + 58)], fill=(234, 226, 210, 255), width=2)
        d.line([(536, wy + 36), (576, wy + 36)], fill=(234, 226, 210, 255), width=2)

    # Arched Stone Entry Portal
    d.pieslice([614, 460, 676, 514], 180, 360, fill=(232, 224, 208, 255), outline=ink, width=2)
    d.rectangle([614, 487, 676, 542], fill=(232, 224, 208, 255), outline=ink, width=2)
    d.pieslice([624, 470, 666, 508], 180, 360, fill=(78, 70, 64, 255), outline=ink)
    d.rectangle([624, 489, 666, 542], fill=(96, 72, 54, 255), outline=ink)
    d.rectangle([608, 434, 682, 456], fill=(234, 226, 210, 255), outline=ink)

    # Belt courses & multi-pane windows across wings
    for y in (384, 456):
        d.line([(140, y), (885, y)], fill=(236, 228, 212, 255), width=4)
        d.line([(140, y + 3), (885, y + 3)], fill=ink_lt, width=1)
    win_xs = [178, 242, 315, 412, 484, 718, 782, 844]
    for wx in win_xs:
        for wy in (326, 398, 470):
            d.rectangle([wx - 15, wy, wx + 15, wy + 44], fill=(82, 74, 68, 255), outline=(232, 226, 214, 255), width=2)
            d.line([(wx, wy), (wx, wy + 44)], fill=(232, 226, 214, 255), width=1)
            d.line([(wx - 15, wy + 22), (wx + 15, wy + 22)], fill=(232, 226, 214, 255), width=1)
            d.rectangle([wx - 18, wy - 4, wx + 18, wy], fill=(232, 224, 208, 255), outline=ink_lt)
            d.rectangle([wx - 18, wy + 44, wx + 18, wy + 48], fill=(232, 224, 208, 255), outline=ink_lt)

    # Fine engraving title plate below drawing
    draw_centered_text(d, W // 2, H - 86, "BETA THETA PI CHAPTER HOUSE  •  150 LITTLETON STREET", load_font(22, bold=True), ink)
    draw_centered_text(d, W // 2, H - 58, "WEST LAFAYETTE, INDIANA  —  ERECTED MCMXXVII", load_font(15, italic=True), ink_lt)

    out = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.022, seed=67)
    save_rgba(out, "BT_Art_TudorEtching.png")

# 7. VINTAGE ARCHITECTURAL ENGRAVING OF PURDUE BELL TOWER & MEMORIAL MALL
def make_purdue_belltower():
    n = fbm_2d(H, W, octaves=5, base_scale=6.0, seed=707)
    arr = np.ones((H, W, 4), dtype=np.float32)
    arr[:, :, 0] = 0.93 + 0.04 * (n - 0.5)
    arr[:, :, 1] = 0.90 + 0.04 * (n - 0.5)
    arr[:, :, 2] = 0.84 + 0.05 * (n - 0.5)
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)

    navy = (32, 46, 72, 255)
    ink_lt = (114, 122, 134, 255)
    d.rectangle([48, 42, W - 48, H - 42], outline=ink_lt, width=2)
    d.rectangle([72, 66, W - 72, H - 118], fill=(218, 224, 232, 255), outline=navy, width=2)
    for y in range(74, 480, 9):
        d.line([(76, y), (W - 76, y)], fill=(192, 202, 216, 130), width=1)
    # Campus plaza & perspective radiating walkways
    d.rectangle([74, 520, W - 74, H - 120], fill=(208, 212, 202, 255))
    d.polygon([(410, 520), (614, 520), (820, H - 120), (204, H - 120)], fill=(232, 228, 218, 255), outline=navy)
    for px in range(280, 760, 60):
        d.line([(W // 2, 520), (px, H - 120)], fill=(184, 180, 170, 180), width=1)
    # Flanking classic campus arcade buildings (left & right perspective)
    d.rectangle([96, 390, 320, 520], fill=(198, 172, 156, 255), outline=navy, width=2)
    d.polygon([(90, 390), (130, 342), (310, 342), (326, 390)], fill=(142, 148, 156, 255), outline=navy, width=2)
    d.rectangle([704, 390, 928, 520], fill=(198, 172, 156, 255), outline=navy, width=2)
    d.polygon([(698, 390), (714, 342), (894, 342), (934, 390)], fill=(142, 148, 156, 255), outline=navy, width=2)
    for bx in (135, 185, 235, 285, 740, 790, 840, 890):
        for by in (410, 462):
            d.rectangle([bx - 12, by, bx + 12, by + 34], fill=(72, 82, 98, 255), outline=(236, 232, 224, 255), width=2)

    # Purdue Bell Tower architectural elevation in center
    cx = W // 2
    d.rectangle([cx - 46, 232, cx + 46, 520], fill=(188, 152, 134, 255), outline=navy, width=2)
    d.rectangle([cx - 56, 360, cx - 46, 520], fill=(172, 138, 122, 255), outline=navy, width=2)
    d.rectangle([cx + 46, 360, cx + 56, 520], fill=(172, 138, 122, 255), outline=navy, width=2)
    d.rectangle([cx - 52, 224, cx + 52, 238], fill=(238, 232, 220, 255), outline=navy, width=2)
    d.rectangle([cx - 52, 326, cx + 52, 338], fill=(238, 232, 220, 255), outline=navy, width=2)
    # Open arched belfry openings
    for bx in (cx - 24, cx, cx + 24):
        d.pieslice([bx - 9, 248, bx + 9, 266], 180, 360, fill=(246, 236, 198, 255), outline=navy)
        d.rectangle([bx - 9, 257, bx + 9, 322], fill=(246, 236, 198, 255), outline=navy)
    # Clock dial
    d.ellipse([cx - 24, 356, cx + 24, 404], fill=(246, 242, 230, 255), outline=navy, width=2)
    d.line([(cx, 380), (cx, 362)], fill=navy, width=2)
    d.line([(cx, 380), (cx + 14, 380)], fill=navy, width=2)
    # Tall copper/slate spire + cross-hatching
    d.polygon([(cx - 48, 224), (cx, 96), (cx + 48, 224)], fill=(124, 134, 144, 255), outline=navy, width=2)
    d.line([(cx, 74), (cx, 100)], fill=navy, width=3)

    draw_centered_text(d, W // 2, H - 86, "PURDUE UNIVERSITY  •  CENTENNIAL BELL TOWER", load_font(22, bold=True), navy)
    draw_centered_text(d, W // 2, H - 58, "WEST LAFAYETTE, INDIANA  —  ARCHITECTURAL PLATE II", load_font(15, italic=True), ink_lt)

    out = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.022, seed=709)
    save_rgba(out, "BT_Art_PurdueBellTower.png")

# 8. VINTAGE BOTANICAL PLATE — ROSA CENTIFOLIA (BETA PINK ROSE) ON AGED VELLUM
def make_botanical_plate():
    n = fbm_2d(H, W, octaves=5, base_scale=5.0, seed=88)
    arr = np.ones((H, W, 4), dtype=np.float32)
    arr[:, :, 0] = 0.94 + 0.04 * (n - 0.5)
    arr[:, :, 1] = 0.91 + 0.04 * (n - 0.5)
    arr[:, :, 2] = 0.84 + 0.05 * (n - 0.5)
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)

    border_col = (128, 114, 92, 255)
    d.rectangle([48, 42, W - 48, H - 42], outline=border_col, width=2)
    d.rectangle([58, 52, W - 58, H - 52], outline=(172, 158, 134, 255), width=1)

    # Graceful curving botanical stem + secondary shoots
    stem_pts = [(495, 620), (505, 520), (520, 420), (508, 315), (512, 240)]
    d.line(stem_pts, fill=(76, 108, 62, 255), width=7)
    d.line([(506, 485), (390, 420), (345, 365)], fill=(82, 114, 66, 255), width=5)
    d.line([(515, 440), (635, 380), (685, 330)], fill=(82, 114, 66, 255), width=5)
    d.line([(512, 365), (415, 290)], fill=(82, 114, 66, 255), width=4)
    d.line([(502, 540), (460, 528)], fill=(76, 108, 62, 255), width=4)
    d.line([(506, 522), (558, 508)], fill=(76, 108, 62, 255), width=4)

    # Detailed serrated botanical leaves with central midribs & veins
    def draw_leaf(x0, y0, ang, length, wid, col):
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        pts = [
            (x0, y0),
            (x0 + ca * length * 0.32 + nx * wid * 0.85, y0 + sa * length * 0.32 + ny * wid * 0.85),
            (x0 + ca * length * 0.72 + nx * wid * 0.75, y0 + sa * length * 0.72 + ny * wid * 0.75),
            (x0 + ca * length, y0 + sa * length),
            (x0 + ca * length * 0.72 - nx * wid * 0.75, y0 + sa * length * 0.72 - ny * wid * 0.75),
            (x0 + ca * length * 0.32 - nx * wid * 0.85, y0 + sa * length * 0.32 - ny * wid * 0.85),
        ]
        d.polygon(pts, fill=col, outline=(48, 72, 42, 255))
        d.line([(x0, y0), (x0 + ca * length * 0.92, y0 + sa * length * 0.92)], fill=(116, 148, 92, 255), width=2)

    for lx, ly, ang, ll, lw, col in (
        (430, 442, -2.6, 110, 34, (74, 112, 64, 255)),
        (390, 420, -1.9, 92, 28, (88, 126, 74, 255)),
        (590, 405, -0.5, 112, 34, (70, 106, 60, 255)),
        (632, 382, -1.1, 88, 26, (86, 124, 72, 255)),
        (465, 530, -2.8, 95, 28, (68, 102, 58, 255)),
        (555, 510, -0.3, 98, 30, (78, 116, 68, 255)),
    ):
        draw_leaf(lx, ly, ang, ll, lw, col)

    # Multi-layered shaded botanical rose blooms (outer pale blush petals -> deep rose core!)
    def draw_rose(rx, ry, rad, palette):
        for layer, (n_pet, r_sc, col_fill, col_edge) in enumerate(palette):
            for k in range(n_pet):
                a = 2 * math.pi * k / n_pet + layer * 0.45
                px = rx + math.cos(a) * rad * r_sc * 0.45
                py = ry + math.sin(a) * rad * r_sc * 0.45
                pr = rad * r_sc * 0.56
                d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col_fill, outline=col_edge, width=2)

    pink_pal = [
        (7, 1.00, (226, 152, 166, 255), (176, 98, 114, 255)),
        (6, 0.72, (214, 122, 140, 255), (160, 76, 96, 255)),
        (5, 0.46, (194, 92, 114, 255), (140, 58, 76, 255)),
        (4, 0.24, (172, 68, 90, 255), (122, 46, 64, 255)),
    ]
    blue_pal = [
        (6, 0.92, (148, 178, 212, 255), (86, 114, 152, 255)),
        (5, 0.62, (116, 150, 194, 255), (68, 96, 136, 255)),
        (4, 0.34, (86, 122, 172, 255), (52, 78, 116, 255)),
    ]
    draw_rose(512, 224, 92, pink_pal)
    draw_rose(342, 344, 58, pink_pal)
    draw_rose(686, 318, 56, blue_pal)
    draw_rose(408, 276, 46, blue_pal)

    draw_centered_text(d, W // 2, 668, "Rosa centifolia  —  The Beta Rose", load_font(26, italic=True), (72, 60, 50, 255))
    draw_centered_text(d, W // 2, 702, "TABULA IV  •  BETA MU HERBARIUM  •  PURDUE", load_font(14), (122, 108, 92, 255))

    out = add_canvas_grain(np.asarray(im, dtype=np.float32) / 255.0, strength=0.022, seed=89)
    save_rgba(out, "BT_Art_BotanicalPlate.png")

if __name__ == "__main__":
    make_crest()
    make_composite_sepia()
    make_composite_modern()
    make_greek_letters()
    make_wabash_oil()
    make_tudor_etching()
    make_purdue_belltower()
    make_botanical_plate()
    print("All 8 fine-art textures generated cleanly.")
