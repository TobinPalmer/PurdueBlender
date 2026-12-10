"""Generate 20 packed 2x-supersampled TrueType RGBA textures for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, 1196 W. Third St.).
"""
import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path(__file__).resolve().parent / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int, bold: bool = True):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
         "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def load_serif(size: int, bold: bool = True):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
         "C:/Windows/Fonts/georgiab.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
         "C:/Windows/Fonts/georgia.ttf"]
    )
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return load_font(size, bold)


def save_rgba(im: Image.Image, name: str):
    im.convert("RGBA").save(TEX_DIR / name)


def gen_brick():
    """Sasaki/Purdue multi-toned warm red-brown running-bond brick (sv_01..03, purdue_vpsl_2021_hero exact!)."""
    W, H = 1024, 1024
    rng = random.Random(1101)
    albedo = Image.new("RGB", (W, H), (176, 166, 152))
    bump = Image.new("RGB", (W, H), (55, 55, 55))
    da, db = ImageDraw.Draw(albedo), ImageDraw.Draw(bump)
    rows, cols = 28, 10
    rh, cw = H / rows, W / cols
    m = 3.5
    palette = [(134, 62, 46), (148, 70, 52), (122, 54, 41), (156, 78, 56), (112, 49, 38), (140, 66, 48), (128, 58, 44)]
    for r in range(rows):
        off = (cw * 0.5) if (r % 2 == 1) else 0.0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + m, r * rh + m
            x1, y1 = (c + 1) * cw + off - m, (r + 1) * rh - m
            base = rng.choice(palette)
            jit = rng.randint(-9, 9)
            col = tuple(max(20, min(230, v + jit)) for v in base)
            da.rectangle([x0, y0, x1, y1], fill=col)
            bv = rng.randint(185, 225)
            db.rectangle([x0, y0, x1, y1], fill=(bv, bv, bv))
    arr_a = np.array(albedo, dtype=np.float32)
    noise = np.random.default_rng(1101).normal(0, 6.5, (H, W, 1))
    arr_a = np.clip(arr_a + noise, 15, 240).astype(np.uint8)
    save_rgba(Image.fromarray(arr_a), "pkrw_brick_albedo.png")
    save_rgba(bump, "pkrw_brick_bump.png")


