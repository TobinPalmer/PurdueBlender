"""Generate all 29 crisp procedural RGBA textures for R226 The Caretaker's Cottage revision_r02.

Resolves R01-F04 (authentic 14-22 cm periodic seamless glacial fieldstone cobbles in warm sandy-buff
beaded mortar with ZERO tile seam), R01-F05 (8 distinct SAMARA panels, dedicated West Side Red Devils
panel, differentiated Race & Housing / Local Archives panels, rich 1903 Grand View Cemetery cartography,
open 3-ring binder spread, 'Please Do Not Touch' tent card), and R01-F07 (uniform periodic 3x6 subway tile).
"""
import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_the_caretaker_s_cottage_6b24af9/second_pass/revision_r02/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=False):
    candidates = (
        ["/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
        if bold else
        ["/System/Library/Fonts/Supplemental/Georgia.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"]
    )
    for c in candidates:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def save_rgba(img, name):
    img.convert("RGBA").save(OUT / name, "PNG", optimize=True)


# -----------------------------------------------------------------------------
# 1. AUTHENTIC PERIODIC SEAMLESS GLACIAL FIELDSTONE (14x14 ~14-22cm COBBLES!)
# -----------------------------------------------------------------------------
def gen_fieldstone_periodic():
    """Periodic 1024x1024 glacial-erratic cobble fieldstone + raised beaded mortar bump (ZERO seam!)."""
    W = 1024
    rng = random.Random(190302)
    NX, NY = 13, 13  # ~15-22 cm natural fieldstones at scale=0.45 -> 2.2m repeat / 13 = 17 cm!
    # Generate jittered periodic cell centers + natural glacial-erratic palette (matching S06 & S08!)
    palette = [
        (118, 114, 108),  # warm granite grey
        (96, 94, 92),     # medium slate grey
        (72, 74, 78),     # dark blue-grey granite
        (146, 134, 118),  # buff tan sandstone
        (134, 116, 96),   # warm ochre-tan erratic
        (158, 148, 134),  # pale warm limestone/quartz
        (124, 102, 88),   # subtle ironstone rust-taupe
        (86, 88, 92),     # charcoal-slate cobble
        (142, 138, 132),  # light grey granite
        (110, 100, 88),   # weathered brown-grey erratic
        (164, 152, 138),  # creamy feldspar cobble
        (64, 66, 70),     # deep basalt erratic
    ]
    pts = []
    cols = []
    # Build slightly coursed organic staggered grid (horizontally elongated cobbles like S06/S08!)
    for iy in range(NY):
        for ix in range(NX):
            ox = (ix + (0.5 if iy % 2 else 0.0) + rng.uniform(-0.32, 0.32)) % NX
            oy = (iy + rng.uniform(-0.28, 0.28)) % NY
            pts.append((ox / NX, oy / NY))
            base = palette[rng.randrange(len(palette))]
            dv = rng.randint(-12, 12)
            cols.append(tuple(max(32, min(220, c + dv)) for c in base))

    pts = np.array(pts, dtype=np.float32)  # (N, 2)
    cols = np.array(cols, dtype=np.float32)  # (N, 3)

    # Vectorized periodic nearest & 2nd-nearest Voronoi distance on 1024x1024 grid (chunked by rows)
    xs = np.linspace(0.0, 1.0, W, endpoint=False, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, W, endpoint=False, dtype=np.float32)
    albedo = np.zeros((W, W, 3), dtype=np.float32)
    bump = np.zeros((W, W), dtype=np.float32)

    # Organic subtle domain warp (periodic!) so cobble edges are naturally rounded/wavy, NEVER polygonal!
    gx, gy = np.meshgrid(xs, ys)
    warp_x = 0.008 * np.sin(2 * math.pi * (gy * 5.0 + gx * 2.0)) + 0.005 * np.cos(2 * math.pi * (gx * 7.0 - gy * 3.0))
    warp_y = 0.008 * np.cos(2 * math.pi * (gx * 5.0 + gy * 2.0)) + 0.005 * np.sin(2 * math.pi * (gy * 7.0 + gx * 4.0))
    wx = (gx + warp_x) % 1.0
    wy = (gy + warp_y) % 1.0

    # Slight horizontal anisotropy (stones ~1.22x wider than tall like real laid fieldstone!)
    aniso_y = 1.24
    mortar_col = np.array([154.0, 146.0, 134.0], dtype=np.float32)  # warm sandy-buff historic beaded mortar (S06/S08!)

    chunk = 64
    for r0 in range(0, W, chunk):
        r1 = min(W, r0 + chunk)
        px = wx[r0:r1, :, None]  # (C, W, 1)
        py = wy[r0:r1, :, None]
        dx = np.abs(px - pts[None, None, :, 0])
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(py - pts[None, None, :, 1])
        dy = np.minimum(dy, 1.0 - dy) * aniso_y
        dist = np.sqrt(dx * dx + dy * dy + 1e-9)  # (C, W, N)
        # Find top-2 smallest distances
        idx2 = np.argpartition(dist, 2, axis=2)[:, :, :2]
        d_pair = np.take_along_axis(dist, idx2, axis=2)
        order = np.argsort(d_pair, axis=2)
        i_min = np.take_along_axis(idx2, order[:, :, :1], axis=2)[:, :, 0]
        d1 = np.take_along_axis(d_pair, order[:, :, :1], axis=2)[:, :, 0]
        d2 = np.take_along_axis(d_pair, order[:, :, 1:2], axis=2)[:, :, 0]

        edge = d2 - d1  # 0 right at mortar joint!
        stone_col = cols[i_min]  # (C, W, 3)

        # Fine mineral speckle & rounded-cobble pillow shading (periodic noise!)
        ang_x = 2 * math.pi * gx[r0:r1]
        ang_y = 2 * math.pi * gy[r0:r1]
        grain = (
            np.sin(ang_x * 29.0 + ang_y * 17.0) * 6.0
            + np.cos(ang_x * 53.0 - ang_y * 41.0) * 5.0
            + np.sin(ang_x * 89.0 + ang_y * 71.0) * 4.0
        )
        # Subtle mineral variation inside each cobble
        cobble_shade = np.clip(0.86 + 0.24 * np.clip(edge / 0.032, 0.0, 1.0), 0.80, 1.08)
        sc = np.clip(stone_col * cobble_shade[:, :, None] + grain[:, :, None], 24, 232)

        # Crisp beaded mortar joint (joint half-width ~0.0085 -> ~1.8 cm real beaded mortar!)
        t_mortar = np.clip((edge - 0.0068) / 0.0038, 0.0, 1.0)
        m_grain = (np.sin(ang_x * 61.0 + ang_y * 59.0) * 5.0)
        mc = np.clip(mortar_col[None, None, :] + m_grain[:, :, None], 90, 210)
        # Dark recessed groove flanking raised beaded mortar ridge
        groove = np.exp(-((edge - 0.0072) / 0.0022) ** 2)
        blended = mc * (1.0 - t_mortar[:, :, None]) + sc * t_mortar[:, :, None]
        blended = blended * (1.0 - 0.16 * groove[:, :, None])
        albedo[r0:r1] = blended

        # Bump height: rounded pillow cobbles high, recessed groove low, center mortar bead raised!
        bead = np.exp(-(edge / 0.0040) ** 2) * 0.42
        pillow = np.clip(edge / 0.026, 0.0, 1.0) ** 0.55
        bval = np.clip(0.22 + 0.72 * pillow * t_mortar + bead * (1.0 - t_mortar) + grain * 0.006, 0.0, 1.0)
        bump[r0:r1] = bval * 255.0

    # Add subtle periodic micro-grain
    rng_np = np.random.default_rng(1903)
    noise = rng_np.normal(0.0, 3.5, (W, W, 1)).astype(np.float32)
    albedo = np.clip(albedo + noise, 18, 240).astype(np.uint8)
    bump_u8 = np.clip(bump, 0, 255).astype(np.uint8)
    save_rgba(Image.fromarray(albedo, "RGB"), "COTT_Fieldstone_Albedo.png")
    save_rgba(Image.fromarray(bump_u8, "L").convert("RGB"), "COTT_Fieldstone_Bump.png")


# -----------------------------------------------------------------------------
# 2. PERIODIC UNIFORM 3x6 OFF-WHITE SUBWAY TILE (R01-F07 FIXED!)
# -----------------------------------------------------------------------------
def gen_subway_tile_periodic():
    """Exact periodic 512x512 3x6 glossy off-white subway tile with 100% uniform horizontal grout lines!"""
    W = 512
    rows, cols = 8, 4
    rh, cw = W // rows, W // cols  # exact integers: 64 px tall x 128 px wide (exact 1:2 3x6 ratio!)
    img = Image.new("RGB", (W, W), (210, 208, 204))  # soft light-grey grout
    dr = ImageDraw.Draw(img)
    rng = random.Random(2024)
    g = 3  # exact 3px grout line on every row & column (periodic!)
    for r in range(rows):
        y0 = r * rh
        shift = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + shift
            v = rng.randint(241, 248)
            col = (v, v - 1, v - 3)
            # Draw tile inset by g on bottom and right so horizontal & vertical grout lines are 100% uniform!
            dr.rectangle([x0 + 1, y0 + 1, x0 + cw - g, y0 + rh - g], fill=col)
            # Subtle kiln highlight bevel on top/left edge
            dr.line([x0 + 2, y0 + 2, x0 + cw - g - 1, y0 + 2], fill=(252, 251, 249), width=1)
    save_rgba(img, "COTT_Subway_Tile.png")


# -----------------------------------------------------------------------------
# 3. COPY UNCHANGED HIGH-QUALITY ARCHITECTURAL TEXTURES FROM r01 (OR REGENERATE)
# -----------------------------------------------------------------------------
def copy_verified_r01_textures():
    """Copy already-verified crisp r01 base textures (terracotta, limestone, ash, beadboard, rug, geo fabric, plaque, grandview, whiteboard, last scrap)."""
    r01_dir = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_the_caretaker_s_cottage_6b24af9/second_pass/revision_r01/textures")
    keep = [
        "COTT_Terracotta_Tile_Albedo.png",
        "COTT_Terracotta_Tile_Bump.png",
        "COTT_Bedford_Limestone.png",
        "COTT_Blonde_Ash_Floor.png",
        "COTT_White_Beadboard.png",
        "COTT_Oriental_Rug.png",
        "COTT_Chair_Geo_Fabric.png",
        "COTT_Dedication_Plaque.png",
        "COTT_GrandView_Walk_Sign.png",
        "COTT_Comment_Whiteboard.png",
        "COTT_Exhibit_Last_Scrap.png",
    ]
    for name in keep:
        Image.open(r01_dir / name).convert("RGBA").save(OUT / name, "PNG", optimize=True)


# -----------------------------------------------------------------------------
# 4. 8 DISTINCT FRANK LLOYD WRIGHT SAMARA EXHIBIT PLAQUES (R01-F05!)
# -----------------------------------------------------------------------------
def draw_plaque_shell(W, H, title, subtitle, accent_col):
    img = Image.new("RGB", (W, H), (248, 246, 241))
    dr = ImageDraw.Draw(img)
    # Crisp museum border & 4 corner chrome standoff dots
    dr.rectangle([10, 10, W - 11, H - 11], outline=(218, 212, 200), width=3)
    dr.rectangle([28, 30, W - 29, 40], fill=accent_col)
    for cx, cy in [(26, 26), (W - 26, 26), (26, H - 26), (W - 26, H - 26)]:
        dr.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(182, 185, 190), outline=(120, 124, 130), width=2)
    f_t = get_font(24, bold=True)
    f_s = get_font(15, bold=False)
    dr.text((34, 52), title, fill=(38, 32, 28), font=f_t)
    dr.text((34, 84), subtitle, fill=(108, 96, 86), font=f_s)
    dr.line([34, 110, W - 34, 110], fill=(205, 198, 186), width=2)
    return img, dr


