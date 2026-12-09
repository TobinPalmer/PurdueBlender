"""Generate all tileable & mural PNG textures for WALC (packed into modular/buildings/walc.blend).

python3 audit/walc/second_pass/make_brick_textures.py

Textures produced in audit/walc/second_pass/textures/:
- walc_brick_running.png       : Deep variegated Purdue russet/red-brown running-bond brick + recessed warm-tan mortar
- walc_brick_basketweave.png   : 45-degree 3-brick basketweave spandrel panels in matching deep Purdue brick
- walc_limestone_ashlar.png    : Honed Indiana limestone with subtle block variation & crisp ashlar joints
- walc_roof_tile.png           : Rich warm burnt terracotta interlocking clay roof tiles with course shadows
- walc_boilerhouse_mural.png   : Historic Purdue Heating & Power Plant sepia archival mural (turner_002.jpg)
- walc_reading_room_mural.png  : Classical historical landscape painting for Grand Reading Room north wall (bsa_N103.jpg)
- walc_carpet_commons.png      : Commercial linear gray plank carpet with teal & chartreuse accent tiles (turner_003.jpg)
- walc_carpet_reading.png      : Warm heather-charcoal linear commercial carpet for Reading Room / stacks (bsa_N103.jpg)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")

# Calibrated deep Purdue brick palette (sRGB) so under Cycles AgX + daylight sky it reads rich reddish-brown, never pastel pink
MORTAR = np.array([144, 130, 114], dtype=np.float32)
MORTAR_EDGE = np.array([92, 80, 68], dtype=np.float32)
BRICKS = [
    (118, 44, 34),
    (106, 39, 30),
    (128, 52, 38),
    (92, 38, 34),
    (76, 35, 33),
    (112, 50, 37),
    (134, 58, 42),
    (84, 42, 36),
]
WEIGHTS = [0.20, 0.17, 0.14, 0.14, 0.08, 0.11, 0.09, 0.07]
BL, BH, MJ = 0.2032, 0.0677, 0.0078  # narrower recessed joint so brick color dominates at distance


def palette(h):
    r = (h * 2654435761) & 0xFFFFFFFF
    u = (r % 10000) / 10000.0
    acc = 0.0
    chosen = BRICKS[0]
    for c, w in zip(BRICKS, WEIGHTS):
        acc += w
        if u <= acc:
            chosen = c
            break
    j = 0.90 + 0.20 * (((r >> 13) % 1000) / 1000.0)
    return tuple(min(255, max(0, int(v * j))) for v in chosen)


def smooth_noise(shape, seed, scale=6.0):
    rng = np.random.default_rng(seed)
    base = rng.normal(0, scale, shape).astype(np.float32)
    return base


def running(px=1024):
    tw, th = 10 * BL, 30 * BH  # 2.032 x 2.031 m tile
    ys, xs = np.mgrid[0:px, 0:px]
    X = xs / px * tw
    Y = (px - 1 - ys) / px * th
    row = np.floor(Y / BH).astype(int)
    off = (row % 2) * BL / 2.0
    col = np.floor((X + off) / BL).astype(int) % 10
    fx = ((X + off) % BL) / BL
    fy = (Y % BH) / BH
    mx = MJ / BL
    my = MJ / BH
    mort = (fx < mx) | (fy < my)
    # Recessed shadow edge immediately above/beside mortar joint for realistic masonry depth
    edge = (~mort) & ((fx < mx * 1.65) | (fy < my * 1.65) | (fy > 1.0 - my * 0.55))
    img = np.zeros((px, px, 3), dtype=np.float32)
    ids = (row % 30) * 131 + col * 7919 + 17
    for i in np.unique(ids):
        img[ids == i] = palette(int(i))
    # Subtle kiln streak along brick length
    rng = np.random.default_rng(11)
    streak = rng.normal(0, 4.0, (px, px, 1)).astype(np.float32)
    img += smooth_noise(img.shape, 1, 5.5) + streak
    img[edge] = img[edge] * 0.72 + MORTAR_EDGE * 0.28
    img[mort] = MORTAR + smooth_noise((int(mort.sum()), 3), 3, 5.0)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def basketweave(px=1024, periods=6):
    c = BL
    tile = periods * c * math.sqrt(2)
    ys, xs = np.mgrid[0:px, 0:px]
    X = xs / px * tile
    Y = (px - 1 - ys) / px * tile
    u = (X + Y) / math.sqrt(2)
    v = (Y - X) / math.sqrt(2)
    i = np.floor(u / c).astype(int)
    j = np.floor(v / c).astype(int)
    fu, fv = u / c - i, v / c - j
    horiz = ((i + j) % 2) == 0
    a = np.where(horiz, fv, fu)
    b = np.where(horiz, fu, fv)
    k = np.floor(a * 3).astype(int)
    ja = (a * 3) % 1.0
    mj_a = MJ / (c / 3.0)
    mj_b = MJ / c
    mort = (ja < mj_a) | (b < mj_b)
    edge = (~mort) & ((ja < mj_a * 1.6) | (b < mj_b * 1.6))
    s, d = (i + j) % (2 * periods), (i - j) % (2 * periods)
    ids = s * 1009 + d * 37 + k * 5 + 3
    img = np.zeros((px, px, 3), dtype=np.float32)
    for q in np.unique(ids):
        img[ids == q] = palette(int(q) * 31 + 7)
    img += smooth_noise(img.shape, 2, 5.5)
    img[edge] = img[edge] * 0.72 + MORTAR_EDGE * 0.28
    img[mort] = MORTAR + smooth_noise((int(mort.sum()), 3), 4, 5.0)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), tile


def limestone_ashlar(px=1024):
    """Honed Indiana limestone blocks: 1.2 m x 0.6 m ashlar courses on a 4.8 m x 4.8 m tile."""
    ys, xs = np.mgrid[0:px, 0:px]
    rows = 8
    cols = 4
    ry = ys / px * rows
    row = np.floor(ry).astype(int)
    rx = xs / px * cols + (row % 2) * 0.5
    col = np.floor(rx).astype(int) % cols
    fy = ry % 1.0
    fx = rx % 1.0
    joint = (fy < 0.014) | (fx < 0.008)
    chamfer = (~joint) & ((fy < 0.028) | (fy > 0.985) | (fx < 0.016))
    base = np.array([204, 193, 174], dtype=np.float32)
    img = np.zeros((px, px, 3), dtype=np.float32)
    ids = row * 37 + col * 11 + 5
    for i in np.unique(ids):
        r = (int(i) * 2654435761) & 0xFFFFFFFF
        tone = 0.94 + 0.11 * ((r % 1000) / 1000.0)
        warm = ((r >> 10) % 100 - 50) / 50.0 * 4.0
        img[ids == i] = base * tone + np.array([warm, warm * 0.5, -warm * 0.4])
    # Fine sedimentary bedding lines + micro grain
    rng = np.random.default_rng(21)
    grain = rng.normal(0, 3.2, (px, px, 1)).astype(np.float32)
    bed = np.sin(ys / px * 2 * math.pi * 42.0 + rng.normal(0, 0.3, (px, px)))[:, :, None] * 2.0
    img += grain + bed
    img[chamfer] *= 0.94
    img[joint] = np.array([142, 132, 117], dtype=np.float32)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def roof_tile(px=1024):
    """Warm burnt terracotta interlocking clay roof tiles (purdue_2017_day.jpg + aerial_world_imagery.png)."""
    ys, xs = np.mgrid[0:px, 0:px]
    # 12 tiles across (0.30m each = 3.6m tile), 10 courses high (0.36m each = 3.6m tile)
    nx, ny = 12, 10
    u = xs / px * nx
    v = ys / px * ny
    col = np.floor(u).astype(int) % nx
    row = np.floor(v).astype(int) % ny
    fu = u % 1.0
    fv = v % 1.0
    # Curved Spanish/French barrel-flute profile across each tile
    flute = 0.5 + 0.5 * np.cos((fu - 0.5) * 2.0 * math.pi)
    # Overlap shadow at bottom of each course
    course_shadow = np.where(fv < 0.14, 0.52 + 0.48 * (fv / 0.14), 1.0)
    rib_shadow = np.where((fu < 0.08) | (fu > 0.92), 0.76, 1.0)
    palette_roof = [
        (148, 56, 36),
        (136, 50, 32),
        (156, 62, 40),
        (126, 46, 30),
        (142, 54, 35),
        (118, 44, 29),
    ]
    img = np.zeros((px, px, 3), dtype=np.float32)
    ids = row * 53 + col * 19 + 7
    for i in np.unique(ids):
        c = palette_roof[int(i) % len(palette_roof)]
        r = (int(i) * 2654435761) & 0xFFFFFFFF
        j = 0.92 + 0.16 * ((r % 1000) / 1000.0)
        img[ids == i] = np.array(c, dtype=np.float32) * j
    shade = (0.82 + 0.24 * flute) * course_shadow * rib_shadow
    img = img * shade[:, :, None] + smooth_noise(img.shape, 33, 3.5)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def boilerhouse_mural(w=1024, h=1024):
    """Archival sepia architectural mural of the historic Purdue Heating & Power Plant interior (turner_002.jpg)."""
    yy, xx = np.mgrid[0:h, 0:w]
    u = xx / w
    v = yy / h

    # Base sepia tonal gradient: sunlit industrial hall on left, deeper boiler bays on right
    shaft1 = 0.24 * np.exp(-((u - 0.14 - v * 0.25) ** 2) / 0.018)
    shaft2 = 0.16 * np.exp(-((u - 0.34 - v * 0.18) ** 2) / 0.014)
    lum = 0.54 - 0.28 * u - 0.10 * v + (shaft1 + shaft2) * np.clip(1.1 - v * 0.6, 0.25, 1.0)
    floor_y = 0.78 - 0.05 * u
    floor_mask = v > floor_y
    floor_sheen = 0.48 + 0.26 * np.exp(-((u - 0.24) ** 2) / 0.07) - 0.18 * (v - floor_y) / 0.25
    lum = np.where(floor_mask, floor_sheen, lum)
    lum = np.clip(lum, 0.08, 0.94)

    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[:, :, 0] = lum * 232
    arr[:, :, 1] = lum * 214
    arr[:, :, 2] = lum * 188
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(im, "RGBA")

    # Left brick turbine-hall wall with tall arched industrial multi-pane windows
    draw.polygon([(0, 0), (int(w * 0.34), int(h * 0.28)), (int(w * 0.34), int(h * 0.76)), (0, int(h * 0.80))],
                 fill=(118, 102, 86, 175))
    for k in range(5):
        f = k / 5.0
        x0 = int(w * (0.02 + f * 0.29))
        x1 = int(w * (0.02 + (f + 0.14) * 0.29))
        yt = int(h * (0.06 + f * 0.25))
        yb = int(h * (0.74 - f * 0.04))
        rad = max(4, (x1 - x0) // 2)
        draw.rectangle([x0, yt + rad, x1, yb], fill=(238, 226, 206, 215), outline=(64, 54, 44, 230), width=3)
        draw.pieslice([x0, yt, x1, yt + 2 * rad], 180, 360, fill=(238, 226, 206, 215), outline=(64, 54, 44, 230))
        for j in range(1, 6):
            ym = yt + rad + int((yb - yt - rad) * j / 6.0)
            draw.line([(x0, ym), (x1, ym)], fill=(72, 60, 48, 195), width=2)
        xm = (x0 + x1) // 2
        draw.line([(xm, yt + 2), (xm, yb)], fill=(72, 60, 48, 195), width=2)

    # Overhead steel crane girder & roof trusses (clean, architectural, non-overlapping)
    draw.polygon([(int(w * 0.32), int(h * 0.28)), (w, 0), (w, int(h * 0.12)), (int(w * 0.32), int(h * 0.34))],
                 fill=(66, 56, 46, 220))
    for k in range(6):
        t = k / 5.0
        xa = int(w * (0.36 + t * 0.58))
        ya_top = int(h * (0.28 - t * 0.25))
        ya_bot = int(h * (0.34 - t * 0.22))
        draw.line([(xa, ya_top), (xa, ya_bot)], fill=(44, 36, 28, 225), width=4)
        if k < 5:
            xb = int(w * (0.36 + (t + 0.19) * 0.58))
            yb_top = int(h * (0.28 - (t + 0.19) * 0.25))
            draw.line([(xa, ya_bot), (xb, yb_top)], fill=(48, 40, 32, 210), width=3)

    # Row of monumental riveted boiler bays, coal hoppers, and vertical steam pipes on the right
    for idx in range(5):
        t = idx / 4.0
        xl = int(w * (0.35 + t * 0.52))
        xr = int(w * (0.46 + t * 0.54))
        yt = int(h * (0.32 - t * 0.22))
        yb = int(h * (0.74 + t * 0.18))
        sh = int(102 - t * 44)
        # Main masonry/steel boiler casing
        draw.rectangle([xl, yt, xr, yb], fill=(sh + 14, sh + 6, max(16, sh - 4), 240), outline=(38, 32, 26, 230), width=2)
        # Sunlit left bevel face catching factory window daylight
        bw = max(8, int(22 * (0.4 + t)))
        draw.rectangle([xl, yt, xl + bw, yb], fill=(sh + 52, sh + 42, sh + 30, 215))
        # Upper coal bunker chute / hopper
        draw.polygon([(xl + 6, max(0, yt - 95)), (xr - 6, max(0, yt - 95)), (xr - 18, yt + 10), (xl + 18, yt + 10)],
                     fill=(sh + 26, sh + 18, sh + 10, 230), outline=(42, 34, 28, 220))
        # Arched firebox / furnace doors at lower tier
        ymid = yt + int((yb - yt) * 0.62)
        draw.rectangle([xl + bw + 8, ymid, xr - 10, yb - 12], fill=(sh - 16, sh - 18, max(10, sh - 22), 235),
                       outline=(sh + 40, sh + 32, sh + 24, 190), width=2)
        # Cylindrical vertical steam riser pipe + circular pressure gauge
        px = xl + bw + int((xr - xl - bw) * 0.45)
        pw = max(6, int(14 * (0.45 + t)))
        draw.rectangle([px, yt - 25, px + pw, ymid + 10], fill=(sh + 18, sh + 12, sh + 4, 240))
        draw.rectangle([px + 2, yt - 25, px + max(3, pw // 3), ymid + 10], fill=(sh + 76, sh + 66, sh + 52, 210))
        gr = max(5, int(10 * (0.5 + t)))
        draw.ellipse([px - gr, ymid - 2 * gr, px + gr, ymid], fill=(214, 198, 174, 225), outline=(44, 36, 28, 230), width=2)
        # Steel catwalk platform with horizontal safety rails
        yc = yt + int((yb - yt) * 0.36)
        draw.rectangle([xl - 12, yc, xr + 4, yc + 8], fill=(38, 32, 26, 240))
        draw.line([(xl - 12, yc - 22), (xr + 4, yc - 22)], fill=(48, 40, 32, 220), width=2)
        draw.line([(xl - 12, yc - 11), (xr + 4, yc - 11)], fill=(48, 40, 32, 200), width=2)

    # Subtle concrete floor joints & reflected daylight pool
    draw.line([(0, int(h * 0.78)), (int(w * 0.36), int(h * 0.75))], fill=(72, 62, 52, 170), width=3)
    for k in range(1, 5):
        yf = int(h * (0.79 + k * 0.048))
        draw.line([(0, yf), (w, yf)], fill=(96, 84, 70, 95), width=2)

    im = im.convert("RGB").filter(ImageFilter.GaussianBlur(radius=0.8))
    arr = np.array(im, dtype=np.float32)
    n = np.clip(0.5 + (arr / 255.0 - 0.5) * 1.15, 0.04, 0.96)
    arr = n * 255.0 + smooth_noise(arr.shape, 99, 6.0)
    vig = 1.0 - 0.14 * ((u - 0.5) ** 2 + (v - 0.5) ** 2) * 2.4
    arr *= vig[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def reading_room_mural(w=1024, h=640):
    """Painterly classical Indiana landscape/historical oil mural for the Grand Reading Room north wall (bsa_N103.jpg)."""
    yy, xx = np.mgrid[0:h, 0:w]
    u = xx / w
    v = yy / h

    def fbm(seed, freqs):
        rng = np.random.default_rng(seed)
        acc = np.zeros((h, w), dtype=np.float32)
        for fx, fy, amp in freqs:
            p1, p2 = rng.uniform(0, 6.28, 2)
            acc += amp * np.sin(u * fx + v * fy + p1) * np.cos(u * fy * 0.8 - v * fx * 0.6 + p2)
        return acc

    sky_n = fbm(71, [(5, 3, 0.42), (11, 8, 0.25), (23, 17, 0.14), (47, 35, 0.07)])
    glow = np.exp(-((u - 0.50) ** 2 / 0.18 + (v - 0.36) ** 2 / 0.12))
    arr = np.zeros((h, w, 3), dtype=np.float32)
    # Golden-amber classical sky with dramatic cumulus clouds
    arr[:, :, 0] = 172 + 52 * glow + 26 * sky_n - 20 * v
    arr[:, :, 1] = 152 + 44 * glow + 22 * sky_n - 26 * v
    arr[:, :, 2] = 108 + 26 * glow + 16 * sky_n - 24 * v

    # Distant blue-sage hills, wooded ridge, and sunlit meadow foreground
    h_far = 0.54 + 0.04 * np.sin(u * 5.0 + 0.4) + 0.02 * np.cos(u * 12.0) + 0.015 * sky_n
    h_mid = 0.64 - 0.07 * np.exp(-((u - 0.50) ** 2) / 0.09) + 0.025 * np.sin(u * 9.0 + 1.1) + 0.014 * sky_n
    h_fore = 0.77 + 0.03 * np.sin(u * 7.5 - 0.5) + 0.012 * sky_n

    fol = fbm(72, [(18, 14, 0.4), (37, 29, 0.28), (73, 59, 0.18), (131, 107, 0.10)])
    m_far = v > h_far
    m_mid = v > h_mid
    m_fore = v > h_fore

    arr[m_far, 0] = 96 + 22 * fol[m_far] + 18 * glow[m_far]
    arr[m_far, 1] = 102 + 20 * fol[m_far] + 16 * glow[m_far]
    arr[m_far, 2] = 74 + 14 * fol[m_far]

    arr[m_mid, 0] = 74 + 28 * fol[m_mid] + 30 * glow[m_mid]
    arr[m_mid, 1] = 68 + 24 * fol[m_mid] + 22 * glow[m_mid]
    arr[m_mid, 2] = 44 + 14 * fol[m_mid]

    arr[m_fore, 0] = 56 + 22 * fol[m_fore] + 24 * np.exp(-((u[m_fore] - 0.50) ** 2) / 0.12)
    arr[m_fore, 1] = 48 + 18 * fol[m_fore] + 16 * np.exp(-((u[m_fore] - 0.50) ** 2) / 0.12)
    arr[m_fore, 2] = 32 + 10 * fol[m_fore]

    # Silhouette woodland groves left/right + central historic crest with classical banner & sunlit haze
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(77)
    # Soft atmospheric sunlit mist rising from central ridge
    for _ in range(70):
        sx = int(rng.normal(w * 0.50, w * 0.13))
        sy = int(rng.normal(h * 0.54, h * 0.07))
        rx = int(rng.integers(28, 70))
        ry = int(rng.integers(14, 34))
        draw.ellipse([sx - rx, sy - ry, sx + rx, sy + ry], fill=(224, 206, 162, 26))

    # Painterly woodland canopies along left & right edges + central figure silhouettes (small fine dabs)
    for cx_f, spread, count in [(0.12, 0.10, 90), (0.88, 0.10, 90), (0.50, 0.16, 180)]:
        for _ in range(count):
            px = int(rng.normal(w * cx_f, w * spread))
            py = int(rng.normal(h * 0.67, h * 0.07))
            if py < h * 0.44 or py > h * 0.88:
                continue
            rx = int(rng.integers(6, 18))
            ry = int(rng.integers(10, 26))
            pal = [(54, 44, 30, 120), (74, 58, 38, 115), (96, 74, 46, 105), (62, 68, 44, 120), (118, 56, 40, 100)]
            draw.ellipse([px - rx, py - ry, px + rx, py + ry], fill=pal[int(rng.integers(0, len(pal)))])

    # Subtle historic standard/flag rising at center crest (matches composition of bsa_N103.jpg)
    draw.line([(int(w * 0.51), int(h * 0.72)), (int(w * 0.55), int(h * 0.30))], fill=(46, 34, 24, 195), width=3)
    draw.polygon([(int(w * 0.55), int(h * 0.31)), (int(w * 0.63), int(h * 0.36)),
                  (int(w * 0.60), int(h * 0.43)), (int(w * 0.535), int(h * 0.40))], fill=(138, 56, 42, 175))
    draw.polygon([(int(w * 0.55), int(h * 0.31)), (int(w * 0.585), int(h * 0.33)),
                  (int(w * 0.578), int(h * 0.375)), (int(w * 0.542), int(h * 0.365))], fill=(54, 68, 92, 180))

    im = im.convert("RGB").filter(ImageFilter.GaussianBlur(radius=2.2))
    arr = np.array(im, dtype=np.float32)
    canvas = (np.sin(xx * 1.5) + np.sin(yy * 1.5)) * 1.8
    vig = 1.0 - 0.18 * ((u - 0.5) ** 2 + (v - 0.5) ** 2) * 2.4
    arr = (arr + canvas[:, :, None] + smooth_noise(arr.shape, 78, 3.2)) * vig[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def carpet_commons(px=1024):
    """Linear commercial plank carpet with cool heather-gray stripes & scattered teal / lime-yellow accent planks (turner_003.jpg)."""
    rng = np.random.default_rng(42)
    ys, xs = np.mgrid[0:px, 0:px]
    # 16 strips along Y, 6 planks along X on a 4.0m x 4.0m tile
    nx, ny = 6, 24
    col = np.floor(xs / px * nx).astype(int)
    row = np.floor(ys / px * ny).astype(int)
    # Fine woven linear yarn striations along X
    yarn = rng.normal(0, 7.0, (px, px // 4)).astype(np.float32)
    yarn = np.repeat(yarn, 4, axis=1)
    fine = rng.normal(0, 5.5, (px, px)).astype(np.float32)

    img = np.zeros((px, px, 3), dtype=np.float32)
    # Base heather gray linear stripes
    for r_i in range(ny):
        for c_i in range(nx):
            mask = (row == r_i) & (col == c_i)
            h = ((r_i * 73 + c_i * 31 + 11) * 2654435761) & 0xFFFFFFFF
            u = (h % 1000) / 1000.0
            if u < 0.055:
                # Teal accent plank (turner_003.jpg)
                base = np.array([34, 134, 138], dtype=np.float32)
            elif u < 0.095:
                # Chartreuse / lime-yellow accent plank (turner_003.jpg)
                base = np.array([176, 186, 52], dtype=np.float32)
            else:
                # Subtle variegated commercial gray plank
                g = 108 + (h % 56)
                base = np.array([g, g + 1, g + 3], dtype=np.float32)
            img[mask] = base
    img += (yarn + fine)[:, :, None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def carpet_reading(px=1024):
    """Warm heather-charcoal linear carpet for Grand Reading Room, stacks & walkways (bsa_N103.jpg, bsa_N106.jpg)."""
    rng = np.random.default_rng(55)
    ys, xs = np.mgrid[0:px, 0:px]
    nx, ny = 8, 28
    col = np.floor(xs / px * nx).astype(int)
    row = np.floor(ys / px * ny).astype(int)
    yarn = np.repeat(rng.normal(0, 6.0, (px // 4, px)).astype(np.float32), 4, axis=0)
    fine = rng.normal(0, 4.5, (px, px)).astype(np.float32)
    img = np.zeros((px, px, 3), dtype=np.float32)
    for r_i in range(ny):
        for c_i in range(nx):
            mask = (row == r_i) & (col == c_i)
            h = ((r_i * 59 + c_i * 19 + 3) * 2654435761) & 0xFFFFFFFF
            g = 96 + (h % 34)
            img[mask] = np.array([g + 4, g + 1, g - 4], dtype=np.float32)
    img += (yarn + fine)[:, :, None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def book_spines(px=1024):
    """Multi-shelf library bookcase texture with varied hardcover book spines, title bands, and dark shelf recesses."""
    rng = np.random.default_rng(2026)
    img = np.full((px, px, 3), [34, 24, 18], dtype=np.float32)  # dark walnut recessed interior
    im = Image.fromarray(img.astype(np.uint8))
    draw = ImageDraw.Draw(im)

    n_shelves = 6
    shelf_h = px // n_shelves
    board_h = 14
    palette_books = [
        (118, 36, 32), (88, 28, 28), (34, 52, 86), (28, 44, 68),
        (36, 74, 52), (46, 86, 60), (146, 108, 48), (168, 134, 68),
        (188, 174, 146), (162, 148, 124), (58, 56, 60), (82, 74, 68),
        (128, 62, 34), (96, 52, 74), (48, 88, 102), (140, 48, 44),
    ]

    for s in range(n_shelves):
        y_bot = (s + 1) * shelf_h - board_h
        y_top_cav = s * shelf_h
        # Cast shadow immediately under upper shelf board
        draw.rectangle([0, y_top_cav, px, y_top_cav + 18], fill=(22, 16, 12))
        x = 0
        while x < px:
            if rng.random() < 0.06:
                # Small realistic empty gap on shelf
                x += int(rng.integers(14, 42))
                continue
            bw = int(rng.integers(11, 30))
            bh = int(rng.integers(int((shelf_h - board_h) * 0.62), int((shelf_h - board_h) * 0.90)))
            x1 = min(px, x + bw)
            y0 = y_bot - bh
            base = palette_books[int(rng.integers(0, len(palette_books)))]
            j = 0.88 + 0.24 * rng.random()
            col = tuple(min(255, max(16, int(c * j))) for c in base)
            hi = tuple(min(255, int(c * 1.18)) for c in col)
            sh = tuple(max(8, int(c * 0.65)) for c in col)
            draw.rectangle([x, y0, x1 - 1, y_bot - 1], fill=col)
            # Spine edge rounding highlight & dark gap between adjacent books
            draw.line([(x + 1, y0), (x + 1, y_bot - 1)], fill=hi, width=2)
            draw.line([(x1 - 1, y0), (x1 - 1, y_bot - 1)], fill=sh, width=1)
            # Subtle gold/cream spine label & title bands
            if rng.random() < 0.72:
                ty = y0 + int(bh * rng.uniform(0.16, 0.35))
                lcol = (214, 194, 138) if sum(col) < 340 else (48, 38, 30)
                draw.rectangle([x + 3, ty, max(x + 4, x1 - 4), ty + int(rng.integers(3, 8))], fill=lcol)
            if rng.random() < 0.55:
                cy = y_bot - int(bh * 0.16)
                draw.rectangle([x + 3, cy, max(x + 4, x1 - 4), cy + 10], fill=(226, 220, 204))
            x = x1
        # Warm walnut wooden shelf board with top edge highlight & bottom shadow
        draw.rectangle([0, y_bot, px, y_bot + board_h], fill=(92, 54, 30))
        draw.line([(0, y_bot), (px, y_bot)], fill=(122, 74, 42), width=2)
        draw.line([(0, y_bot + board_h - 1), (px, y_bot + board_h - 1)], fill=(48, 28, 16), width=2)

    arr = np.array(im, dtype=np.float32) + smooth_noise((px, px, 3), 88, 3.5)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    running().save(os.path.join(OUT, "walc_brick_running.png"))
    im, tile = basketweave()
    im.save(os.path.join(OUT, "walc_brick_basketweave.png"))
    limestone_ashlar().save(os.path.join(OUT, "walc_limestone_ashlar.png"))
    roof_tile().save(os.path.join(OUT, "walc_roof_tile.png"))
    boilerhouse_mural().save(os.path.join(OUT, "walc_boilerhouse_mural.png"))
    reading_room_mural().save(os.path.join(OUT, "walc_reading_room_mural.png"))
    carpet_commons().save(os.path.join(OUT, "walc_carpet_commons.png"))
    carpet_reading().save(os.path.join(OUT, "walc_carpet_reading.png"))
    book_spines().save(os.path.join(OUT, "walc_book_spines.png"))
    print("All 9 WALC textures written; running tile 2.032 m, basketweave tile %.4f m" % tile)