def gen_limestone():
    """Pale buff Indiana limestone ashlar belt & coping."""
    W, H = 512, 512
    rng = np.random.default_rng(1102)
    base = np.full((H, W, 3), [214, 205, 188], dtype=np.float32)
    n1 = rng.normal(0, 5.0, (H, W, 1))
    # Subtle horizontal sedimentary veins
    y = np.linspace(0, 12 * math.pi, H)[:, None, None]
    vein = (np.sin(y) * 3.5 + np.sin(y * 2.7 + 1.1) * 2.0)
    im = Image.fromarray(np.clip(base + n1 + vein, 140, 240).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for ry in (0, 170, 341):
        dr.line([(0, ry), (W, ry)], fill=(176, 168, 154), width=2)
    for rx in (128, 384):
        dr.line([(rx, 0), (rx, 170)], fill=(176, 168, 154), width=2)
        dr.line([(rx - 64, 170), (rx - 64, 341)], fill=(176, 168, 154), width=2)
        dr.line([(rx + 64, 341), (rx + 64, 512)], fill=(176, 168, 154), width=2)
    save_rgba(im, "pkrw_limestone.png")


def gen_tpo_roof():
    """Clean light-gray flat TPO membrane roof w/ heat-welded roll seams & subtle weathering (indiana_ortho_6in exact!)."""
    W, H = 512, 512
    rng = np.random.default_rng(1103)
    base = np.full((H, W, 3), [194, 196, 194], dtype=np.float32)
    base += rng.normal(0, 4.5, (H, W, 1))
    im = Image.fromarray(np.clip(base, 140, 228).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for x in range(0, W, 64):
        dr.line([(x, 0), (x, H)], fill=(166, 169, 168), width=2)
    save_rgba(im, "pkrw_tpo_roof.png")


def gen_paver_charcoal():
    """Dark charcoal-slate pedestrian promenade pavers (sv_01..02 Third St promenade exact!)."""
    W, H = 512, 512
    rng = random.Random(1104)
    im = Image.new("RGB", (W, H), (58, 62, 68))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8
    rh, cw = H / rows, W / cols
    for r in range(rows):
        off = (cw * 0.5) if (r % 2) else 0.0
        for c in range(-1, cols + 1):
            v = rng.randint(78, 104)
            dr.rectangle([c * cw + off + 2, r * rh + 2, (c + 1) * cw + off - 2, (r + 1) * rh - 2],
                         fill=(v, v + 3, v + 7))
    save_rgba(im, "pkrw_paver_charcoal.png")


def gen_terrazzo():
    """Warm modern architectural terrazzo lobby & retail flooring."""
    W, H = 512, 512
    rng = random.Random(1105)
    im = Image.new("RGB", (W, H), (186, 181, 172))
    dr = ImageDraw.Draw(im)
    for gx in (0, 256):
        dr.line([(gx, 0), (gx, H)], fill=(142, 138, 130), width=2)
        dr.line([(0, gx), (W, gx)], fill=(142, 138, 130), width=2)
    chips = [(130, 124, 114), (218, 212, 200), (168, 148, 112), (96, 94, 92)]
    for _ in range(950):
        cx, cy = rng.randint(2, W - 3), rng.randint(2, H - 3)
        rad = rng.randint(1, 3)
        dr.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=rng.choice(chips))
    save_rgba(im, "pkrw_terrazzo.png")


def gen_wood(name, base_rgb, grain_rgb, seed):
    W, H = 512, 512
    rng = random.Random(seed)
    im = Image.new("RGB", (W, H), base_rgb)
    dr = ImageDraw.Draw(im)
    planks = 8
    pw = W / planks
    for p in range(planks):
        jit = rng.randint(-10, 10)
        col = tuple(max(18, min(240, c + jit)) for c in base_rgb)
        dr.rectangle([p * pw + 1, 0, (p + 1) * pw - 1, H], fill=col)
        for _ in range(18):
            gx = p * pw + rng.uniform(3, pw - 3)
            dr.line([(gx, 0), (gx + rng.uniform(-3, 3), H)], fill=grain_rgb, width=1)
        dr.line([(p * pw, 0), (p * pw, H)], fill=(max(10, base_rgb[0] - 34), max(10, base_rgb[1] - 30), max(10, base_rgb[2] - 26)), width=2)
    save_rgba(im, name)


def gen_carpet(name, c1, c2, c3, seed):
    W, H = 512, 512
    rng = random.Random(seed)
    im = Image.new("RGB", (W, H), c1)
    dr = ImageDraw.Draw(im)
    sw = 32
    for i in range(W // sw):
        col = c1 if i % 4 in (0, 1) else (c2 if i % 4 == 2 else c3)
        dr.rectangle([i * sw, 0, (i + 1) * sw, H], fill=col)
    arr = np.array(im, dtype=np.float32)
    arr += np.random.default_rng(seed).normal(0, 5.5, (H, W, 1))
    save_rgba(Image.fromarray(np.clip(arr, 15, 240).astype(np.uint8)), name)


def gen_subway_tile():
    W, H = 512, 512
    im = Image.new("RGB", (W, H), (210, 212, 214))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8
    rh, cw = H / rows, W / cols
    for r in range(rows):
        off = cw * 0.5 if r % 2 else 0.0
        for c in range(-1, cols + 1):
            dr.rectangle([c * cw + off + 2, r * rh + 2, (c + 1) * cw + off - 2, (r + 1) * rh - 2], fill=(242, 244, 246))
    save_rgba(im, "pkrw_subway_tile.png")


def gen_ceramic_floor():
    W, H = 512, 512
    im = Image.new("RGB", (W, H), (195, 197, 200))
    dr = ImageDraw.Draw(im)
    for r in range(4):
        for c in range(4):
            dr.rectangle([c * 128 + 2, r * 128 + 2, (c + 1) * 128 - 2, (r + 1) * 128 - 2], fill=(230, 232, 234))
    save_rgba(im, "pkrw_ceramic_floor.png")


def gen_acoustic_ceiling():
    W, H = 512, 512
    im = Image.new("RGB", (W, H), (206, 208, 210))
    dr = ImageDraw.Draw(im)
    for r in range(4):
        for c in range(4):
            dr.rectangle([c * 128 + 3, r * 128 + 3, (c + 1) * 128 - 3, (r + 1) * 128 - 3], fill=(238, 239, 238))
    save_rgba(im, "pkrw_acoustic_ceil.png")


def draw_centered(dr, text, y, W, font, fill):
    bb = dr.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    dr.text(((W - tw) * 0.5, y), text, font=font, fill=fill)


def gen_sign_monument():
    """2x-supersampled Third St brick/limestone monument sign (sv_03 bottom-left exact!)."""
    W, H = 2048, 768
    im = Image.new("RGB", (W, H), (34, 30, 27))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=(207, 185, 145), width=10)
    draw_centered(dr, "PURDUE UNIVERSITY", 76, W, load_font(74, True), (207, 185, 145))
    dr.line([(260, 188), (W - 260, 188)], fill=(207, 185, 145), width=5)
    draw_centered(dr, "WINIFRED PARKER HALL", 232, W, load_serif(126, True), (248, 245, 236))
    draw_centered(dr, "1196 W. THIRD STREET", 412, W, load_font(72, False), (218, 212, 198))
    draw_centered(dr, "THIRD ST. MARKET  •  STARBUCKS  •  RESIDENCES", 548, W, load_font(58, True), (207, 185, 145))
    save_rgba(im.resize((1024, 384), Image.Resampling.LANCZOS), "pkrw_sign_monument.png")


def gen_sign_starbucks():
    """Crisp Starbucks Coffee storefront fascia + green Siren medallion!"""
    W, H = 2048, 512
    im = Image.new("RGB", (W, H), (18, 56, 38))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, W - 16, H - 16], outline=(228, 234, 226), width=6)
    # Green Siren emblem circle on left
    cx, cy, r = 260, H // 2, 162
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 112, 74), outline=(248, 250, 248), width=12)
    dr.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], outline=(248, 250, 248), width=8)
    # Stylized white crown + star
    dr.polygon([(cx - 54, cy - 18), (cx - 34, cy - 72), (cx, cy - 36), (cx + 34, cy - 72), (cx + 54, cy - 18)], fill=(248, 250, 248))
    dr.ellipse([cx - 44, cy - 4, cx + 44, cy + 84], fill=(248, 250, 248))
    dr.ellipse([cx - 26, cy + 14, cx + 26, cy + 66], fill=(0, 112, 74))
    draw_centered(dr, "STARBUCKS  COFFEE", 126, W + 240, load_font(124, True), (248, 250, 248))
    draw_centered(dr, "THIRD STREET  •  WINIFRED PARKER HALL", 312, W + 240, load_font(54, False), (206, 228, 214))
    save_rgba(im.resize((1024, 256), Image.Resampling.LANCZOS), "pkrw_sign_starbucks.png")