def draw_body_lines(dr, x, y, lines, col=(62, 56, 50), size=14, lh=21):
    f = get_font(size, bold=False)
    for i, ln in enumerate(lines):
        dr.text((x, y + i * lh), ln, fill=col, font=f)


def gen_8_distinct_samara_plaques():
    W, H = 512, 640
    # 1. Exterior Usonian Elevation
    img, dr = draw_plaque_shell(W, H, "FRANK LLOYD WRIGHT'S SAMARA", "1301 Woodland Ave  |  1954-1956", (168, 52, 38))
    dr.rectangle([38, 128, W - 38, 380], fill=(225, 236, 242), outline=(180, 174, 162), width=2)
    dr.rectangle([38, 320, W - 38, 380], fill=(116, 148, 88))
    dr.rectangle([72, 230, 440, 250], fill=(154, 96, 58))  # cantilevered Usonian roof
    dr.rectangle([94, 250, 418, 322], fill=(166, 98, 60))  # Philippine mahogany wall
    dr.rectangle([160, 256, 336, 318], fill=(196, 218, 224), outline=(92, 54, 34), width=3)  # window wall
    for mx in range(188, 332, 28):
        dr.line([mx, 256, mx, 318], fill=(92, 54, 34), width=2)
    dr.rectangle([346, 206, 396, 322], fill=(156, 62, 46))  # brick chimney mass
    dr.rectangle([72, 322, 440, 336], fill=(154, 48, 38))   # Cherokee red terrace
    draw_body_lines(dr, 38, 405, [
        "Commissioned by Purdue professor Dr. John",
        "Christian and Catherine Christian in 1954,",
        "SAMARA is one of America's most complete",
        "Usonian homes designed by Frank Lloyd Wright.",
        "Every element - from roof fascia to chairs -",
        "reflects Wright's organic architecture.",
    ])
    save_rgba(img, "COTT_SAMARA_01.png")

    # 2. Usonian 4-ft Grid Floor Plan
    img, dr = draw_plaque_shell(W, H, "THE 4-FOOT USONIAN GRID", "Architectural Plan & Cherokee Red Floor", (142, 46, 36))
    dr.rectangle([38, 128, W - 38, 395], fill=(244, 236, 222), outline=(170, 158, 142), width=2)
    for gx in range(58, W - 38, 26):
        dr.line([gx, 128, gx, 395], fill=(224, 208, 192), width=1)
    for gy in range(148, 395, 26):
        dr.line([38, gy, W - 38, gy], fill=(224, 208, 192), width=1)
    # Scored red concrete floor & room zones
    dr.rectangle([72, 168, 272, 312], fill=(178, 72, 58), outline=(74, 46, 34), width=3)   # Living / Music
    dr.rectangle([272, 168, 434, 254], fill=(214, 178, 142), outline=(74, 46, 34), width=3) # Bedrooms
    dr.rectangle([272, 254, 380, 342], fill=(196, 152, 114), outline=(74, 46, 34), width=3) # Kitchen / Entry
    dr.rectangle([72, 312, 272, 368], fill=(142, 166, 116), outline=(74, 46, 34), width=2)  # Sunken Lanai Terrace
    dr.text((112, 228), "LIVING & MUSIC", fill=(252, 246, 238), font=get_font(14, True))
    dr.text((302, 202), "BEDROOMS", fill=(62, 42, 30), font=get_font(13, True))
    dr.text((284, 290), "WORKSPACE", fill=(62, 42, 30), font=get_font(12, True))
    draw_body_lines(dr, 38, 416, [
        "Laid out on a strict 4-foot square module,",
        "radiant-heated Cherokee red concrete floors",
        "anchor the home into its Woodland Ave hill.",
        "Board-and-batten Philippine mahogany walls",
        "open onto the sunlit south garden terrace.",
    ])
    save_rgba(img, "COTT_SAMARA_02.png")

    # 3. Winged-Seed Samara Perforated Clerestory Motif
    img, dr = draw_plaque_shell(W, H, "THE WINGED-SEED MOTIF", "Pine Samara Clerestory & Fascia Pattern", (134, 86, 48))
    dr.rectangle([38, 128, W - 38, 382], fill=(146, 86, 52), outline=(88, 52, 30), width=3)
    # Geometric winged pine-seed samara clerestory frieze
    for k in range(4):
        cx = 92 + k * 108
        dr.polygon([(cx, 170), (cx + 38, 222), (cx, 254), (cx - 38, 222)], fill=(246, 238, 214))
        dr.polygon([(cx, 260), (cx + 24, 316), (cx, 344), (cx - 24, 316)], fill=(238, 214, 178))
        dr.rectangle([cx - 6, 152, cx + 6, 358], fill=(94, 52, 30))
    draw_body_lines(dr, 38, 404, [
        "Wright named the house SAMARA after the",
        "winged pine seeds native to the property.",
        "This geometric diamond-wing motif repeats",
        "across perforated clerestory boards, living",
        "room rug borders, and dining chair backs.",
    ])
    save_rgba(img, "COTT_SAMARA_03.png")

    # 4. Wright-Designed Mahogany Furniture & Green Hassock
    img, dr = draw_plaque_shell(W, H, "WRIGHT-DESIGNED FURNITURE", "Philippine Mahogany Chair & Hassock", (58, 108, 54))
    dr.rectangle([38, 128, W - 38, 388], fill=(242, 238, 228), outline=(180, 172, 160), width=2)
    # Tall-back Wright dining chair illustration
    dr.rectangle([120, 168, 148, 354], fill=(132, 62, 38))   # tall back stile
    dr.rectangle([148, 168, 206, 276], fill=(154, 78, 48), outline=(92, 42, 24), width=2)
    dr.rectangle([120, 276, 228, 302], fill=(176, 54, 42))   # Cherokee red cushion
    dr.rectangle([120, 302, 228, 316], fill=(122, 56, 34))
    dr.rectangle([206, 316, 224, 354], fill=(122, 56, 34))
    # Green hassock/ottoman illustration
    dr.rectangle([292, 294, 404, 336], fill=(82, 134, 52), outline=(54, 88, 34), width=2)
    dr.rectangle([300, 336, 396, 354], fill=(132, 62, 38))
    draw_body_lines(dr, 38, 410, [
        "The Christians completed all 40 of Wright's",
        "custom designs over fifty years - including",
        "the iconic mahogany dining chairs and low",
        "green wool hassocks shown in the display",
        "vitrine directly beneath this exhibit.",
    ])
    save_rgba(img, "COTT_SAMARA_04.png")

    # 5. Material Palette: Mahogany, Brick & Cherokee Red
    img, dr = draw_plaque_shell(W, H, "ORGANIC MATERIAL PALETTE", "Mahogany, Brick & Mitered Corner Glass", (138, 72, 46))
    swatches = [
        ((152, 82, 50), "Philippine Mahogany", "Board & batten paneling"),
        ((158, 60, 44), "Cherokee Red Concrete", "Scored 4x4 radiant floor"),
        ((144, 72, 56), "Indiana Wire-Cut Brick", "Hearth & chimney core"),
        ((78, 128, 56), "Botanical Wool Tweed", "Living room upholstery"),
    ]
    for i, (col, nm, desc) in enumerate(swatches):
        y = 132 + i * 64
        dr.rectangle([42, y, 124, y + 50], fill=col, outline=(80, 74, 68), width=2)
        dr.text((140, y + 6), nm, fill=(40, 34, 28), font=get_font(16, True))
        dr.text((140, y + 28), desc, fill=(102, 92, 82), font=get_font(13, False))
    draw_body_lines(dr, 38, 408, [
        "Wright limited SAMARA to honest natural",
        "materials left unpainted so grain, clay,",
        "and light age harmoniously with Indiana's",
        "changing seasons around Woodland Avenue.",
    ])
    save_rgba(img, "COTT_SAMARA_05.png")

    # 6. Woodland Ave Garden & Landscape Design
    img, dr = draw_plaque_shell(W, H, "WRIGHT'S LANDSCAPE PLAN", "Woodland Avenue Site & Sunken Garden", (74, 118, 68))
    dr.rectangle([38, 128, W - 38, 384], fill=(214, 228, 198), outline=(140, 158, 126), width=2)
    dr.arc([60, 150, 440, 440], 190, 350, fill=(156, 148, 132), width=16)  # curved Woodland Ave
    dr.rectangle([162, 206, 330, 274], fill=(166, 62, 46), outline=(88, 38, 28), width=3)
    for tx, ty, tr in [(94, 190, 28), (118, 284, 22), (382, 212, 30), (394, 308, 24), (240, 330, 20)]:
        dr.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=(82, 126, 62), outline=(56, 88, 42), width=2)
    draw_body_lines(dr, 38, 406, [
        "Positioned near Purdue's campus in West",
        "Lafayette, SAMARA integrates native pines,",
        "flowering crabapples, brick garden walls,",
        "and a sheltered terrace overlooking lawns.",
    ])
    save_rgba(img, "COTT_SAMARA_06.png")

    # 7. National Historic Landmark Preservation
    img, dr = draw_plaque_shell(W, H, "NATIONAL HISTORIC LANDMARK", "Designated 2015  |  Indiana Landmarks", (48, 72, 108))
    dr.ellipse([164, 144, 348, 328], fill=(42, 62, 92), outline=(196, 162, 82), width=6)
    dr.ellipse([178, 158, 334, 314], outline=(230, 204, 132), width=2)
    dr.text((208, 198), "NATIONAL", fill=(246, 232, 186), font=get_font(18, True))
    dr.text((206, 224), "HISTORIC", fill=(246, 232, 186), font=get_font(18, True))
    dr.text((196, 250), "LANDMARK", fill=(246, 232, 186), font=get_font(18, True))
    dr.text((232, 282), "2015", fill=(224, 192, 114), font=get_font(16, True))
    draw_body_lines(dr, 38, 360, [
        "Recognized by the U.S. Department of the",
        "Interior in 2015, SAMARA underwent a full",
        "$2 million museum restoration completed",
        "in 2023 by Indiana Landmarks and the",
        "John E. Christian Family Memorial Trust.",
    ])
    save_rgba(img, "COTT_SAMARA_07.png")

    # 8. Dr. John & Catherine Christian Legacy
    img, dr = draw_plaque_shell(W, H, "THE CHRISTIAN STEWARDSHIP", "Five Decades of Community Hospitality", (118, 74, 52))
    dr.rectangle([42, 134, W - 42, 368], fill=(236, 228, 214), outline=(168, 156, 140), width=2)
    # Timeline milestones
    milestones = [
        ("1954", "Initial visit to Taliesin & Wright commission"),
        ("1956", "Family moves into completed Usonian home"),
        ("1992", "Listed on National Register of Historic Places"),
        ("2015", "Designated National Historic Landmark"),
        ("2024", "Featured exhibit at Caretaker's Cottage"),
    ]
    for i, (yr, desc) in enumerate(milestones):
        ym = 154 + i * 40
        dr.rectangle([58, ym, 118, ym + 26], fill=(148, 56, 42))
        dr.text((66, ym + 4), yr, fill=(252, 246, 238), font=get_font(14, True))
        dr.text((130, ym + 5), desc, fill=(52, 44, 38), font=get_font(13, False))
    draw_body_lines(dr, 38, 396, [
        "Dr. John Christian welcomed thousands of",
        "Purdue students, architects, and West",
        "Lafayette neighbors to experience Wright's",
        "vision firsthand until his passing at 98.",
    ])
    save_rgba(img, "COTT_SAMARA_08.png")


