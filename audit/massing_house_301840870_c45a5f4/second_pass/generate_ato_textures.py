"""Generate 18 packed 2x-supersampled TrueType RGBA textures for Rank 104: Alpha Tau Omega (314 N. Russell St., Maltese Manor)."""
from __future__ import annotations

import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
TEX_DIR = REPO / "audit/massing_house_301840870_c45a5f4/second_pass/textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
FONT_SANS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def _font(size: int, sans: bool = False) -> ImageFont.FreeTypeFont:
    for p in (FONT_SANS if sans else FONT_SERIF):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _draw_centered(draw: ImageDraw.ImageDraw, text: str, cx: float, cy: float, font: ImageFont.FreeTypeFont, fill: tuple) -> None:
    bb = draw.textbbox((0, 0), text, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - 0.5 * w - bb[0], cy - 0.5 * h - bb[1]), text, font=font, fill=fill)


def _save_2x(img: Image.Image, name: str) -> None:
    out = img.resize((img.width // 2, img.height // 2), Image.Resampling.LANCZOS)
    out.convert("RGBA").save(TEX_DIR / name)
    print(f"Saved {name} ({out.size})")


def make_clinker_brick() -> None:
    """Rich dark chocolate-russet Collegiate Gothic clinker brick (tight 32x16 scale matching gsv_01/03/04!)."""
    W, H = 1024, 1024
    rng = random.Random(10401)
    img = Image.new("RGB", (W, H), (144, 134, 120))  # Crisp weathered buff-tan mortar matching gsv_01/03!
    draw = ImageDraw.Draw(img)
    rows, cols = 32, 16
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 2, r * rh + 2
            x1, y1 = x0 + cw - 4, y0 + rh - 4
            v = rng.uniform(-16, 16)
            clinker = rng.random() < 0.22
            if clinker:
                col = (max(36, int(56 + v * 0.5)), max(24, int(36 + v * 0.4)), max(22, int(33 + v * 0.35)))
            else:
                col = (
                    max(52, min(124, int(88 + v))),
                    max(30, min(72, int(48 + v * 0.6))),
                    max(24, min(58, int(40 + v * 0.5))),
                )
            draw.rectangle([x0, y0, x1, y1], fill=col)
            x_lo, x_hi = max(0, x0), min(W - 1, x1)
            y_lo, y_hi = max(0, y0), min(H - 1, y1)
            if x_hi > x_lo and y_hi > y_lo:
                for _ in range(5):
                    sx = rng.randint(x_lo, x_hi)
                    sy = rng.randint(y_lo, y_hi)
                    d = rng.randint(-10, 10)
                    draw.rectangle([sx, sy, sx + 2, sy + 1], fill=(max(20, col[0] + d), max(14, col[1] + d // 2), max(12, col[2] + d // 2)))
    img.convert("RGBA").save(TEX_DIR / "ato_brick_clinker.png")
    print("Saved ato_brick_clinker.png")


def make_limestone_ashlar() -> None:
    """Dressed buff-cream Indiana limestone coursed ashlar for tower quoins, hearth & foundation (gsv_03 & nrhp_photo_04!)."""
    W, H = 1024, 1024
    rng = random.Random(10402)
    img = Image.new("RGB", (W, H), (140, 132, 118))
    draw = ImageDraw.Draw(img)
    rows = 10
    rh = H // rows
    for r in range(rows):
        x = -rng.randint(10, 60)
        while x < W + 40:
            sw = rng.randint(140, 260)
            v = rng.randint(-11, 11)
            col = (max(145, min(215, 192 + v)), max(138, min(206, 183 + v)), max(122, min(188, 164 + v)))
            draw.rectangle([x + 3, r * rh + 3, x + sw - 3, (r + 1) * rh - 3], fill=col)
            x += sw
    arr = np.array(img, dtype=np.float32) + np.random.default_rng(10402).normal(0, 3.2, (H, W, 1))
    Image.fromarray(np.clip(arr, 110, 232).astype(np.uint8), "RGB").convert("RGBA").save(TEX_DIR / "ato_limestone_ashlar.png")
    print("Saved ato_limestone_ashlar.png")


def make_flagstone_foyer() -> None:
    """Iconic NRHP #02000197 irregular polygonal Indiana limestone flagstone Grand Entry Foyer floor (nrhp_photo_05!)."""
    W, H = 1024, 1024
    rng = random.Random(10403)
    # Generate clean Voronoi polygonal flagstones with crisp dark charcoal mortar joints!
    n_pts = 42
    pts = [(rng.uniform(0, W), rng.uniform(0, H)) for _ in range(n_pts)]
    # Tile periodically (3x3 offsets) so the flagstone texture tiles 100% seamlessly!
    all_pts = []
    cols = []
    palette = [
        (132, 128, 120), (118, 116, 110), (144, 138, 128), (108, 106, 102),
        (126, 122, 114), (138, 134, 126), (114, 112, 108),
    ]
    base_cols = [rng.choice(palette) for _ in range(n_pts)]
    for ox in (-W, 0, W):
        for oy in (-H, 0, H):
            for idx, (px, py) in enumerate(pts):
                all_pts.append((px + ox, py + oy))
                cols.append(base_cols[idx])
    p_arr = np.array(all_pts, dtype=np.float32)
    c_arr = np.array(cols, dtype=np.float32)
    yy, xx = np.mgrid[0:H:2, 0:W:2].astype(np.float32)
    dx = xx[:, :, None] - p_arr[None, None, :, 0]
    dy = yy[:, :, None] - p_arr[None, None, :, 1]
    d2 = dx * dx + dy * dy
    idx1 = np.argmin(d2, axis=2)
    d1 = np.sqrt(np.take_along_axis(d2, idx1[:, :, None], axis=2)[:, :, 0])
    d2_masked = d2.copy()
    np.put_along_axis(d2_masked, idx1[:, :, None], 1e12, axis=2)
    d2_sec = np.sqrt(np.min(d2_masked, axis=2))
    mortar = (d2_sec - d1) < 6.5
    rgb = c_arr[idx1] + np.random.default_rng(10403).normal(0, 3.5, (H // 2, W // 2, 1))
    rgb[mortar] = np.array([56.0, 54.0, 51.0])
    out = Image.fromarray(np.clip(rgb, 30, 210).astype(np.uint8), "RGB").resize((W, H), Image.Resampling.BILINEAR)
    out.convert("RGBA").save(TEX_DIR / "ato_flagstone_foyer.png")
    print("Saved ato_flagstone_foyer.png")


def make_slate_shingle() -> None:
    """Variegated deep blue-charcoal Collegiate Gothic architectural slate roof shingles (gsv_04 & nrhp_photo_01!)."""
    W, H = 1024, 1024
    rng = random.Random(10404)
    img = Image.new("RGB", (W, H), (28, 30, 34))
    draw = ImageDraw.Draw(img)
    rows, cols = 22, 12
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off, r * rh
            v = rng.randint(-10, 12)
            col = (max(26, 48 + v), max(28, 52 + v), max(32, 58 + v))
            draw.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + rh - 5], fill=col)
            draw.rectangle([x0, y0 + rh - 5, x0 + cw, y0 + rh], fill=(20, 22, 25))
    img.convert("RGBA").save(TEX_DIR / "ato_slate_shingle.png")
    print("Saved ato_slate_shingle.png")


def make_stucco() -> None:
    """Warm cream-buff roughcast stucco for 2F North half-timbered Oriel Bay (gsv_01!)."""
    W, H = 512, 512
    noise = np.random.default_rng(10405).normal(0.0, 5.5, (H, W, 1))
    arr = np.clip(np.array([[[214.0, 206.0, 188.0]]]) + noise, 175, 238).astype(np.uint8)
    Image.fromarray(arr, "RGB").convert("RGBA").save(TEX_DIR / "ato_stucco_cream.png")
    print("Saved ato_stucco_cream.png")


def make_oak_floor() -> None:
    """Warm quarter-sawn oak hardwood strip flooring for Maltese Manor rooms."""
    W, H = 1024, 1024
    rng = random.Random(10406)
    img = Image.new("RGB", (W, H), (78, 50, 26))
    draw = ImageDraw.Draw(img)
    planks = 14
    pw = W // planks
    for p in range(planks):
        x0 = p * pw
        y = -rng.randint(0, 180)
        while y < H:
            ph = rng.randint(240, 440)
            v = rng.randint(-14, 15)
            col = (max(75, min(185, 138 + v)), max(48, min(135, 92 + int(v * 0.7))), max(26, min(88, 50 + int(v * 0.45))))
            draw.rectangle([x0 + 2, y + 2, x0 + pw - 2, y + ph - 2], fill=col)
            for _ in range(8):
                gx = x0 + rng.randint(5, pw - 6)
                draw.line([(gx, max(0, y + 2)), (gx, min(H, y + ph - 2))], fill=(max(36, col[0] - 16), max(24, col[1] - 12), max(14, col[2] - 8)), width=1)
            y += ph
    img.convert("RGBA").save(TEX_DIR / "ato_oak_floor.png")
    print("Saved ato_oak_floor.png")


def make_subway_tile() -> None:
    """Crisp white commercial ceramic subway tile with soft grey grout."""
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), (186, 184, 178))
    draw = ImageDraw.Draw(img)
    rows, cols = 16, 8
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 3, r * rh + 3
            draw.rectangle([x0, y0, x0 + cw - 6, y0 + rh - 6], fill=(242, 241, 236))
    img.convert("RGBA").save(TEX_DIR / "ato_subway_tile.png")
    print("Saved ato_subway_tile.png")


def make_persian_rug() -> None:
    """Deep ATO Azure-Blue, Burgundy & Old-Gold woven Persian rug for Formal Living Room & Library."""
    W, H = 1024, 1536
    img = Image.new("RGB", (W, H), (26, 54, 102))
    draw = ImageDraw.Draw(img)
    draw.rectangle([42, 42, W - 42, H - 42], outline=(218, 178, 72), width=18)
    draw.rectangle([86, 86, W - 86, H - 86], outline=(116, 28, 36), width=28)
    draw.rectangle([136, 136, W - 136, H - 136], outline=(218, 178, 72), width=10)
    cx, cy = W // 2, H // 2
    draw.polygon([(cx, cy - 340), (cx + 220, cy), (cx, cy + 340), (cx - 220, cy)], fill=(122, 32, 38), outline=(224, 186, 84), width=14)
    draw.polygon([(cx, cy - 190), (cx + 120, cy), (cx, cy + 190), (cx - 120, cy)], fill=(30, 64, 118), outline=(238, 202, 108), width=8)
    _save_2x(img, "ato_rug_persian.png")


def make_monument_sign() -> None:
    """Carved Indiana limestone front-lawn monument plaque: Α Τ Ω / GAMMA OMICRON • EST. 1904."""
    W, H = 1600, 960
    img = Image.new("RGB", (W, H), (206, 198, 178))
    draw = ImageDraw.Draw(img)
    draw.rectangle([38, 38, W - 38, H - 38], outline=(132, 122, 102), width=10)
    draw.rectangle([58, 58, W - 58, H - 58], outline=(164, 154, 134), width=4)
    _draw_centered(draw, "Α Τ Ω", W * 0.5, H * 0.32, _font(250), (34, 48, 76))
    _draw_centered(draw, "ALPHA TAU OMEGA", W * 0.5, H * 0.62, _font(88, sans=True), (56, 48, 38))
    _draw_centered(draw, "GAMMA OMICRON  •  EST. 1904", W * 0.5, H * 0.80, _font(62, sans=True), (76, 66, 54))
    _save_2x(img, "ato_monument_sign.png")


def make_maltese_crest() -> None:
    """Iconic Alpha Tau Omega Azure-Blue & Old-Gold Maltese Cross Crest (Maltese Manor emblem!)."""
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2
    # 4-arm Maltese cross geometry in Old Gold & Azure Blue
    arms = [
        [(cx, cy), (cx - 175, cy - 410), (cx, cy - 335), (cx + 175, cy - 410)],
        [(cx, cy), (cx + 410, cy - 175), (cx + 335, cy), (cx + 410, cy + 175)],
        [(cx, cy), (cx + 175, cy + 410), (cx, cy + 335), (cx - 175, cy + 410)],
        [(cx, cy), (cx - 410, cy + 175), (cx - 335, cy), (cx - 410, cy - 175)],
    ]
    for poly in arms:
        draw.polygon(poly, fill=(26, 74, 146, 255), outline=(232, 188, 58, 255), width=18)
    draw.ellipse([cx - 128, cy - 128, cx + 128, cy + 128], fill=(232, 188, 58, 255), outline=(14, 44, 92, 255), width=12)
    draw.ellipse([cx - 96, cy - 96, cx + 96, cy + 96], fill=(22, 64, 132, 255))
    _draw_centered(draw, "ΑΤΩ", cx, cy, _font(82), (252, 232, 144, 255))
    _save_2x(img, "ato_maltese_crest.png")


def make_tower_plaque() -> None:
    """Carved limestone house number & Maltese Manor date stone mounted beside entry arch."""
    W, H = 1200, 600
    img = Image.new("RGB", (W, H), (206, 198, 178))
    draw = ImageDraw.Draw(img)
    draw.rectangle([24, 24, W - 24, H - 24], outline=(130, 120, 102), width=8)
    _draw_centered(draw, "314 N. RUSSELL", W * 0.5, H * 0.36, _font(112, sans=True), (52, 46, 38))
    _draw_centered(draw, "MALTESE MANOR  •  A.D. 1920", W * 0.5, H * 0.72, _font(60), (74, 64, 52))
    _save_2x(img, "ato_tower_plaque.png")


def make_fireplace_motto() -> None:
    """Carved dark-bronze chapter plaque above the limestone Tudor-arch fireplace (literally photographed in nrhp_photo_04!)."""
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), (44, 34, 26))
    draw = ImageDraw.Draw(img)
    draw.rectangle([38, 38, W - 38, H - 38], outline=(206, 168, 76), width=14)
    draw.rectangle([66, 66, W - 66, H - 66], outline=(162, 130, 58), width=5)
    _draw_centered(draw, "Α Τ Ω", W * 0.5, H * 0.24, _font(160), (232, 194, 92))
    _draw_centered(draw, "GAMMA OMICRON", W * 0.5, H * 0.48, _font(72), (222, 192, 112))
    _draw_centered(draw, "LOVE AND RESPECT", W * 0.5, H * 0.65, _font(58), (208, 180, 118))
    _draw_centered(draw, "EST. 1904  •  BUILT 1920", W * 0.5, H * 0.80, _font(48, sans=True), (188, 164, 108))
    _save_2x(img, "ato_fireplace_motto.png")


def make_heritage_wall() -> None:
    """Rich Azure-Blue & Old-Gold Foyer Heritage Plaque for Gamma Omicron Chapter of Alpha Tau Omega."""
    W, H = 2048, 960
    img = Image.new("RGB", (W, H), (22, 54, 108))
    draw = ImageDraw.Draw(img)
    draw.rectangle([44, 44, W - 44, H - 44], outline=(228, 184, 64), width=12)
    draw.rectangle([68, 68, W - 68, H - 68], outline=(172, 138, 52), width=4)
    _draw_centered(draw, "ALPHA TAU OMEGA", W * 0.5, H * 0.28, _font(144), (248, 232, 178))
    draw.line([(360, int(H * 0.46)), (W - 360, int(H * 0.46))], fill=(228, 184, 64), width=6)
    _draw_centered(draw, "GAMMA OMICRON CHAPTER  •  PURDUE", W * 0.5, H * 0.62, _font(70, sans=True), (236, 212, 140))
    _draw_centered(draw, "314 N. RUSSELL STREET  •  NRHP #02000197", W * 0.5, H * 0.79, _font(52, sans=True), (204, 214, 232))
    _save_2x(img, "ato_heritage_wall.png")


def make_composite_board() -> None:
    """Framed Gamma Omicron Chapter Composite Photo Board."""
    W, H = 1600, 1120
    img = Image.new("RGB", (W, H), (22, 34, 58))
    draw = ImageDraw.Draw(img)
    draw.rectangle([32, 32, W - 32, H - 32], outline=(212, 174, 68), width=8)
    _draw_centered(draw, "ALPHA TAU OMEGA  •  GAMMA OMICRON", W * 0.5, 118, _font(54), (242, 224, 164))
    rng = random.Random(10410)
    for r in range(5):
        for c in range(10):
            x0 = 110 + c * 140
            y0 = 210 + r * 165
            draw.rectangle([x0, y0, x0 + 96, y0 + 124], fill=(218, 214, 204), outline=(186, 154, 72), width=3)
            draw.ellipse([x0 + 28, y0 + 18, x0 + 68, y0 + 60], fill=(rng.randint(85, 125), rng.randint(72, 106), rng.randint(68, 98)))
            draw.rectangle([x0 + 18, y0 + 64, x0 + 78, y0 + 118], fill=(26, 40, 68))
    _save_2x(img, "ato_composite_board.png")


def make_chapter_banner() -> None:
    """Grand 3F Chapter Ritual Hall Azure-Blue & Old-Gold Maltese Cross Dais Banner."""
    W, H = 1800, 960
    img = Image.new("RGB", (W, H), (20, 56, 114))
    draw = ImageDraw.Draw(img)
    draw.rectangle([40, 40, W - 40, H - 40], outline=(234, 190, 62), width=14)
    _draw_centered(draw, "Α Τ Ω", W * 0.5, H * 0.28, _font(200), (244, 204, 72))
    _draw_centered(draw, "GAMMA OMICRON  •  PURDUE", W * 0.5, H * 0.60, _font(82), (248, 244, 232))
    _draw_centered(draw, "AMERICA'S LEADERSHIP FRATERNITY  •  EST. 1904", W * 0.5, H * 0.79, _font(44, sans=True), (226, 206, 152))
    _save_2x(img, "ato_chapter_banner.png")


def make_study_board() -> None:
    """2F North Oriel Study Lounge whiteboard with academic schedule."""
    W, H = 1600, 960
    img = Image.new("RGB", (W, H), (246, 247, 244))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 130], fill=(22, 58, 116))
    _draw_centered(draw, "GAMMA OMICRON ACADEMIC STUDY LOUNGE", W * 0.5, 65, _font(54, sans=True), (248, 224, 116))
    draw.text((90, 190), "SEMESTER STUDY HOURS & ENGINEERING TUTORING", font=_font(42, sans=True), fill=(42, 48, 64))
    draw.line([(90, 255), (W - 90, 255)], fill=(176, 182, 194), width=4)
    lines = [
        "MON  7:00 PM   AAE 251 / ME 270 Mechanics Study Table",
        "TUE  7:30 PM   ECE 20001 & CS 251 Data Structures",
        "WED  7:00 PM   MA 266 Differential Equations Review",
        "THU  6:00 PM   Formal Chapter Dinner (1F Dining Hall)",
        "SUN  6:00 PM   Gamma Omicron Chapter Meeting (3F Hall)",
    ]
    for idx, ln in enumerate(lines):
        draw.text((100, 305 + idx * 108), ln, font=_font(42, sans=True), fill=(48, 56, 72))
    _save_2x(img, "ato_study_board.png")