def gen_menu_starbucks():
    """Rich dark chalkboard Starbucks espresso menu board."""
    W, H = 2048, 1024
    im = Image.new("RGB", (W, H), (26, 32, 30))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=(0, 130, 86), width=10)
    draw_centered(dr, "STARBUCKS  •  HANDCRAFTED BEVERAGES", 72, W, load_font(74, True), (235, 242, 236))
    dr.line([(120, 184), (W - 120, 184)], fill=(0, 130, 86), width=5)
    f_h = load_font(56, True); f_i = load_font(44, False)
    cols = [
        ("ESPRESSO & COFFEE", ["Caffe Latte ............... 4.95", "Caramel Macchiato ......... 5.45", "Caffe Americano ........... 3.95", "Cold Brew Coffee .......... 4.45", "Flat White ................ 5.25", "Pike Place Roast .......... 3.25"]),
        ("TEAS & REFRESHERS", ["Matcha Green Tea Latte .... 5.25", "Chai Tea Latte ............ 4.95", "Strawberry Acai ........... 4.95", "Mango Dragonfruit ......... 4.95", "Iced Black Tea Lemonade ... 4.25", "Hot Chocolate ............. 4.25"]),
        ("WARM BAKERY", ["Butter Croissant .......... 3.95", "Blueberry Muffin .......... 3.75", "Bacon Gouda Sandwich ...... 5.45", "Spinach Feta Wrap ......... 5.25", "Lemon Loaf Slice .......... 3.95", "Cake Pop .................. 3.45"]),
    ]
    for idx, (hdr, items) in enumerate(cols):
        x0 = 100 + idx * 635
        dr.text((x0, 230), hdr, font=f_h, fill=(207, 185, 145))
        for k, it in enumerate(items):
            dr.text((x0, 325 + k * 96), it, font=f_i, fill=(232, 234, 230))
    save_rgba(im.resize((1024, 512), Image.Resampling.LANCZOS), "pkrw_menu_starbucks.png")