# -----------------------------------------------------------------------------
# 5. DEDICATED WEST SIDE RED DEVILS & DIFFERENTIATED GALLERY PANELS (R01-F05!)
# -----------------------------------------------------------------------------
def gen_gallery_and_heritage_panels():
    # A. Dedicated West Side Red Devils Plaque (replaces reused SAMARA plaque in West Gallery!)
    W, H = 512, 640
    img, dr = draw_plaque_shell(W, H, "WEST SIDE RED DEVILS", "West Lafayette Jr/Sr High Athletics", (156, 26, 32))
    dr.rectangle([38, 128, W - 38, 370], fill=(142, 24, 30), outline=(92, 18, 22), width=3)
    # Crisp vintage crimson-and-grey pennant & jersey emblem
    dr.polygon([(78, 168), (434, 246), (78, 324)], fill=(224, 222, 218), outline=(88, 18, 22), width=3)
    dr.text((100, 224), "WEST SIDE", fill=(142, 24, 30), font=get_font(32, True))
    dr.text((102, 264), "RED DEVILS  1909", fill=(62, 58, 56), font=get_font(15, True))
    draw_body_lines(dr, 38, 394, [
        "Celebrating over a century of West Side",
        "High School pride - state championship",
        "football, basketball, swimming, and track",
        "memorabilia donated by West Lafayette",
        "alumni and showcased in this gallery.",
    ])
    save_rgba(img, "COTT_Exhibit_RedDevils.png")

    # B. West Side Heritage Framed Panel (crimson banner + school history timeline)
    W2, H2 = 768, 1024
    img = Image.new("RGB", (W2, H2), (246, 242, 232))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, W2, 168], fill=(138, 26, 32))
    dr.text((48, 38), "WEST SIDE HERITAGE", fill=(252, 248, 240), font=get_font(44, True))
    dr.text((50, 98), "SCHOOLS, NEIGHBORHOODS & CIVIC LIFE  |  1888 - 2024", fill=(236, 214, 206), font=get_font(20, False))
    # Illustrated vintage brick schoolhouse & football field strip
    dr.rectangle([48, 208, W2 - 48, 540], fill=(222, 232, 238), outline=(140, 134, 122), width=3)
    dr.rectangle([48, 468, W2 - 48, 540], fill=(82, 132, 68))
    dr.rectangle([128, 304, 640, 472], fill=(158, 66, 52), outline=(92, 38, 30), width=3)
    dr.polygon([(112, 304), (384, 234), (656, 304)], fill=(68, 72, 78))
    for wx in range(164, 610, 64):
        dr.rectangle([wx, 336, wx + 36, 404], fill=(226, 238, 246), outline=(242, 238, 228), width=3)
    dr.rectangle([344, 388, 424, 472], fill=(238, 230, 212), outline=(96, 62, 40), width=3)
    draw_body_lines(dr, 54, 578, [
        "From the founding of Morton School and West Lafayette",
        "High School to Happy Hollow Park and the Chauncey",
        "Village business district, generations of families",
        "built a vibrant university-town community west of",
        "the Wabash River.",
        "",
        "Artifact highlights on view in the adjacent vitrine",
        "include historic championship trophies, game programs,",
        "and alumni photographs curated by WLPL Archives.",
    ], size=24, lh=38)
    save_rgba(img, "COTT_Exhibit_WestSide_Heritage.png")

    # C. Differentiated "RACE AND HOUSING IN WEST LAFAYETTE" (Historic Plat Map + Data Bars!)
    img = Image.new("RGB", (W2, H2), (247, 244, 236))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, W2, 174], fill=(38, 48, 62))
    dr.text((46, 34), "RACE AND HOUSING", fill=(248, 244, 234), font=get_font(44, True))
    dr.text((48, 96), "IN WEST LAFAYETTE  |  COMMUNITY HISTORY PROJECT", fill=(214, 198, 168), font=get_font(20, False))
    # Historic subdivision grid diagram
    dr.rectangle([48, 210, W2 - 48, 560], fill=(234, 226, 208), outline=(146, 136, 120), width=3)
    for gx in range(88, W2 - 48, 56):
        dr.line([gx, 210, gx, 560], fill=(198, 188, 170), width=2)
    for gy in range(250, 560, 56):
        dr.line([48, gy, W2 - 48, gy], fill=(198, 188, 170), width=2)
    dr.rectangle([144, 266, 368, 434], fill=(184, 96, 74), outline=(94, 48, 36), width=3)
    dr.rectangle([424, 322, 648, 490], fill=(92, 124, 148), outline=(48, 68, 84), width=3)
    dr.text((168, 336), "1920s-1950s PLATS", fill=(252, 248, 240), font=get_font(20, True))
    dr.text((448, 392), "POST-1968 REFORM", fill=(252, 248, 240), font=get_font(20, True))
    draw_body_lines(dr, 54, 596, [
        "Collaborative research documenting neighborhood",
        "development, student housing access, and civic",
        "advocacy across Greater Lafayette from 1910 to 1980.",
        "",
        "Curated with Purdue University History faculty and",
        "the West Lafayette Public Library Local History Center.",
    ], size=24, lh=38)
    save_rgba(img, "COTT_Exhibit_Race_Housing.png")

    # D. Differentiated "WEST LAFAYETTE LOCAL ARCHIVES" (Archival Timeline + Historic Deed Facsimile!)
    img = Image.new("RGB", (W2, H2), (248, 245, 238))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, W2, 174], fill=(74, 54, 40))
    dr.text((46, 34), "LOCAL ARCHIVES", fill=(250, 246, 238), font=get_font(44, True))
    dr.text((48, 96), "PRESERVING WEST LAFAYETTE'S DOCUMENTARY HERITAGE", fill=(228, 212, 186), font=get_font(19, False))
    # Twin sepia archival document cards
    dr.rectangle([58, 218, 364, 560], fill=(238, 228, 204), outline=(146, 130, 108), width=3)
    dr.rectangle([404, 218, 710, 560], fill=(232, 224, 206), outline=(146, 130, 108), width=3)
    dr.text((84, 244), "1903 CEMETERY LEDGER", fill=(78, 56, 38), font=get_font(19, True))
    for ly in range(290, 530, 28):
        dr.line([84, ly, 338, ly], fill=(168, 152, 128), width=2)
    dr.text((434, 244), "1968 FAIR HOUSING", fill=(78, 56, 38), font=get_font(19, True))
    dr.rectangle([438, 294, 676, 424], fill=(122, 136, 114), outline=(78, 86, 72), width=2)
    dr.text((464, 348), "CIVIC ARCHIVE", fill=(248, 244, 234), font=get_font(22, True))
    for ly in range(452, 536, 26):
        dr.line([434, ly, 680, ly], fill=(168, 152, 128), width=2)
    draw_body_lines(dr, 54, 598, [
        "Explore digitized West Lafayette city directories,",
        "Grand View Cemetery lot books, oral histories,",
        "and historic neighborhood photographs right here",
        "in the restored 1903 Caretaker's Cottage.",
    ], size=24, lh=38)
    save_rgba(img, "COTT_Exhibit_Racial_Covenants.png")

    # E. Rich Vintage 1903 Grand View Cemetery Cartography Map (R01-F05!)
    WM, HM = 1024, 768
    img = Image.new("RGB", (WM, HM), (238, 228, 204))
    dr = ImageDraw.Draw(img)
    # Ornate double cartographic border
    dr.rectangle([22, 22, WM - 23, HM - 23], outline=(76, 56, 38), width=4)
    dr.rectangle([34, 34, WM - 35, HM - 35], outline=(112, 88, 62), width=2)
    dr.text((62, 54), "PLAN OF GRAND VIEW CEMETERY — WEST LAFAYETTE, INDIANA", fill=(62, 44, 28), font=get_font(22, True))
    dr.text((64, 88), "Surveyed for the Grand View Cemetery Association  |  1903  |  Scale: 1 inch = 100 feet", fill=(108, 86, 62), font=get_font(15, False))
    dr.line([54, 116, WM - 54, 116], fill=(122, 98, 72), width=2)
    # Subtle surveyed grid lines
    for gx in range(84, WM - 54, 60):
        dr.line([gx, 126, gx, HM - 56], fill=(224, 212, 186), width=1)
    for gy in range(156, HM - 56, 60):
        dr.line([54, gy, WM - 54, gy], fill=(224, 212, 186), width=1)
    # Green landscaped cemetery sections with subtle lot subdivisions
    sections = [
        ((196, 152, 412, 332), "SEC. A", 274, 200), ((436, 152, 684, 312), "SEC. B", 530, 184), ((708, 152, 928, 336), "SEC. C", 788, 224),
        ((244, 362, 464, 526), "SEC. D", 326, 448), ((488, 338, 712, 520), "SEC. E", 572, 424), ((736, 362, 928, 542), "SEC. F", 808, 456),
        ((312, 554, 616, 686), "SEC. G", 434, 610), ((644, 566, 928, 686), "SEC. H", 734, 616),
    ]
    for (x0, y0, x1, y1), lbl, tx, ty in sections:
        dr.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(222, 224, 194), outline=(124, 112, 86), width=2)
        for lx in range(x0 + 28, x1 - 16, 28):
            dr.line([lx, y0 + 14, lx, y1 - 14], fill=(204, 202, 174), width=1)
        for ly in range(y0 + 28, y1 - 16, 28):
            dr.line([x0 + 14, ly, x1 - 14, ly], fill=(204, 202, 174), width=1)
    # Curving cemetery drives, central roundabout & Salisbury Street!
    dr.line([112, 134, 268, 696], fill=(142, 120, 92), width=14)
    dr.text((58, 424), "SALISBURY ST.", fill=(74, 54, 36), font=get_font(14, True))
    dr.arc([168, 224, 888, 744], 195, 345, fill=(146, 124, 94), width=10)
    dr.arc([284, 340, 824, 712], 190, 340, fill=(154, 132, 102), width=8)
    dr.ellipse([438, 304, 514, 380], fill=(208, 214, 182), outline=(128, 106, 78), width=5)
    for (x0, y0, x1, y1), lbl, tx, ty in sections:
        dr.text((tx, ty), lbl, fill=(78, 64, 44), font=get_font(17, True))
    # Highlighted Caretaker's Cottage (1903 Lodge) footprint marker!
    dr.rectangle([188, 526, 248, 578], fill=(172, 56, 42), outline=(74, 26, 20), width=3)
    dr.text((66, 594), "CARETAKER'S", fill=(142, 42, 32), font=get_font(15, True))
    dr.text((66, 614), "COTTAGE (1903)", fill=(142, 42, 32), font=get_font(15, True))
    # Ornate Compass Rose in bottom right
    cx, cy = 892, 624
    dr.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=(242, 234, 214), outline=(88, 66, 46), width=2)
    dr.polygon([(cx, cy - 32), (cx + 8, cy), (cx, cy + 32), (cx - 8, cy)], fill=(88, 64, 44))
    dr.polygon([(cx - 30, cy), (cx, cy - 7), (cx + 30, cy), (cx, cy + 7)], fill=(138, 112, 82))
    dr.text((cx - 7, cy - 54), "N", fill=(62, 44, 28), font=get_font(16, True))
    save_rgba(img, "COTT_Cemetery_1903_Map.png")

    # F. "Please Do Not Touch" Vitrine Museum Tent Card (S14!)
    img = Image.new("RGB", (256, 160), (248, 244, 234))
    dr = ImageDraw.Draw(img)
    dr.rectangle([8, 8, 247, 151], outline=(112, 92, 72), width=3)
    dr.text((48, 34), "PLEASE", fill=(146, 42, 32), font=get_font(30, True))
    dr.text((28, 76), "DO NOT TOUCH", fill=(42, 36, 32), font=get_font(24, True))
    dr.text((46, 116), "ARCHIVAL ARTIFACT", fill=(110, 96, 82), font=get_font(14, False))
    save_rgba(img, "COTT_Please_Do_Not_Touch.png")

    # G. Open 3-Ring Archival Binder Spread for Central Walnut Lectern (R01-F05!)
    WB, HB = 512, 384
    img = Image.new("RGB", (WB, HB), (52, 42, 34))  # dark binder cover border
    dr = ImageDraw.Draw(img)
    # Left & Right cream archival pages
    dr.rectangle([16, 14, WB // 2 - 8, HB - 14], fill=(248, 244, 234), outline=(210, 202, 188), width=2)
    dr.rectangle([WB // 2 + 8, 14, WB - 16, HB - 14], fill=(248, 244, 234), outline=(210, 202, 188), width=2)
    # Left page: SAMARA historic photo & caption
    dr.text((34, 28), "SAMARA ARCHIVE", fill=(138, 46, 36), font=get_font(16, True))
    dr.rectangle([34, 58, 224, 182], fill=(214, 224, 230), outline=(146, 138, 126), width=2)
    dr.rectangle([50, 112, 208, 128], fill=(142, 82, 48))
    dr.rectangle([62, 128, 196, 168], fill=(166, 98, 60))
    for ly in range(202, 348, 20):
        dr.line([34, ly, 224, ly], fill=(154, 146, 134), width=2)
    # Right page: Wright correspondence & floor plan sketch
    dr.text((282, 28), "JOHN CHRISTIAN NOTES", fill=(48, 42, 36), font=get_font(14, True))
    for ly in range(62, 210, 20):
        dr.line([282, ly, 476, ly], fill=(154, 146, 134), width=2)
    dr.rectangle([282, 228, 476, 344], fill=(236, 226, 206), outline=(156, 142, 122), width=2)
    dr.rectangle([304, 250, 404, 316], fill=(176, 74, 58))
    # 3 silver binder rings right down the center gutter
    for ry in (86, 192, 298):
        dr.rectangle([WB // 2 - 14, ry - 6, WB // 2 + 14, ry + 6], fill=(186, 190, 196), outline=(92, 96, 102), width=2)
    save_rgba(img, "COTT_Lectern_Open_Binder.png")


if __name__ == "__main__":
    copy_verified_r01_textures()
    gen_fieldstone_periodic()
    gen_subway_tile_periodic()
    gen_8_distinct_samara_plaques()
    gen_gallery_and_heritage_panels()
    pngs = sorted(OUT.glob("*.png"))
    print(f"[OK] Generated {len(pngs)} RGBA textures in {OUT}")