def make_art_purdue() -> None:
    """Framed architectural print of Purdue Bell Tower & Historic Campus."""
    W, H = 1024, 1280
    img = Image.new("RGB", (W, H), (242, 238, 228))
    draw = ImageDraw.Draw(img)
    draw.rectangle([90, 90, W - 90, H - 170], fill=(210, 224, 236))
    draw.rectangle([90, 740, W - 90, H - 170], fill=(112, 148, 98))
    draw.rectangle([454, 290, 570, 820], fill=(154, 64, 46))
    draw.polygon([(442, 290), (512, 165), (582, 290)], fill=(52, 56, 66))
    draw.ellipse([482, 345, 542, 405], fill=(246, 242, 232))
    draw.rectangle([494, 465, 530, 580], fill=(246, 242, 232))
    _draw_centered(draw, "PURDUE UNIVERSITY  •  MALTESE MANOR", W * 0.5, H - 85, _font(36), (62, 52, 44))
    _save_2x(img, "ato_art_purdue.png")


def make_us_flag() -> None:
    """Crisp 50-star US flag with blue canton strictly on left hoist side."""
    W, H = 1520, 800
    img = Image.new("RGB", (W, H), (242, 240, 234))
    draw = ImageDraw.Draw(img)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            draw.rectangle([0, int(i * sh), W, int((i + 1) * sh)], fill=(172, 30, 42))
    cw, ch = int(W * 0.40), int(7 * sh)
    draw.rectangle([0, 0, cw, ch], fill=(24, 46, 98))
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        for c in range(cols):
            x = int((c + (0.5 if r % 2 == 0 else 1.0)) * (cw / 6.0))
            y = int((r + 0.5) * (ch / 9.0))
            draw.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(246, 244, 238))
    _save_2x(img, "ato_us_flag.png")


def main() -> None:
    make_clinker_brick()
    make_limestone_ashlar()
    make_flagstone_foyer()
    make_slate_shingle()
    make_stucco()
    make_oak_floor()
    make_subway_tile()
    make_persian_rug()
    make_monument_sign()
    make_maltese_crest()
    make_tower_plaque()
    make_fireplace_motto()
    make_heritage_wall()
    make_composite_board()
    make_chapter_banner()
    make_study_board()
    make_art_purdue()
    make_us_flag()
    print(f"Generated {len(list(TEX_DIR.glob('*.png')))} textures in {TEX_DIR}")


if __name__ == "__main__":
    main()
