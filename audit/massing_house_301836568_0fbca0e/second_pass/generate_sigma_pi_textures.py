"""Generate 18 packed 2x-supersampled TrueType RGBA textures for Rank 86: Sigma Pi (130 N. Russell St.)."""
from __future__ import annotations

import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
TEX_DIR = REPO / "audit/massing_house_301836568_0fbca0e/second_pass/textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]
FONT_SANS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def _font(size: int, sans: bool = False) -> ImageFont.FreeTypeFont:
    for p in (FONT_SANS if sans else FONT_CANDIDATES):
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
    """Rich dark chocolate-plum Tudor clinker brick (2x tighter authentic scale matching gsv_01/03/05!)."""
    W, H = 1024, 1024
    rng = random.Random(8601)
    img = Image.new("RGB", (W, H), (44, 39, 36))
    draw = ImageDraw.Draw(img)
    rows, cols = 32, 16
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 2, r * rh + 2
            x1, y1 = x0 + cw - 4, y0 + rh - 4
            # Authentic dark chocolate-plum / mahogany Tudor clinker brick tone variation (gsv_01/03/05!)
            v = rng.uniform(-14, 15)
            clinker = rng.random() < 0.20
            if clinker:
                col = (max(26, int(46 + v * 0.45)), max(16, int(27 + v * 0.35)), max(15, int(25 + v * 0.30)))
            else:
                col = (
                    max(42, min(108, int(74 + v))),
                    max(22, min(56, int(36 + v * 0.55))),
                    max(20, min(48, int(31 + v * 0.48))),
                )
            draw.rectangle([x0, y0, x1, y1], fill=col)
            x_lo, x_hi = max(0, x0), min(W - 1, x1)
            y_lo, y_hi = max(0, y0), min(H - 1, y1)
            if x_hi > x_lo and y_hi > y_lo:
                for _ in range(5):
                    sx = rng.randint(x_lo, x_hi)
                    sy = rng.randint(y_lo, y_hi)
                    d = rng.randint(-10, 10)
                    draw.rectangle([sx, sy, sx + 2, sy + 1], fill=(max(16, col[0] + d), max(10, col[1] + d // 2), max(10, col[2] + d // 2)))
    img.convert("RGBA").save(TEX_DIR / "sp_brick_clinker.png")
    print("Saved sp_brick_clinker.png")


def make_fieldstone() -> None:
    """Interlocking angular rustic Indiana fieldstone ashlar/rubble with dark recessed mortar (gsv_01/02/05!)."""
    W, H = 1024, 1024
    rng = random.Random(8602)
    # Deep shadowed dark-grey recessed mortar bed
    img = Image.new("RGB", (W, H), (44, 42, 39))
    draw = ImageDraw.Draw(img)
    palette = [
        (114, 109, 100), (88, 85, 80), (128, 118, 102), (74, 72, 69),
        (106, 97, 84), (138, 132, 120), (66, 64, 62), (118, 112, 102),
        (96, 89, 78), (82, 80, 77),
    ]
    rows = 12
    rh = H // rows
    for r in range(rows):
        x = -rng.randint(15, 65)
        y_top = r * rh
        while x < W + 40:
            sw = rng.randint(90, 210)
            sh = rng.randint(int(rh * 0.80), int(rh * 0.96))
            y0 = y_top + rng.randint(2, max(3, rh - sh))
            col = list(rng.choice(palette))
            dv = rng.randint(-9, 9)
            col = tuple(max(32, min(176, c + dv)) for c in col)
            # Crisp 6-to-8-vertex interlocking angular split-face stone polygon (zero polka-dot ovals!)
            x0, x1 = x + 3, x + sw - 3
            y1 = y0 + sh - 3
            j = 6
            pts = [
                (x0 + rng.randint(0, j), y0 + rng.randint(0, j)),
                (0.5 * (x0 + x1) + rng.randint(-12, 12), y0 + rng.randint(-2, j)),
                (x1 - rng.randint(0, j), y0 + rng.randint(0, j)),
                (x1 + rng.randint(-3, 2), 0.5 * (y0 + y1) + rng.randint(-6, 6)),
                (x1 - rng.randint(0, j), y1 - rng.randint(0, j)),
                (0.5 * (x0 + x1) + rng.randint(-12, 12), y1 + rng.randint(-j, 2)),
                (x0 + rng.randint(0, j), y1 - rng.randint(0, j)),
                (x0 + rng.randint(-2, 3), 0.5 * (y0 + y1) + rng.randint(-6, 6)),
            ]
            draw.polygon(pts, fill=col, outline=(34, 32, 30))
            # Subtle upper-left bevel highlight & lower-right stone face shading
            hi = tuple(min(200, c + 16) for c in col)
            lo = tuple(max(22, c - 16) for c in col)
            draw.line([pts[0], pts[1], pts[2]], fill=hi, width=2)
            draw.line([pts[4], pts[5], pts[6]], fill=lo, width=2)
            # Fine split-stone mineral speckles
            ix0, ix1 = max(0, int(x0 + 8)), min(W - 1, int(x1 - 8))
            iy0, iy1 = max(0, int(y0 + 8)), min(H - 1, int(y1 - 8))
            if ix1 > ix0 and iy1 > iy0:
                for _ in range(14):
                    sx = rng.randint(ix0, ix1)
                    sy = rng.randint(iy0, iy1)
                    sd = rng.randint(-14, 14)
                    draw.rectangle([sx, sy, sx + rng.randint(3, 8), sy + rng.randint(1, 3)], fill=(max(24, min(195, col[0] + sd)), max(22, min(190, col[1] + sd)), max(20, min(185, col[2] + sd))))
            x += sw + rng.randint(2, 5)
    img.convert("RGBA").save(TEX_DIR / "sp_fieldstone.png")
    print("Saved sp_fieldstone.png")


def make_stucco() -> None:
    """Warm off-white roughcast Tudor exterior stucco texture."""
    W, H = 512, 512
    rng = np.random.default_rng(8603)
    noise = rng.normal(0.0, 5.5, (H, W, 1))
    base = np.array([[[226.0, 222.0, 212.0]]]) + noise
    arr = np.clip(base, 195, 244).astype(np.uint8)
    Image.fromarray(arr, "RGB").convert("RGBA").save(TEX_DIR / "sp_stucco.png")
    print("Saved sp_stucco.png")


def make_shingle() -> None:
    """Deep charcoal-brown architectural Tudor roof shingles with crisp shadow lines."""
    W, H = 1024, 1024
    rng = random.Random(8604)
    img = Image.new("RGB", (W, H), (30, 28, 27))
    draw = ImageDraw.Draw(img)
    rows, cols = 20, 10
    rh, cw = H // rows, W // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off, r * rh
            v = rng.randint(-9, 11)
            col = (max(26, 48 + v), max(24, 45 + v), max(24, 43 + v))
            draw.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + rh - 5], fill=col)
            draw.rectangle([x0, y0 + rh - 5, x0 + cw, y0 + rh], fill=(22, 20, 19))
    img.convert("RGBA").save(TEX_DIR / "sp_shingle.png")
    print("Saved sp_shingle.png")


def make_oak_floor() -> None:
    """Warm honey-amber Tudor hardwood strip flooring."""
    W, H = 1024, 1024
    rng = random.Random(8605)
    img = Image.new("RGB", (W, H), (88, 56, 30))
    draw = ImageDraw.Draw(img)
    planks = 14
    pw = W // planks
    for p in range(planks):
        x0 = p * pw
        y = -rng.randint(0, 180)
        while y < H:
            ph = rng.randint(240, 440)
            v = rng.randint(-14, 16)
            col = (max(80, min(195, 146 + v)), max(50, min(145, 98 + int(v * 0.7))), max(28, min(95, 54 + int(v * 0.45))))
            draw.rectangle([x0 + 2, y + 2, x0 + pw - 2, y + ph - 2], fill=col)
            for _ in range(8):
                gx = x0 + rng.randint(5, pw - 6)
                draw.line([(gx, max(0, y + 2)), (gx, min(H, y + ph - 2))], fill=(max(40, col[0] - 16), max(28, col[1] - 12), max(16, col[2] - 8)), width=1)
            y += ph
    img.convert("RGBA").save(TEX_DIR / "sp_oak_floor.png")
    print("Saved sp_oak_floor.png")


def make_herringbone() -> None:
    """Rich dark walnut-and-oak inlaid parquet floor for the Grand Entry Foyer."""
    W, H = 1024, 1024
    rng = random.Random(8606)
    img = Image.new("RGB", (W, H), (62, 40, 22))
    draw = ImageDraw.Draw(img)
    step = 64
    for r in range(H // step):
        for c in range(W // step):
            x0, y0 = c * step, r * step
            v = rng.randint(-10, 12)
            base = (122 + v, 78 + int(v * 0.7), 44 + int(v * 0.4)) if ((r + c) % 2 == 0) else (106 + v, 66 + int(v * 0.7), 36 + int(v * 0.4))
            draw.rectangle([x0 + 2, y0 + 2, x0 + step - 2, y0 + step - 2], fill=base)
    img.convert("RGBA").save(TEX_DIR / "sp_herringbone.png")
    print("Saved sp_herringbone.png")


def make_subway_tile() -> None:
    """Crisp bright white ceramic subway tile with soft grey grout lines."""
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
    img.convert("RGBA").save(TEX_DIR / "sp_subway_tile.png")
    print("Saved sp_subway_tile.png")


def make_monument_sign() -> None:
    """Exact gsv_05 carved Indiana limestone monument plaque: Σ Π / ETA CHAPTER / FOUNDED 1912."""
    W, H = 1600, 960
    img = Image.new("RGB", (W, H), (206, 198, 178))
    draw = ImageDraw.Draw(img)
    draw.rectangle([38, 38, W - 38, H - 38], outline=(138, 128, 108), width=10)
    draw.rectangle([58, 58, W - 58, H - 58], outline=(168, 158, 138), width=4)
    _draw_centered(draw, "Σ Π", W * 0.5, H * 0.34, _font(270), (54, 44, 34))
    _draw_centered(draw, "ETA CHAPTER", W * 0.5, H * 0.64, _font(96, sans=True), (64, 54, 42))
    _draw_centered(draw, "FOUNDED 1912", W * 0.5, H * 0.80, _font(74, sans=True), (78, 66, 52))
    _save_2x(img, "sp_monument_sign.png")


def make_greek_badge() -> None:
    """Iconic illuminated Sigma Pi Greek Cross Badge mounted over main SW brick arch (eta_data_2004_page1 & gsv_01!)."""
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Dark crimson-and-gold jeweled Maltese/Greek cross on warm backing
    cx, cy = W // 2, H // 2
    arm = 380
    w = 148
    # Backing cross in deep burgundy/crimson w/ bright gold border & illuminated jewel dots
    draw.rectangle([cx - w, cy - arm, cx + w, cy + arm], fill=(168, 34, 30, 255), outline=(232, 186, 62, 255), width=22)
    draw.rectangle([cx - arm, cy - w, cx + arm, cy + w], fill=(168, 34, 30, 255), outline=(232, 186, 62, 255), width=22)
    draw.rectangle([cx - w + 18, cy - arm + 18, cx + w - 18, cy + arm - 18], fill=(178, 38, 32, 255))
    draw.rectangle([cx - arm + 18, cy - w + 18, cx + arm - 18, cy + w - 18], fill=(178, 38, 32, 255))
    # Bright gold bulbs along arms
    for offs in (-290, -210, 210, 290):
        for dx, dy in ((offs, -82), (offs, 82), (-82, offs), (82, offs)):
            draw.ellipse([cx + dx - 18, cy + dy - 18, cx + dx + 18, cy + dy + 18], fill=(255, 224, 118, 255))
    # Central oval emerald jewel ringed in gold
    draw.ellipse([cx - 122, cy - 122, cx + 122, cy + 122], fill=(238, 194, 72, 255), outline=(120, 74, 18, 255), width=10)
    draw.ellipse([cx - 86, cy - 86, cx + 86, cy + 86], fill=(24, 128, 72, 255), outline=(255, 232, 140, 255), width=8)
    _draw_centered(draw, "ΣΠ", cx, cy, _font(90), (255, 240, 178, 255))
    _save_2x(img, "sp_greek_badge.png")


def make_crest_shield() -> None:
    """White-and-purple Sigma Pi Coat-of-Arms shield mounted beside gabled secondary West entry (gsv_01/05!)."""
    W, H = 800, 1024
    img = Image.new("RGB", (W, H), (236, 234, 228))
    draw = ImageDraw.Draw(img)
    # Heraldic shield outline
    poly = [(110, 90), (690, 90), (690, 560), (400, 910), (110, 560)]
    draw.polygon(poly, fill=(248, 246, 242), outline=(92, 52, 148), width=18)
    draw.line([(400, 105), (400, 885)], fill=(198, 158, 48), width=14)
    draw.line([(125, 430), (675, 430)], fill=(198, 158, 48), width=14)
    draw.ellipse([275, 295, 525, 545], fill=(92, 52, 148), outline=(218, 176, 62), width=14)
    _draw_centered(draw, "ΣΠ", 400, 420, _font(130), (248, 222, 118))
    _draw_centered(draw, "ETA • 1912", 400, 670, _font(64, sans=True), (72, 42, 118))
    _save_2x(img, "sp_crest_shield.png")


def make_bench_letters() -> None:
    """Signature Royal Purple & Gold ΣΠ front porch bench side graphic (gsv_02/05!)."""
    W, H = 1024, 640
    img = Image.new("RGB", (W, H), (92, 48, 146))
    draw = ImageDraw.Draw(img)
    draw.rectangle([28, 28, W - 28, H - 28], outline=(232, 188, 52), width=12)
    _draw_centered(draw, "Σ Π", W * 0.5, H * 0.50, _font(320), (238, 194, 58))
    _save_2x(img, "sp_bench_letters.png")


def make_heritage_wall() -> None:
    """Rich dark-purple & gold Foyer Heritage Wall plaque for Eta Chapter of Sigma Pi."""
    W, H = 2048, 960
    img = Image.new("RGB", (W, H), (58, 30, 96))
    draw = ImageDraw.Draw(img)
    draw.rectangle([44, 44, W - 44, H - 44], outline=(218, 178, 68), width=12)
    draw.rectangle([68, 68, W - 68, H - 68], outline=(168, 134, 56), width=4)
    _draw_centered(draw, "SIGMA PI FRATERNITY", W * 0.5, H * 0.28, _font(136), (246, 228, 176))
    draw.line([(360, int(H * 0.46)), (W - 360, int(H * 0.46))], fill=(218, 178, 68), width=6)
    _draw_centered(draw, "ETA CHAPTER  •  PURDUE UNIVERSITY", W * 0.5, H * 0.62, _font(74, sans=True), (232, 206, 138))
    _draw_centered(draw, "130 N. RUSSELL STREET  •  ESTABLISHED 1912", W * 0.5, H * 0.79, _font(54, sans=True), (206, 194, 220))
    _save_2x(img, "sp_heritage_wall.png")


def make_composite_board() -> None:
    """Framed Fraternity Composite Photo Board for Foyer & Corridor walls."""
    W, H = 1600, 1120
    img = Image.new("RGB", (W, H), (36, 26, 46))
    draw = ImageDraw.Draw(img)
    draw.rectangle([32, 32, W - 32, H - 32], outline=(204, 168, 68), width=8)
    _draw_centered(draw, "SIGMA PI  •  ETA CHAPTER COMPOSITE", W * 0.5, 118, _font(58), (242, 222, 162))
    rng = random.Random(8610)
    for r in range(5):
        for c in range(10):
            x0 = 110 + c * 140
            y0 = 210 + r * 165
            draw.rectangle([x0, y0, x0 + 96, y0 + 124], fill=(214, 208, 198), outline=(182, 152, 74), width=3)
            # Subtle silhouette portrait
            draw.ellipse([x0 + 28, y0 + 18, x0 + 68, y0 + 60], fill=(rng.randint(85, 125), rng.randint(72, 106), rng.randint(68, 98)))
            draw.rectangle([x0 + 18, y0 + 64, x0 + 78, y0 + 118], fill=(42, 36, 56))
    _save_2x(img, "sp_composite_board.png")


def make_chapter_banner() -> None:
    """Grand 3F Vaulted Chapter Meeting Room purple-and-gold dais banner."""
    W, H = 1800, 960
    img = Image.new("RGB", (W, H), (72, 34, 118))
    draw = ImageDraw.Draw(img)
    draw.rectangle([40, 40, W - 40, H - 40], outline=(232, 190, 62), width=14)
    _draw_centered(draw, "Σ Π", W * 0.5, H * 0.28, _font(210), (242, 202, 74))
    _draw_centered(draw, "ETA CHAPTER  •  PURDUE", W * 0.5, H * 0.60, _font(86), (248, 244, 232))
    _draw_centered(draw, "PROGRESS, MAN'S DISTINCTIVE MARK ALONE  •  EST. 1912", W * 0.5, H * 0.79, _font(44, sans=True), (226, 206, 152))
    _save_2x(img, "sp_chapter_banner.png")


def make_study_board() -> None:
    """2F Study Lounge whiteboard with clean engineering & chapter schedule layout."""
    W, H = 1600, 960
    img = Image.new("RGB", (W, H), (246, 247, 244))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 130], fill=(78, 38, 124))
    _draw_centered(draw, "ETA CHAPTER ACADEMIC STUDY LOUNGE", W * 0.5, 65, _font(58, sans=True), (248, 224, 116))
    draw.text((90, 190), "SEMESTER STUDY SCHEDULE & TUTORING", font=_font(44, sans=True), fill=(48, 44, 58))
    draw.line([(90, 255), (W - 90, 255)], fill=(180, 176, 188), width=4)
    lines = [
        "MON  7:00 PM   ME 200 Thermodynamics & Fluid Mechanics",
        "TUE  7:30 PM   ECE 20001 / CS 240 Systems Review",
        "WED  7:00 PM   MA 265 Linear Algebra Study Group",
        "THU  6:30 PM   Chapter Dinner & Alumni Speaker Night",
        "SUN  5:00 PM   Eta Chapter Formal Meeting (3F Hall)",
    ]
    for idx, ln in enumerate(lines):
        draw.text((100, 305 + idx * 108), ln, font=_font(42, sans=True), fill=(52, 58, 72))
    _save_2x(img, "sp_study_board.png")


def make_art_purdue() -> None:
    """Framed architectural art print of Purdue Engineering Fountain & Bell Tower."""
    W, H = 1024, 1280
    img = Image.new("RGB", (W, H), (242, 238, 228))
    draw = ImageDraw.Draw(img)
    draw.rectangle([90, 90, W - 90, H - 170], fill=(214, 226, 234))
    draw.rectangle([90, 740, W - 90, H - 170], fill=(116, 152, 102))
    # Iconic Purdue Bell Tower silhouette
    draw.rectangle([454, 290, 570, 820], fill=(158, 66, 48))
    draw.polygon([(442, 290), (512, 165), (582, 290)], fill=(54, 58, 66))
    draw.ellipse([482, 345, 542, 405], fill=(246, 242, 232))
    draw.rectangle([494, 465, 530, 580], fill=(246, 242, 232))
    _draw_centered(draw, "PURDUE UNIVERSITY  •  WEST LAFAYETTE", W * 0.5, H - 85, _font(38), (64, 54, 46))
    _save_2x(img, "sp_art_purdue.png")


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
    _save_2x(img, "sp_us_flag.png")


def make_persian_rug() -> None:
    """Rich burgundy, navy & gold woven Persian rug for the Great Hall Fireplace Lounge."""
    W, H = 1024, 1536
    img = Image.new("RGB", (W, H), (118, 28, 34))
    draw = ImageDraw.Draw(img)
    draw.rectangle([42, 42, W - 42, H - 42], outline=(212, 174, 92), width=18)
    draw.rectangle([86, 86, W - 86, H - 86], outline=(32, 44, 78), width=28)
    draw.rectangle([136, 136, W - 136, H - 136], outline=(212, 174, 92), width=10)
    cx, cy = W // 2, H // 2
    draw.polygon([(cx, cy - 340), (cx + 220, cy), (cx, cy + 340), (cx - 220, cy)], fill=(34, 48, 86), outline=(218, 182, 98), width=14)
    draw.polygon([(cx, cy - 190), (cx + 120, cy), (cx, cy + 190), (cx - 120, cy)], fill=(142, 38, 42), outline=(232, 198, 118), width=8)
    _save_2x(img, "sp_rug_persian.png")


def main() -> None:
    make_clinker_brick()
    make_fieldstone()
    make_stucco()
    make_shingle()
    make_oak_floor()
    make_herringbone()
    make_subway_tile()
    make_monument_sign()
    make_greek_badge()
    make_crest_shield()
    make_bench_letters()
    make_heritage_wall()
    make_composite_board()
    make_chapter_banner()
    make_study_board()
    make_art_purdue()
    make_us_flag()
    make_persian_rug()
    print(f"Generated {len(list(TEX_DIR.glob('*.png')))} textures in {TEX_DIR}")


if __name__ == "__main__":
    main()