def gen_sign_market():
    """Third Street Market crisp Purdue dining signage."""
    W, H = 2048, 512
    im = Image.new("RGB", (W, H), (28, 28, 30))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, W - 20, H - 20], outline=(207, 185, 145), width=8)
    draw_centered(dr, "THIRD STREET MARKET", 96, W, load_font(124, True), (248, 245, 236))
    draw_centered(dr, "FRESH GRAB & GO  •  PURDUE DINING & CULINARY", 294, W, load_font(56, True), (207, 185, 145))
    save_rgba(im.resize((1024, 256), Image.Resampling.LANCZOS), "pkrw_sign_market.png")


def gen_sign_lobby():
    """Winifred Parker Hall Main Lobby directory & heritage plaque."""
    W, H = 2048, 1024
    im = Image.new("RGB", (W, H), (30, 26, 23))
    dr = ImageDraw.Draw(im)
    dr.rectangle([32, 32, W - 32, H - 32], outline=(207, 185, 145), width=10)
    draw_centered(dr, "WINIFRED PARKER RESIDENCE HALL", 86, W, load_serif(90, True), (207, 185, 145))
    draw_centered(dr, "HONORING WINIFRED PARKER  •  PURDUE UNIVERSITY RESIDENCES", 216, W, load_font(46, False), (235, 230, 218))
    dr.line([(160, 300), (W - 160, 300)], fill=(207, 185, 145), width=4)
    rows = [
        ("LEVEL 1", "Reception Desk  •  Starbucks  •  Third St. Market  •  Learning Studio"),
        ("LEVEL 2", "Executive-in-Residence Commons  •  SE Corner Glass Study Lounge  •  Suites"),
        ("LEVEL 3", "Residential Semi-Suites  •  SE Tower Lounge  •  Community Kitchenette"),
        ("LEVEL 4–5", "Upper Residential Suites  •  Quiet Study Rooms  •  West Courtyard Views"),
    ]
    fh = load_font(50, True); ft = load_font(37, False)
    for k, (lv, desc) in enumerate(rows):
        y = 365 + k * 140
        dr.text((130, y), lv, font=fh, fill=(207, 185, 145))
        dr.text((445, y + 6), desc, font=ft, fill=(242, 240, 234))
    save_rgba(im.resize((1024, 512), Image.Resampling.LANCZOS), "pkrw_sign_lobby.png")


def gen_sign_exit():
    W, H = 512, 224
    im = Image.new("RGB", (W, H), (22, 26, 24))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, W - 10, H - 10], outline=(180, 185, 182), width=6)
    draw_centered(dr, "EXIT", 44, W, load_font(120, True), (242, 62, 52))
    save_rgba(im, "pkrw_sign_exit.png")


