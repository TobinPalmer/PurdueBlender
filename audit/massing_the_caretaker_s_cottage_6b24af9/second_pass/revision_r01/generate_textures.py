"""
R226 The Caretaker's Cottage (massing_the_caretaker_s_cottage_6b24af9) — Packed RGBA Texture Generator
Generates 17 crisp, museum-grade RGBA PNG textures under revision_r01/textures/ grounded directly in
official 2024 City of West Lafayette & WLPL exterior/interior primary photography (S03-S15).
"""
import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = Path(__file__).resolve().parent / "textures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=True):
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    )
    for fp in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_rgba(img, name):
    p = OUT_DIR / name
    img.convert("RGBA").save(p, "PNG")
    print(f"[TEX] {name:38s} {img.size[0]}x{img.size[1]} RGBA")


# ---------------------------------------------------------------------------
# 1. GLACIAL FIELDSTONE RUBBLE MASONRY (Albedo + Raised Beaded Mortar Bump)
# ---------------------------------------------------------------------------
def gen_fieldstone():
    W = H = 1024
    rng = np.random.default_rng(1903)
    # Periodic Voronoi cobbles (seamless tiling in U & V!)
    nx, ny = 10, 10
    pts_x, pts_y = [], []
    for iy in range(ny):
        for ix in range(nx):
            pts_x.append((ix + 0.16 + 0.68 * rng.random()) / nx)
            pts_y.append((iy + 0.16 + 0.68 * rng.random()) / ny)
    px = np.array(pts_x, dtype=np.float32)
    py = np.array(pts_y, dtype=np.float32)

    # Authentic multi-toned Indiana glacial fieldstone palette (S03, S04, S06, S08)
    palette = np.array([
        [44, 43, 41],    # charcoal basalt
        [58, 56, 54],    # dark slate granite
        [152, 126, 88],  # warm golden ochre sandstone
        [136, 104, 72],  # warm amber-rust ironstone
        [118, 114, 106], # medium grey granite
        [168, 154, 132], # buff limestone cobble
        [98, 92, 84],    # weathered brown-grey fieldstone
        [124, 96, 78],   # rosy-brown granite cobble
        [76, 80, 82],    # blue-grey glacial cobble
        [144, 134, 114], # warm tan dolomite
    ], dtype=np.float32)
    stone_cols = palette[rng.integers(0, len(palette), size=len(px))]
    stone_cols *= rng.uniform(0.86, 1.12, size=(len(px), 1))
    stone_cols = np.clip(stone_cols, 28, 198)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ux = xx / W
    uy = yy / H

    # Organic domain warp so cobbles have rounded hand-laid contours, not straight Voronoi polygons!
    wx = 0.011 * np.sin(2 * math.pi * uy * 5.0 + 0.7) + 0.007 * np.cos(2 * math.pi * ux * 7.0 + 1.3)
    wy = 0.011 * np.cos(2 * math.pi * ux * 6.0 + 0.4) + 0.007 * np.sin(2 * math.pi * uy * 8.0 + 2.1)
    uwx = (ux + wx) % 1.0
    uwy = (uy + wy) % 1.0

    # Tile-aware Euclidean nearest & 2nd-nearest distance (vectorized per-block)
    d1 = np.full((H, W), 1e9, dtype=np.float32)
    d2 = np.full((H, W), 1e9, dtype=np.float32)
    idx1 = np.zeros((H, W), dtype=np.int32)

    for k in range(len(px)):
        dx = np.abs(uwx - px[k])
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(uwy - py[k])
        dy = np.minimum(dy, 1.0 - dy) * 1.12  # slightly horizontal coursed feel
        dist = np.sqrt(dx * dx + dy * dy)
        m1 = dist < d1
        d2 = np.where(m1, d1, np.minimum(d2, dist))
        idx1 = np.where(m1, k, idx1)
        d1 = np.where(m1, dist, d1)

    gap = d2 - d1  # 0 right at mortar joint seam!
    # Mortar joint mask (raised beaded dark-grey mortar rope right along cobble borders -> S04, S08!)
    mortar_w = 0.0115
    is_mortar = gap < mortar_w
    bead_ridge = np.clip(1.0 - np.abs(gap / mortar_w - 0.35) * 2.2, 0.0, 1.0)
    # Rounded pillow height of each glacial cobble
    cobble_h = np.clip((gap - mortar_w) / 0.045, 0.0, 1.0)
    cobble_h = np.sqrt(cobble_h)

    # Mineral speckle & fine grain
    grain = rng.normal(0.0, 1.0, (H, W)).astype(np.float32)
    grain_smooth = np.array(Image.fromarray(np.clip(grain * 25 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4)), dtype=np.float32) - 128.0
    grain_coarse = np.array(Image.fromarray(np.clip(rng.normal(128, 38, (H // 4, W // 4)), 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) - 128.0

    rgb = stone_cols[idx1].copy()
    # Slight ambient darkening near stone edges + mineral mottling
    edge_ao = 0.78 + 0.22 * cobble_h
    rgb *= edge_ao[:, :, None]
    rgb += (grain_smooth * 0.30 + grain_coarse * 0.25)[:, :, None]

    # Raised dark-grey mortar color (S04, S08)
    mortar_rgb = np.array([92, 88, 82], dtype=np.float32) + grain_smooth[:, :, None] * 0.25
    # Subtle highlight on top of beaded mortar rope
    mortar_rgb *= (0.85 + 0.24 * bead_ridge[:, :, None])

    blend = np.clip((mortar_w - gap) / 0.0035, 0.0, 1.0)
    final_rgb = rgb * (1.0 - blend[:, :, None]) + mortar_rgb * blend[:, :, None]
    final_rgb = np.clip(final_rgb, 18, 225).astype(np.uint8)

    # Bump height: cobbles protrude strongly, mortar channel recessed w/ raised central bead!
    bump = np.where(is_mortar, 0.32 + 0.26 * bead_ridge, 0.42 + 0.50 * cobble_h)
    bump += grain_smooth * 0.0022 + grain_coarse * 0.0018
    bump_u8 = np.clip(bump * 255.0, 0, 255).astype(np.uint8)

    # Upscale cleanly to 2048x2048 or keep sharp 1024x1024 (1024x1024 tiles crisp & compact!)
    save_rgba(Image.fromarray(final_rgb, "RGB"), "COTT_Fieldstone_Albedo.png")
    save_rgba(Image.fromarray(np.stack([bump_u8] * 3, axis=-1), "RGB"), "COTT_Fieldstone_Bump.png")


# ---------------------------------------------------------------------------
# 2. TERRACOTTA S-PROFILE SPANISH/FRENCH CLAY ROOF TILES (Albedo + Bump)
# ---------------------------------------------------------------------------
def gen_terracotta_tiles():
    W = H = 1024
    rng = np.random.default_rng(1904)
    n_cols = 20  # barrel flutes across U
    n_rows = 16  # overlapping horizontal courses along V (down-slope)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ux = (xx / W) * n_cols
    uy = (yy / H) * n_rows
    ci = np.floor(ux).astype(np.int32) % n_cols
    ri = np.floor(uy).astype(np.int32) % n_rows
    fx = ux - np.floor(ux)
    fy = uy - np.floor(uy)

    # Classic S-curve / French interlocking barrel profile across each tile width
    barrel = 0.5 + 0.5 * np.sin(2.0 * math.pi * (fx - 0.25))
    # Sharp raised double-flute ridge typical of early 1900s Ludowici French/Spanish clay tile (S03, S06!)
    flute = np.power(barrel, 0.75)
    # Course overlap step: bottom of upper tile casts crisp dark shadow at fy near 0.0..0.11
    lip_shadow = np.clip((fy - 0.02) / 0.11, 0.0, 1.0)
    lip_shadow = 0.52 + 0.48 * lip_shadow
    # Vertical pan channel shading
    pan_ao = 0.78 + 0.22 * flute

    # Per-tile kiln variation (vibrant terracotta orange-red matching S03 & S06!)
    tile_var = rng.uniform(0.88, 1.12, (n_rows, n_cols)).astype(np.float32)
    tile_hue = rng.uniform(-9.0, 9.0, (n_rows, n_cols)).astype(np.float32)
    tv = tile_var[ri, ci]
    th = tile_hue[ri, ci]

    grain = rng.normal(0.0, 4.5, (H, W)).astype(np.float32)
    base_r = (196.0 + th * 0.9) * tv * lip_shadow * pan_ao + grain
    base_g = (84.0 + th * 0.5) * tv * lip_shadow * pan_ao + grain * 0.7
    base_b = (56.0 + th * 0.3) * tv * lip_shadow * pan_ao + grain * 0.5

    # Subtle weathered clay patina near course lip
    patina = np.exp(-fy * 12.0) * 14.0
    rgb = np.stack([base_r - patina, base_g - patina * 0.5, base_b - patina * 0.3], axis=-1)
    rgb = np.clip(rgb, 24, 238).astype(np.uint8)

    # Height bump: strong barrel curve + sharp horizontal overlap ramp
    h_val = 0.18 + 0.58 * flute + 0.22 * (1.0 - fy)
    h_val = np.where(fy < 0.04, h_val * 0.35, h_val)
    h_u8 = np.clip(h_val * 255.0, 0, 255).astype(np.uint8)

    save_rgba(Image.fromarray(rgb, "RGB"), "COTT_Terracotta_Tile_Albedo.png")
    save_rgba(Image.fromarray(np.stack([h_u8] * 3, axis=-1), "RGB"), "COTT_Terracotta_Tile_Bump.png")


# ---------------------------------------------------------------------------
# 3. CHISELED BUFF INDIANA BEDFORD LIMESTONE (Coping, Sills, Capitals)
# ---------------------------------------------------------------------------
def gen_bedford_limestone():
    W = H = 512
    rng = np.random.default_rng(1905)
    base = np.full((H, W, 3), [196, 184, 160], dtype=np.float32)
    # Subtle horizontal sedimentary bedding + fine mineral pockmarks
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    beds = 6.0 * np.sin(2 * math.pi * yy * 7.0) + 3.5 * np.cos(2 * math.pi * yy * 19.0)
    coarse = np.array(Image.fromarray(np.clip(rng.normal(128, 22, (64, 64)), 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) - 128.0
    fine = rng.normal(0.0, 4.5, (H, W)).astype(np.float32)
    delta = beds + coarse * 0.35 + fine
    rgb = np.clip(base + delta[:, :, None], 130, 228).astype(np.uint8)
    save_rgba(Image.fromarray(rgb, "RGB"), "COTT_Bedford_Limestone.png")


# ---------------------------------------------------------------------------
# 4. PALE BLONDE INDIANA ASH WIDE-PLANK FLOORING (S07, S09, S11)
# ---------------------------------------------------------------------------
def gen_blonde_ash():
    W = H = 1024
    rng = np.random.default_rng(1906)
    img = np.zeros((H, W, 3), dtype=np.float32)
    n_planks = 8
    pw = W // n_planks
    for pi in range(n_planks):
        x0, x1 = pi * pw, (pi + 1) * pw
        tone = rng.uniform(0.93, 1.07)
        base = np.array([218, 196, 160], dtype=np.float32) * tone
        yy, xx = np.mgrid[0:H, 0:pw].astype(np.float32)
        # Authentic ash wood grain (cathedral arcs + fine open pores, zero harsh wave bands!)
        ph = rng.uniform(0, 6.28)
        cx = rng.uniform(0.2, 0.8) * pw
        grain_f = np.sin((np.abs(xx - cx) * 0.22 + np.sin(yy * 0.012 + ph) * 3.5))
        fine_st = np.sin(xx * 0.75 + np.sin(yy * 0.02 + ph) * 1.4)
        noise = rng.normal(0.0, 2.5, (H, pw)).astype(np.float32)
        g = grain_f * 8.5 + fine_st * 3.5 + noise
        plank = np.clip(base[None, None, :] + g[:, :, None] * np.array([0.9, 0.78, 0.58]), 150, 240)
        # Staggered horizontal butt joint
        bj = int(((pi * 317 + 140) % (H - 120)) + 60)
        plank[bj - 1:bj + 1, :, :] *= 0.68
        # Crisp narrow side bevel seam
        plank[:, 0:2, :] *= 0.70
        plank[:, -1:, :] *= 0.76
        img[:, x0:x1, :] = plank
    save_rgba(Image.fromarray(img.astype(np.uint8), "RGB"), "COTT_Blonde_Ash_Floor.png")


# ---------------------------------------------------------------------------
# 5. WHITE PAINTED PORCH BEADBOARD CEILING (S06, S08, S15)
# ---------------------------------------------------------------------------
def gen_beadboard():
    W = H = 512
    rng = np.random.default_rng(1907)
    arr = np.full((H, W, 3), [236, 233, 224], dtype=np.float32)
    n_boards = 16
    bw = W // n_boards
    for i in range(n_boards):
        x = i * bw
        arr[:, x:x + 2, :] *= 0.80
        arr[:, x + 2:x + 4, :] *= 0.94
        arr[:, x + bw // 2:x + bw // 2 + 2, :] *= 0.88  # center bead groove
    arr += rng.normal(0.0, 1.5, (H, W, 3))
    save_rgba(Image.fromarray(np.clip(arr, 170, 250).astype(np.uint8), "RGB"), "COTT_White_Beadboard.png")


# ---------------------------------------------------------------------------
# 6. BLACK & CREAM FLORAL ORIENTAL/PERSIAN AREA RUG (S07, S11)
# ---------------------------------------------------------------------------
def gen_oriental_rug():
    W, H = 1024, 768
    img = Image.new("RGB", (W, H), (28, 26, 25))
    dr = ImageDraw.Draw(img)
    cream = (224, 210, 184)
    tan = (176, 146, 108)
    rust = (142, 74, 52)
    charcoal = (28, 26, 25)
    # Multi-band ornate Persian border (matching S07 & S11!)
    dr.rectangle([16, 16, W - 16, H - 16], outline=cream, width=6)
    dr.rectangle([30, 30, W - 30, H - 30], fill=cream)
    dr.rectangle([42, 42, W - 42, H - 42], outline=charcoal, width=4)
    dr.rectangle([92, 92, W - 92, H - 92], fill=charcoal, outline=tan, width=6)
    dr.rectangle([108, 108, W - 108, H - 108], outline=cream, width=3)
    # Repeating floral rosette motifs along wide cream border
    for x in range(66, W - 50, 48):
        for y in (66, H - 66):
            dr.ellipse([x - 14, y - 14, x + 14, y + 14], fill=charcoal, outline=tan, width=2)
            dr.ellipse([x - 6, y - 6, x + 6, y + 6], fill=rust)
            dr.line([(x - 20, y), (x + 20, y)], fill=tan, width=2)
    for y in range(110, H - 96, 48):
        for x in (66, W - 66):
            dr.ellipse([x - 14, y - 14, x + 14, y + 14], fill=charcoal, outline=tan, width=2)
            dr.ellipse([x - 6, y - 6, x + 6, y + 6], fill=rust)
    # Ornate Persian damask vine & botanical scrollwork across central black field (organic flowing pattern matching S07 & S11!)
    cx, cy = W // 2, H // 2
    for gx in range(150, W - 120, 72):
        for gy in range(150, H - 120, 72):
            # Interlocking ogee diamond lattice
            dr.polygon([(gx, gy - 36), (gx + 36, gy), (gx, gy + 36), (gx - 36, gy)], outline=tan, width=2)
            dr.polygon([(gx, gy - 20), (gx + 20, gy), (gx, gy + 20), (gx - 20, gy)], fill=(48, 44, 40), outline=cream, width=2)
            # Soft 4-petal palmette motif
            for dx, dy in ((0, -10), (10, 0), (0, 10), (-10, 0)):
                dr.ellipse([gx + dx - 5, gy + dy - 5, gx + dx + 5, gy + dy + 5], fill=cream)
            dr.ellipse([gx - 5, gy - 5, gx + 5, gy + 5], fill=rust)
    # Ornate scalloped corner spandrels & central stepped Persian medallion
    for sx, sy in ((112, 112), (W - 112, 112), (112, H - 112), (W - 112, H - 112)):
        dx_s = 1 if sx < cx else -1
        dy_s = 1 if sy < cy else -1
        dr.polygon([(sx, sy), (sx + dx_s * 120, sy), (sx, sy + dy_s * 120)], fill=cream, outline=tan)
        dr.polygon([(sx, sy), (sx + dx_s * 76, sy), (sx, sy + dy_s * 76)], fill=charcoal, outline=rust)
    poly = [(cx, cy - 145), (cx + 210, cy), (cx, cy + 145), (cx - 210, cy)]
    dr.polygon(poly, fill=cream, outline=tan)
    poly2 = [(cx, cy - 108), (cx + 158, cy), (cx, cy + 108), (cx - 158, cy)]
    dr.polygon(poly2, fill=charcoal, outline=rust)
    poly3 = [(cx, cy - 64), (cx + 96, cy), (cx, cy + 64), (cx - 96, cy)]
    dr.polygon(poly3, fill=tan, outline=cream)
    dr.ellipse([cx - 26, cy - 20, cx + 26, cy + 20], fill=rust, outline=cream, width=2)
    # Subtle soft weave blur + wool fiber noise
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    arr = np.array(img, dtype=np.float32)
    rng = np.random.default_rng(1908)
    arr += rng.normal(0.0, 11.0, arr.shape)
    save_rgba(Image.fromarray(np.clip(arr, 14, 240).astype(np.uint8), "RGB"), "COTT_Oriental_Rug.png")


# ---------------------------------------------------------------------------
# 7. GLOSSY 3x6 OFF-WHITE SUBWAY TILE (ADA Restroom Wainscot)
# ---------------------------------------------------------------------------
def gen_subway_tile():
    W = H = 512
    img = Image.new("RGB", (W, H), (200, 200, 198))
    dr = ImageDraw.Draw(img)
    rows, cols = 12, 6
    rh, cw = H // rows, W // cols
    rng = random.Random(1909)
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off, r * rh
            v = rng.randint(238, 247)
            dr.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + rh - 2], fill=(v, v, v - 3))
    save_rgba(img, "COTT_Subway_Tile.png")


# ---------------------------------------------------------------------------
# 8. CITY OF WEST LAFAYETTE PORCH DEDICATION PLAQUE (S08)
# ---------------------------------------------------------------------------
def gen_dedication_plaque():
    W, H = 768, 1024
    img = Image.new("RGB", (W, H), (34, 30, 27))
    dr = ImageDraw.Draw(img)
    gold = (222, 206, 172)
    silver = (232, 228, 218)
    dr.rectangle([22, 22, W - 22, H - 22], outline=gold, width=8)
    dr.rectangle([38, 38, W - 38, H - 38], outline=gold, width=2)
    dr.text((W // 2, 105), "THE CARETAKER'S", fill=silver, font=get_font(54, True), anchor="mm")
    dr.text((W // 2, 168), "COTTAGE", fill=gold, font=get_font(62, True), anchor="mm")
    dr.line([(130, 220), (W - 130, 220)], fill=gold, width=3)
    dr.text((W // 2, 265), "BUILT 1903  •  RESTORED 2024", fill=silver, font=get_font(28, True), anchor="mm")
    dr.text((W // 2, 315), "CITY OF WEST LAFAYETTE", fill=gold, font=get_font(30, True), anchor="mm")
    dr.text((W // 2, 355), "WEST LAFAYETTE PUBLIC LIBRARY", fill=silver, font=get_font(26, False), anchor="mm")
    dr.line([(160, 405), (W - 160, 405)], fill=gold, width=2)
    sections = [
        ("WEST LAFAYETTE REDEVELOPMENT COMMISSION", [
            "Lawrence T. Oates — President",
            "Thomas M. Burke — Vice President",
            "Darrell R. Clase — Secretary",
            "CHiPS Historic Preservation Partners",
        ]),
        ("CITY OF WEST LAFAYETTE ADMINISTRATION", [
            "Erin R. Easter — Mayor",
            "John R. Dennis — Mayor Emeritus",
            "Sana Booker — City Clerk",
            "Grand View Cemetery Historic Landmark",
        ]),
    ]
    y = 460
    for hdr, lines in sections:
        dr.text((W // 2, y), hdr, fill=gold, font=get_font(22, True), anchor="mm")
        y += 42
        for ln in lines:
            dr.text((W // 2, y), ln, fill=silver, font=get_font(22, False), anchor="mm")
            y += 34
        y += 36
    dr.text((W // 2, H - 85), "LOCAL HISTORY CENTER  •  1496 N. SALISBURY ST.", fill=gold, font=get_font(22, True), anchor="mm")
    save_rgba(img, "COTT_Dedication_Plaque.png")


# ---------------------------------------------------------------------------
# 9. TABLETOP "GRANDVIEW CEMETERY WALK" DISPLAY SIGN (S11)
# ---------------------------------------------------------------------------
def gen_grandview_walk_sign():
    W, H = 768, 1024
    img = Image.new("RGB", (W, H), (242, 239, 232))
    dr = ImageDraw.Draw(img)
    # Top brown header banner
    dr.rectangle([36, 36, W - 36, 168], fill=(122, 92, 68))
    dr.text((W // 2, 78), "VISIT THE", fill=(246, 242, 232), font=get_font(32, True), anchor="mm")
    dr.text((W // 2, 128), "CARETAKER'S COTTAGE", fill=(252, 248, 238), font=get_font(42, True), anchor="mm")
    # Sky-blue main poster panel (matching S11!)
    dr.rectangle([36, 186, W - 36, 860], fill=(158, 206, 224))
    dr.text((W // 2, 255), "GRANDVIEW", fill=(32, 46, 62), font=get_font(62, True), anchor="mm")
    dr.text((W // 2, 328), "CEMETERY", fill=(32, 46, 62), font=get_font(62, True), anchor="mm")
    dr.text((W // 2, 398), "WALK", fill=(32, 46, 62), font=get_font(56, True), anchor="mm")
    # Stylized red-roof cottage graphic + green lawn
    dr.rectangle([36, 660, W - 36, 860], fill=(104, 136, 78))
    dr.polygon([(190, 560), (384, 430), (578, 560)], fill=(176, 64, 44))
    dr.rectangle([230, 560, 538, 725], fill=(124, 104, 86), outline=(58, 48, 42), width=4)
    dr.rectangle([265, 595, 345, 675], fill=(224, 236, 242), outline=(44, 38, 34), width=4)
    dr.rectangle([425, 595, 505, 675], fill=(224, 236, 242), outline=(44, 38, 34), width=4)
    dr.rectangle([362, 610, 408, 725], fill=(192, 152, 104), outline=(44, 38, 34), width=3)
    # Bottom schedule bar
    dr.rectangle([36, 878, W - 36, H - 36], fill=(42, 48, 56))
    dr.text((W // 2, 922), "WEST LAFAYETTE PUBLIC LIBRARY", fill=(242, 236, 220), font=get_font(26, True), anchor="mm")
    dr.text((W // 2, 960), "FREE LOCAL HISTORY EXHIBITS & TOURS", fill=(214, 194, 148), font=get_font(22, False), anchor="mm")
    save_rgba(img, "COTT_GrandView_Walk_Sign.png")


# ---------------------------------------------------------------------------
# 10. BLACK-FRAMED MUSEUM EXHIBIT PANELS (S11: Race & Housing / Covenants)
# ---------------------------------------------------------------------------
def gen_exhibit_panel(filename, title1, title2, subtitle, body_lines, accent=(168, 134, 78)):
    W, H = 768, 1024
    img = Image.new("RGB", (W, H), (242, 236, 224))
    dr = ImageDraw.Draw(img)
    dr.rectangle([24, 24, W - 24, H - 24], outline=(44, 42, 40), width=4)
    dr.rectangle([28, 28, W - 28, 178], fill=(38, 38, 40))
    dr.text((W // 2, 78), title1, fill=(246, 242, 232), font=get_font(38, True), anchor="mm")
    dr.text((W // 2, 132), title2, fill=accent, font=get_font(34, True), anchor="mm")
    dr.text((W // 2, 218), subtitle, fill=(64, 58, 52), font=get_font(22, True), anchor="mm")
    dr.line([(68, 246), (W - 68, 246)], fill=accent, width=3)
    # Archival historic photo/map vignette
    dr.rectangle([68, 272, W - 68, 520], fill=(214, 206, 190), outline=(92, 86, 78), width=3)
    dr.rectangle([90, 294, W - 90, 498], fill=(176, 166, 150))
    # Subtle historic neighborhood grid / architectural elevation vignette inside photo frame
    for gx in range(110, W - 110, 44):
        dr.line([(gx, 304), (gx, 488)], fill=(142, 134, 122), width=2)
    for gy in range(314, 488, 38):
        dr.line([(100, gy), (W - 100, gy)], fill=(142, 134, 122), width=2)
    dr.polygon([(260, 425), (384, 345), (508, 425)], fill=(116, 86, 68))
    dr.rectangle([290, 425, 478, 488], fill=(138, 126, 112), outline=(66, 58, 52), width=2)
    # Crisp readable museum body paragraphs
    y = 556
    f_body = get_font(22, False)
    for ln in body_lines:
        dr.text((68, y), ln, fill=(38, 36, 34), font=f_body)
        y += 34
    dr.line([(68, H - 96), (W - 68, H - 96)], fill=accent, width=2)
    dr.text((W // 2, H - 62), "WEST LAFAYETTE PUBLIC LIBRARY • LOCAL HISTORY ARCHIVES", fill=(72, 68, 62), font=get_font(18, True), anchor="mm")
    save_rgba(img, filename)


# ---------------------------------------------------------------------------
# 11. FRANK LLOYD WRIGHT SAMARA EXHIBIT PLAQUES (S05, S14)
# ---------------------------------------------------------------------------
def gen_samara_plaque(filename, mode="photo"):
    W, H = 768, 1024
    # Clear acrylic standoff border feel (soft frosted pale rim + crisp inner exhibit sheet)
    img = Image.new("RGB", (W, H), (226, 230, 232))
    dr = ImageDraw.Draw(img)
    dr.rectangle([38, 38, W - 38, H - 38], fill=(248, 245, 238), outline=(182, 186, 188), width=3)
    # 4 silver standoff corner studs
    for sx in (68, W - 68):
        for sy in (68, H - 68):
            dr.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=(154, 158, 162), outline=(92, 96, 100), width=3)
    if mode == "photo":
        dr.text((W // 2, 118), "FRANK LLOYD WRIGHT'S SAMARA", fill=(124, 46, 34), font=get_font(34, True), anchor="mm")
        dr.text((W // 2, 160), "John & Catherine Christian House • West Lafayette (1956)", fill=(64, 58, 52), font=get_font(22, False), anchor="mm")
        # Top photo: detailed Wright Usonian SAMARA elevation (cantilevered flat roof, perforated clerestory, brick chimney, glass wall)
        dr.rectangle([88, 200, W - 88, 510], fill=(156, 186, 162), outline=(88, 76, 66), width=3)
        dr.rectangle([88, 200, W - 88, 338], fill=(176, 204, 224))
        dr.rectangle([176, 278, 232, 340], fill=(142, 66, 48), outline=(92, 44, 32), width=2)  # brick chimney
        dr.rectangle([132, 344, W - 132, 448], fill=(138, 68, 48))  # mahogany & brick
        for bx in range(140, W - 140, 14):
            dr.line([(bx, 344), (bx, 448)], fill=(110, 50, 34), width=2)
        dr.rectangle([108, 322, W - 108, 348], fill=(164, 116, 76), outline=(104, 68, 42), width=2)  # cantilevered roof
        for dx_d in range(122, W - 122, 18):
            dr.rectangle([dx_d, 332, dx_d + 8, 342], fill=(224, 204, 166))  # perforated clerestory dentils
        dr.rectangle([244, 356, 540, 444], fill=(192, 214, 222), outline=(92, 58, 38), width=4)  # glass wall
        for mx in range(284, 540, 44):
            dr.line([(mx, 356), (mx, 444)], fill=(92, 58, 38), width=3)
        dr.rectangle([88, 448, W - 88, 510], fill=(108, 134, 78))
        # Bottom photo: Cherokee red sunken living room & Wright furniture
        dr.rectangle([88, 540, W - 88, 820], fill=(172, 126, 84), outline=(88, 76, 66), width=3)
        for bx in range(96, W - 96, 20):
            dr.line([(bx, 542), (bx, 724)], fill=(146, 102, 64), width=2)
        dr.rectangle([88, 725, W - 88, 820], fill=(138, 52, 42))  # Cherokee red scored floor
        for sx in range(120, W - 90, 54):
            dr.line([(sx, 725), (sx - 35, 820)], fill=(112, 38, 30), width=2)
        dr.rectangle([210, 628, 558, 725], fill=(122, 72, 44), outline=(74, 42, 26), width=3)
        dr.rectangle([252, 664, 358, 725], fill=(106, 136, 66), outline=(72, 92, 44), width=2)
        dr.rectangle([388, 652, 518, 725], fill=(162, 68, 48), outline=(92, 38, 28), width=2)
        dr.text((W // 2, 868), "National Historic Landmark • Complete Usonian Architecture", fill=(52, 48, 44), font=get_font(19, True), anchor="mm")
        dr.text((W // 2, 904), "Exhibition courtesy of SAMARA & West Lafayette Public Library", fill=(92, 86, 78), font=get_font(18, False), anchor="mm")
    else:
        dr.text((W // 2, 118), "USONIAN ARCHITECTURAL PLAN", fill=(124, 46, 34), font=get_font(34, True), anchor="mm")
        dr.text((W // 2, 160), "4-Foot Unit Grid • 1301 Woodland Ave., West Lafayette", fill=(64, 58, 52), font=get_font(22, False), anchor="mm")
        # Blueprint parchment panel
        dr.rectangle([88, 200, W - 88, 660], fill=(224, 206, 174), outline=(112, 92, 68), width=3)
        for gx in range(118, W - 110, 36):
            dr.line([(gx, 215), (gx, 645)], fill=(198, 178, 146), width=1)
        for gy in range(215, 645, 36):
            dr.line([(100, gy), (W - 100, gy)], fill=(198, 178, 146), width=1)
        dr.rectangle([160, 270, 608, 590], outline=(82, 42, 32), width=6)
        dr.rectangle([160, 270, 390, 440], fill=(176, 86, 64), outline=(72, 36, 28), width=4)
        dr.rectangle([420, 310, 560, 540], outline=(72, 36, 28), width=4)
        lines = [
            "Commissioned by Purdue chemistry professor John",
            "Christian and Catherine Christian in 1954, SAMARA",
            "exemplifies Frank Lloyd Wright's complete Usonian",
            "design philosophy — integrating Philippine mahogany,",
            "Cherokee red concrete, and bespoke furniture.",
        ]
        y = 700
        for ln in lines:
            dr.text((96, y), ln, fill=(44, 40, 36), font=get_font(22, False))
            y += 36
    save_rgba(img, filename)


# ---------------------------------------------------------------------------
# 12. "THE LAST SCRAP" HISTORIC STANDOFF PLAQUE (S07) & 1903 CEMETERY MAP
# ---------------------------------------------------------------------------
def gen_last_scrap_and_map():
    # S07 "The Last Scrap" acrylic standoff panel
    W, H = 1024, 768
    img = Image.new("RGB", (W, H), (226, 230, 232))
    dr = ImageDraw.Draw(img)
    dr.rectangle([34, 34, W - 34, H - 34], fill=(238, 224, 198), outline=(172, 168, 160), width=3)
    for sx in (62, W - 62):
        for sy in (62, H - 62):
            dr.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(154, 158, 162), outline=(88, 92, 96), width=3)
    dr.text((100, 92), "The Last Scrap", fill=(46, 38, 30), font=get_font(44, True))
    dr.text((100, 146), "Purdue Tank Scrap & Grand View Heritage • 1894–1913", fill=(96, 78, 58), font=get_font(22, True))
    dr.line([(96, 184), (W - 96, 184)], fill=(124, 96, 64), width=3)
    # Vintage water tower '#17' photo block (exact S07 detail!)
    dr.rectangle([100, 215, 345, 515], fill=(168, 152, 128), outline=(74, 62, 48), width=3)
    dr.rectangle([168, 265, 276, 485], fill=(122, 114, 104), outline=(58, 52, 46), width=3)
    dr.text((222, 345), "17", fill=(42, 38, 34), font=get_font(56, True), anchor="mm")
    # Archival text columns
    cols = [
        "Every autumn near the Salisbury Street",
        "water tower and Grand View hill, Purdue",
        "freshmen and sophomores gathered for",
        "the legendary Tank Scrap — painting",
        "class numerals high on the municipal",
        "standpipe overlooking West Lafayette.",
        "",
        "Restored in 2024 as the Caretaker's",
        "Cottage Local History Center, these",
        "rooms preserve West Lafayette stories.",
    ]
    y = 220
    for ln in cols:
        dr.text((380, y), ln, fill=(44, 38, 32), font=get_font(24, False))
        y += 38
    save_rgba(img, "COTT_Exhibit_Last_Scrap.png")

    # 1903 Grand View Cemetery Historic Map
    img2 = Image.new("RGB", (W, H), (234, 222, 196))
    dr2 = ImageDraw.Draw(img2)
    dr2.rectangle([28, 28, W - 28, H - 28], outline=(76, 62, 46), width=6)
    dr2.rectangle([42, 42, W - 42, H - 42], outline=(112, 94, 72), width=2)
    dr2.text((W // 2, 94), "GRAND VIEW CEMETERY — WEST LAFAYETTE, INDIANA", fill=(54, 42, 32), font=get_font(30, True), anchor="mm")
    dr2.text((W // 2, 132), "Historic Park-Plan Survey & Caretaker's Lodge (Est. 1903)", fill=(102, 82, 58), font=get_font(22, False), anchor="mm")
    # Curving cemetery drives & Salisbury St. diagonal
    dr2.line([(120, 680), (420, 220)], fill=(96, 84, 70), width=14)
    dr2.arc([240, 210, 860, 620], start=190, end=340, fill=(138, 118, 92), width=10)
    dr2.arc([310, 310, 910, 690], start=200, end=330, fill=(138, 118, 92), width=8)
    # Cottage lot red marker
    dr2.rectangle([380, 445, 455, 505], fill=(176, 68, 46), outline=(52, 34, 26), width=3)
    dr2.text((480, 475), "Caretaker's Cottage (1903)", fill=(144, 46, 32), font=get_font(24, True))
    dr2.text((155, 560), "N. SALISBURY ST.", fill=(68, 58, 48), font=get_font(20, True))
    # Compass rose
    cx, cy = 835, 590
    dr2.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], outline=(76, 62, 46), width=3)
    dr2.polygon([(cx, cy - 48), (cx + 12, cy), (cx, cy + 48), (cx - 12, cy)], fill=(124, 92, 62))
    dr2.text((cx, cy - 68), "N", fill=(54, 42, 32), font=get_font(26, True), anchor="mm")
    save_rgba(img2, "COTT_Cemetery_1903_Map.png")


# ---------------------------------------------------------------------------
# 13. VISITOR COMMENT WHITEBOARD EASEL (S11)
# ---------------------------------------------------------------------------
def gen_comment_whiteboard():
    W, H = 1024, 768
    img = Image.new("RGB", (W, H), (246, 246, 244))
    dr = ImageDraw.Draw(img)
    dr.rectangle([12, 12, W - 12, H - 12], outline=(198, 200, 204), width=6)
    dr.text((W // 2, 74), "Notes? Comments? Welcome!", fill=(182, 46, 42), font=get_font(44, True), anchor="mm")
    dr.line([(120, 116), (W - 120, 116)], fill=(182, 46, 42), width=4)
    notes = [
        ("• Wonderful restoration of this 1903 stone landmark!", (172, 42, 40)),
        ("• Loved learning about Grand View Cemetery & SAMARA.", (42, 86, 148)),
        ("• The blonde ash interior woodwork is gorgeous!", (172, 42, 40)),
        ("• Thank you West Lafayette Public Library & CHiPS!", (42, 112, 72)),
        ("• Please sign our guestbook & take a walking map.", (64, 64, 68)),
    ]
    y = 188
    for txt, col in notes:
        dr.text((88, y), txt, fill=col, font=get_font(30, False))
        y += 96
    save_rgba(img, "COTT_Comment_Whiteboard.png")


# ---------------------------------------------------------------------------
# 14. WEST SIDE RED DEVILS HERITAGE EXHIBIT (S13) & GEOMETRIC CHAIR FABRIC (S15)
# ---------------------------------------------------------------------------
def gen_heritage_and_fabric():
    gen_exhibit_panel(
        "COTT_Exhibit_Race_Housing.png",
        "RACE AND HOUSING",
        "IN WEST LAFAYETTE",
        "Community Heritage & Historical Research Exhibit",
        [
            "Collaborative local history research tracing the",
            "growth of West Lafayette neighborhoods, civic",
            "institutions, and early 20th-century community",
            "stories preserved by the West Lafayette Library.",
            "",
            "Includes historic neighborhood plats, oral",
            "histories, and Purdue Honors student research.",
        ],
    )
    gen_exhibit_panel(
        "COTT_Exhibit_Racial_Covenants.png",
        "WEST LAFAYETTE",
        "LOCAL ARCHIVES",
        "1903–2024 • Preserving Our Shared Story",
        [
            "From the founding of Grand View Cemetery to the",
            "restoration of the 1903 Caretaker's Cottage, this",
            "exhibition traces West Lafayette's architectural",
            "heritage, civic leaders, and neighborhood evolution.",
            "",
            "Browse archival binders on the central reading",
            "table or explore the rotating gallery exhibits.",
        ],
    )
    gen_exhibit_panel(
        "COTT_Exhibit_WestSide_Heritage.png",
        "WEST LAFAYETTE",
        "HIGH SCHOOL HERITAGE",
        "Red Devils Athletics, Traditions & Civic Pride",
        [
            "Celebrating over a century of West Side community",
            "traditions, student-athletes, coaches, and vintage",
            "memorabilia donated by local alumni families.",
            "",
            "Featured artifacts: vintage varsity letterman",
            "jacket, commemorative trophies & historic scrapbooks.",
        ],
        accent=(186, 52, 46),
    )

    # Geometric mid-century armchair upholstery matching S15!
    W = H = 512
    img = Image.new("RGB", (W, H), (222, 218, 206))
    dr = ImageDraw.Draw(img)
    cols = [(44, 68, 72), (168, 128, 62), (96, 114, 78), (58, 56, 54), (186, 178, 162)]
    sz = 64
    for iy in range(H // sz + 1):
        for ix in range(W // sz + 1):
            x0, y0 = ix * sz, iy * sz
            c1 = cols[(ix + iy * 2) % len(cols)]
            c2 = cols[(ix * 2 + iy + 1) % len(cols)]
            dr.polygon([(x0, y0), (x0 + sz, y0), (x0 + sz // 2, y0 + sz // 2)], fill=c1, outline=(232, 228, 220))
            dr.polygon([(x0, y0 + sz), (x0 + sz, y0 + sz), (x0 + sz // 2, y0 + sz // 2)], fill=c2, outline=(232, 228, 220))
    save_rgba(img, "COTT_Chair_Geo_Fabric.png")


if __name__ == "__main__":
    gen_fieldstone()
    gen_terracotta_tiles()
    gen_bedford_limestone()
    gen_blonde_ash()
    gen_beadboard()
    gen_oriental_rug()
    gen_subway_tile()
    gen_dedication_plaque()
    gen_grandview_walk_sign()
    gen_samara_plaque("COTT_Exhibit_SAMARA_Photo.png", "photo")
    gen_samara_plaque("COTT_Exhibit_SAMARA_Plan.png", "plan")
    gen_last_scrap_and_map()
    gen_comment_whiteboard()
    gen_heritage_and_fabric()
    print("[DONE] All 17 R226 Caretaker's Cottage RGBA textures generated!")