def gen_art_parker():
    """Framed architectural heritage art honoring Winifred & Frieda Parker + Purdue Bell Tower."""
    W, H = 1600, 1060
    im = Image.new("RGB", (W, H), (242, 238, 228))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=(42, 36, 30), width=10)
    dr.rectangle([58, 58, W - 58, H - 58], outline=(194, 168, 114), width=5)
    # Stylized geometric modern campus artwork (Purdue Bell Tower + Brick & Gold geometry)
    dr.rectangle([120, 120, W - 120, 740], fill=(32, 46, 68))
    dr.rectangle([120, 560, W - 120, 740], fill=(64, 98, 66))
    # Sun & warm sunset band
    dr.rectangle([120, 440, W - 120, 560], fill=(198, 152, 92))
    # Bell Tower silhouette
    cx = W // 2
    dr.rectangle([cx - 62, 220, cx + 62, 650], fill=(154, 68, 48))
    dr.rectangle([cx - 46, 170, cx + 46, 220], fill=(214, 204, 184))
    dr.polygon([(cx - 56, 170), (cx + 56, 170), (cx, 128)], fill=(48, 52, 58))
    for wy in (270, 340, 410, 480):
        dr.rectangle([cx - 18, wy, cx + 18, wy + 40], fill=(246, 228, 176))
    # Flanking modern brick blocks
    dr.rectangle([220, 400, 560, 650], fill=(138, 62, 46))
    dr.rectangle([1040, 400, 1380, 650], fill=(138, 62, 46))
    for bx in range(250, 540, 58):
        for by in (430, 500, 570):
            dr.rectangle([bx, by, bx + 28, by + 44], fill=(210, 224, 236))
    for bx in range(1070, 1360, 58):
        for by in (430, 500, 570):
            dr.rectangle([bx, by, bx + 28, by + 44], fill=(210, 224, 236))
    draw_centered(dr, "PURDUE UNIVERSITY  •  THIRD STREET RESIDENCES", 790, W, load_serif(58, True), (36, 32, 28))
    draw_centered(dr, "WINIFRED PARKER HALL  •  WEST LAFAYETTE, INDIANA", 890, W, load_font(42, False), (118, 96, 58))
    save_rgba(im.resize((800, 530), Image.Resampling.LANCZOS), "pkrw_art_parker.png")


def gen_display_screen():
    """Bright Purdue Learning Studio / Lounge presentation display."""
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), (242, 245, 248))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 136], fill=(24, 24, 26))
    dr.rectangle([0, 136, W, 152], fill=(207, 185, 145))
    dr.text((64, 38), "PURDUE UNIVERSITY  |  WINIFRED PARKER LEARNING COMMONS", font=load_font(44, True), fill=(248, 245, 236))
    # Dashboard cards
    cards = [("ENGINEERING DESIGN", (36, 86, 138)), ("RESIDENTIAL EVENTS", (142, 64, 46)), ("STUDY ROOMS OPEN", (36, 112, 78))]
    for i, (ttl, col) in enumerate(cards):
        x0 = 64 + i * 504
        dr.rectangle([x0, 200, x0 + 464, 820], fill=(255, 255, 255), outline=(200, 206, 214), width=4)
        dr.rectangle([x0, 200, x0 + 464, 288], fill=col)
        dr.text((x0 + 28, 224), ttl, font=load_font(34, True), fill=(255, 255, 255))
        for k in range(5):
            bw = 180 + ((i * 73 + k * 59) % 210)
            dr.rectangle([x0 + 36, 340 + k * 84, x0 + 36 + bw, 388 + k * 84], fill=col)
    save_rgba(im.resize((800, 450), Image.Resampling.LANCZOS), "pkrw_display_screen.png")


def main():
    gen_brick()
    gen_limestone()
    gen_tpo_roof()
    gen_paver_charcoal()
    gen_terrazzo()
    gen_wood("pkrw_walnut.png", (86, 56, 36), (62, 38, 24), 1106)
    gen_wood("pkrw_oak_floor.png", (186, 148, 102), (156, 118, 76), 1107)
    gen_carpet("pkrw_corridor_carpet.png", (54, 62, 74), (66, 76, 90), (144, 126, 92), 1108)
    gen_carpet("pkrw_lounge_rug.png", (212, 206, 194), (192, 184, 168), (186, 164, 122), 1109)
    gen_subway_tile()
    gen_ceramic_floor()
    gen_acoustic_ceiling()
    gen_sign_monument()
    gen_sign_starbucks()
    gen_menu_starbucks()
    gen_sign_market()
    gen_sign_lobby()
    gen_sign_exit()
    gen_art_parker()
    gen_display_screen()
    pngs = sorted(TEX_DIR.glob("*.png"))
    print(f"[PKRW] Generated {len(pngs)} packed-ready RGBA textures in {TEX_DIR}")


if __name__ == "__main__":
    main()
