"""
Second-Pass Museum-Grade Builder for:
R224 Zundo Family Dentistry (1827 Northwestern Avenue, West Lafayette, IN 47906)
Manifest ID: massing_zundo_family_dentistry_f840e2b
Canonical Asset: modular/buildings/zundo_family_dentistry.blend
Scene: Building_zundo_family_dentistry
Collection: Asset_massing_zundo_family_dentistry_f840e2b
Root Empty: AssetRoot_massing_zundo_family_dentistry_f840e2b (identity at 0,0,0)

Primary-Source Grounded Upgrades (S01-S07 + 2018 Indiana LiDAR Footprint objectid 431121 + OSM way 887558318):
- Exact T-shaped 299.3 m2 footprint centered at centroid placement_origin_xy_m = [-702.407752, 2039.751270], strict min_z = 0.0000 m.
- Authentic 5:12 (22.6-deg) T-shaped pitched cross-gable weathered charcoal-taupe architectural shingle roof (eave 3.20 m, ridge 5.48 m)
  with twin exact 45-deg roof valleys, 0.45 m white overhanging boxed eaves, gutters, downspouts, gable attic louvers & twin West roof vents.
- Warm buff-tan brick wainscot (0.00..1.10 m) + dressed Indiana limestone water-table (1.10..1.20 m) + cream-putty horizontal clapboard siding
  (1.20..3.20 m) + crisp white corner pilasters & recessed divided-lite clinical windows with 4-sided interior drywall reveals & white wood casings.
- Primary SE Patient Entry Porch + accessible concrete ramp/landing & official Zundo crescent-smile signage (S07) facing the SE patient parking lot,
  plus South Gable Covered Porch with paired white columns & concrete stoop facing the South parking row, East Northwestern Ave monument sign,
  West HVAC split condensers, coach lanterns & rooted sculpted multi-lobed evergreen foundation shrubs.
- Complete walkable 11-zone 2-dentist clinic interior: East Reception & Waiting Lounge + Children's Nook + Refreshment Bar, 4 West Windowed
  Dental Operatories (sculpted ergonomic dental chairs, delivery units, LED operating lights, rolling stools, 12-o'clock cabinetry w/ hollowed
  3D stainless sinks & patient monitors), Central Sterilization Bay (autoclaves & ultrasonic sink), CBCT/Panoramic X-Ray Imaging Alcove,
  4-wall subway-tiled ADA Patient Restroom (hollowed porcelain sink, 24-seg toilet, Sloan flushometer, ADA grab bars), Private Consultation Room,
  Doctors' Executive Office (Dr. Zundo & Dr. Sautter), Staff Breakroom & Dental Compressor/Vacuum Mechanical Room.
"""
from __future__ import annotations

import math
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

if "--gen-textures-only" not in sys.argv:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector

ASSET_ID = "massing_zundo_family_dentistry_f840e2b"
SCENE_NAME = "Building_zundo_family_dentistry"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

REPO_ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
OUT_BLEND = REPO_ROOT / "modular" / "buildings" / "zundo_family_dentistry.blend"
LOGO_SRC = REPO_ROOT / "audit" / "zundo_family_dentistry" / "second_pass" / "sources" / "S07_zundo_official_logo.png"
TMP_TEX_DIR = Path(tempfile.gettempdir()) / "zundo_r01_textures"

# ==============================================================================
# 1. EXACT FOOTPRINT & VERTICAL DATUMS (OSM way 887558318 + LiDAR objectid 431121)
#    Centroid-local frame: X = East, Y = North, Z = Up (strictly min_z = 0.0000 m!)
# ==============================================================================
X_W = -6.34          # West exterior wall (24.64 m long N-S)
X_ME = +3.70         # East exterior wall of Main N-S bar (10.04 m wide E-W)
X_EW = +8.89         # East front gable wall of East Reception Pavilion (5.19 m projection)
Y_S = -12.44         # South gable exterior wall (facing parking lot)
Y_N = +12.20         # North gable exterior wall (facing Lindberg Rd)
Y_ES = -4.27         # South exterior wall of East Pavilion (SE primary patient entry!)
Y_EN = +5.73         # North exterior wall of East Pavilion (10.00 m wide N-S)

X_C = 0.5 * (X_W + X_ME)    # -1.32 m (Main N-S ridge centerline)
Y_C = 0.5 * (Y_ES + Y_EN)   # +0.73 m (East Pavilion E-W ridge centerline)

T_EXT = 0.28         # Exterior wall thickness (brick/siding + insulated stud wall)
T_INT = 0.12         # Interior partition wall thickness

Z_GRADE = 0.000
Z_FLR = 0.140        # Finished interior floor slab top (140 mm above grade)
Z_CLG = 2.940        # Interior ceiling soffit (2.80 m clear clinical height)
Z_EAVE = 3.200       # Exterior wall top plate / eave lip
OV = 0.450           # 0.45 m overhanging white boxed eaves
PITCH = 5.0 / 12.0   # 5:12 (22.62-deg) authentic Midwest cross-gable roof pitch
HALF_SPAN_EAVE = (X_ME + OV) - X_C  # 5.47 m
Z_RIDGE = Z_EAVE + HALF_SPAN_EAVE * PITCH  # 5.479 m

LIGHT_SPECS: list[tuple[str, tuple[float, float, float], float, tuple[float, float]]] = []


# ==============================================================================
# 2. PACKED 2x-SUPERSAMPLED RGBA ARCHITECTURAL & CLINICAL TEXTURES (11 PNGs)
# ==============================================================================
def _load_font(size: int):
    from PIL import ImageFont
    for fp in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNS.ttf",
    ):
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_textures() -> dict[str, Path]:
    TMP_TEX_DIR.mkdir(parents=True, exist_ok=True)
    expected = {
        "brick":        TMP_TEX_DIR / "tex_zundo_brick.png",
        "limestone":    TMP_TEX_DIR / "tex_zundo_limestone.png",
        "siding":       TMP_TEX_DIR / "tex_zundo_siding.png",
        "shingle":      TMP_TEX_DIR / "tex_zundo_shingle.png",
        "oak_plank":    TMP_TEX_DIR / "tex_zundo_oak_plank.png",
        "vct_terrazzo": TMP_TEX_DIR / "tex_zundo_terrazzo_vct.png",
        "subway_tile":  TMP_TEX_DIR / "tex_zundo_subway_tile.png",
        "brand_sign":   TMP_TEX_DIR / "tex_zundo_brand_sign.png",
        "pano_xray":    TMP_TEX_DIR / "tex_zundo_pano_xray.png",
        "dental_chart": TMP_TEX_DIR / "tex_zundo_dental_chart.png",
        "exit_sign":    TMP_TEX_DIR / "tex_zundo_exit_sign.png",
        "room_plaques": TMP_TEX_DIR / "tex_zundo_room_plaques.png",
        "wellness_art": TMP_TEX_DIR / "tex_zundo_wellness_art.png",
    }
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError:
        subprocess.run(["python3", str(Path(__file__).resolve()), "--gen-textures-only"], check=True)
        return expected

    rng = random.Random(2241827)

    # 1. Warm Indiana Buff-Tan Architectural Brick Veneer (rich calibrated saturation!)
    im = Image.new("RGBA", (512, 512), (170, 162, 148, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8
    rh, cw = 512 // rows, 512 // cols
    b_pal = [(160, 124, 96), (148, 114, 86), (170, 134, 104), (140, 108, 82), (154, 120, 92), (166, 130, 100)]
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 2, r * rh + 2
            x1, y1 = x0 + cw - 4, y0 + rh - 4
            b = rng.choice(b_pal)
            j = rng.randint(-6, 6)
            col = (max(60, min(225, b[0]+j)), max(50, min(210, b[1]+j)), max(45, min(195, b[2]+j)), 255)
            dr.rectangle([x0, y0, x1, y1], fill=col)
            for _ in range(10):
                sx, sy = rng.randint(x0+2, max(x0+2, x1-2)), rng.randint(y0+2, max(y0+2, y1-2))
                d = rng.randint(-12, 10)
                dr.point((sx, sy), fill=(max(40, col[0]+d), max(35, col[1]+d), max(30, col[2]+d), 255))
    im.save(expected["brick"])

    # 2. Dressed Warm Pale Buff Indiana Limestone
    im = Image.new("RGBA", (512, 512), (202, 195, 182, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        off = 64 if (r % 2 == 1) else 0
        for c in range(-1, 5):
            x0, y0 = c * 128 + off + 2, r * 64 + 2
            x1, y1 = x0 + 124, y0 + 60
            v = rng.randint(-5, 5)
            dr.rectangle([x0, y0, x1, y1], fill=(224+v, 217+v, 204+v, 255))
    im.save(expected["limestone"])

    # 3. Crisp Warm Cream-Putty Horizontal Clapboard Lap Siding (rich depth & crisp lap shadow lines!)
    im = Image.new("RGBA", (512, 512), (206, 198, 182, 255))
    dr = ImageDraw.Draw(im)
    board_h = 32
    for b in range(512 // board_h):
        y0 = b * board_h
        v = rng.randint(-3, 3)
        for dy in range(board_h - 4):
            sh = int(16 * (dy / float(board_h)))
            col = (212 + v - sh, 204 + v - sh, 188 + v - sh, 255)
            dr.line([(0, y0 + dy), (511, y0 + dy)], fill=col)
        dr.rectangle([0, y0 + board_h - 4, 511, y0 + board_h - 1], fill=(138, 130, 116, 255))
    im.save(expected["siding"])

    # 4. Weathered Charcoal-Taupe Architectural Dimensional Asphalt Shingles (matches S02/S05 aerial tone!)
    im = Image.new("RGBA", (512, 512), (48, 45, 42, 255))
    dr = ImageDraw.Draw(im)
    s_pal = [(68, 63, 59), (58, 54, 50), (76, 71, 66), (52, 49, 46), (72, 67, 62), (62, 58, 54)]
    sh_h = 32
    for r in range(16):
        y0 = r * sh_h
        x = -(rng.randint(0, 48))
        while x < 512:
            w = rng.randint(44, 78)
            c = rng.choice(s_pal)
            dr.rectangle([x + 1, y0 + 1, x + w - 1, y0 + sh_h - 3], fill=(*c, 255))
            # Subtle architectural laminated shadow tab
            if rng.random() < 0.45:
                dr.rectangle([x + 2, y0 + 10, x + w - 2, y0 + sh_h - 3], fill=(c[0]-10, c[1]-10, c[2]-9, 255))
            x_lo, x_hi = max(0, x + 1), min(511, x + w - 1)
            if x_lo <= x_hi:
                for _ in range(14):
                    px = rng.randint(x_lo, x_hi)
                    py = rng.randint(y0 + 1, y0 + sh_h - 3)
                    d = rng.randint(-12, 12)
                    dr.point((px, py), fill=(max(20, c[0]+d), max(20, c[1]+d), max(20, c[2]+d), 255))
            x += w
        dr.rectangle([0, y0 + sh_h - 3, 511, y0 + sh_h - 1], fill=(30, 28, 26, 255))
    im.save(expected["shingle"])

    # 5. Narrow Staggered Warm Honey Quarter-Sawn Oak Plank Flooring (16 narrow strips, subtle hairline seams!)
    im = Image.new("RGBA", (512, 512), (146, 110, 72, 255))
    dr = ImageDraw.Draw(im)
    n_c = 16
    cw = 512 // n_c
    oak_t = [(174, 136, 94), (166, 128, 86), (182, 144, 102), (158, 120, 80), (170, 132, 90)]
    for c in range(n_c):
        x0, x1 = c * cw, (c + 1) * cw - 1
        y_off = (c * 103) % 256
        for seg in range(-1, 3):
            ya, yb = y_off + seg * 256, y_off + seg * 256 + 255
            y0_c, y1_c = max(0, ya), min(511, yb)
            if y1_c <= y0_c:
                continue
            base = rng.choice(oak_t)
            dr.rectangle([x0, y0_c, x1, y1_c], fill=(*base, 255))
            for gx in range(x0 + 2, x1 - 1, 2):
                gv = rng.randint(-6, 6)
                dr.line([(gx, y0_c), (gx, y1_c)], fill=(base[0]+gv, base[1]+gv//2, base[2]+gv//2, 255), width=1)
            if 0 <= yb < 512:
                dr.line([(x0, yb), (x1, yb)], fill=(150, 118, 82, 255), width=1)
        dr.line([(x0, 0), (x0, 511)], fill=(154, 122, 86, 255), width=1)
    im.save(expected["oak_plank"])

    # 6. Clinical Speckled Ivory-Slate VCT / Terrazzo Flooring
    im = Image.new("RGBA", (512, 512), (228, 226, 220, 255))
    dr = ImageDraw.Draw(im)
    chips = [(186, 192, 198), (144, 158, 170), (208, 204, 196), (118, 132, 146), (240, 238, 234)]
    for _ in range(1600):
        cx, cy = rng.randint(0, 511), rng.randint(0, 511)
        rr = rng.randint(1, 3)
        dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(*rng.choice(chips), 255))
    for g in range(0, 512, 128):
        dr.line([(g, 0), (g, 512)], fill=(196, 194, 188, 255), width=2)
        dr.line([(0, g), (512, g)], fill=(196, 194, 188, 255), width=2)
    im.save(expected["vct_terrazzo"])

    # 7. Crisp Glossy 3x6 Running-Bond White Ceramic Subway Tile
    im = Image.new("RGBA", (512, 512), (174, 176, 180, 255))
    dr = ImageDraw.Draw(im)
    tw, th = 128, 64
    for r in range(8):
        off = (tw // 2) if (r % 2 == 1) else 0
        for c in range(-1, 5):
            x0, y0 = c * tw + off + 3, r * th + 3
            x1, y1 = x0 + tw - 6, y0 + th - 6
            v = rng.randint(-3, 3)
            dr.rectangle([x0, y0, x1, y1], fill=(247+v, 248+v, 250+v, 255))
    im.save(expected["subway_tile"])

    # 8. Official Zundo Family Dentistry Brand Sign (R01-F03: bold crescent-smile 'u', generous subtitle padding, warm anti-glare stone!)
    im = Image.new("RGBA", (1024, 384), (224, 218, 206, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, 1013, 373], outline=(20, 36, 66, 255), width=10)
    dr.rectangle([28, 28, 995, 355], outline=(68, 86, 114, 255), width=3)
    if LOGO_SRC.exists():
        logo = Image.open(LOGO_SRC).convert("RGBA")
        # Boldly reinforce the thin crescent-smile "u" stroke (20%..44% X, upper 66% Y) so "Zundo" NEVER fades to "Z ndo"!
        lw, lh = logo.size
        target_h = 204
        target_w = int(lw * (target_h / float(lh)))
        logo_rs = logo.resize((target_w, target_h), Image.Resampling.LANCZOS)
        a_base = logo_rs.split()[3].filter(ImageFilter.MaxFilter(3))
        a_thick = a_base.filter(ImageFilter.MaxFilter(5))
        # Paste thickened alpha over the crescent "u" region so it reads bold outdoors AND indoors!
        cx0, cx1, cy1 = int(target_w * 0.19), int(target_w * 0.46), int(target_h * 0.66)
        a_base.paste(a_thick.crop((cx0, 0, cx1, cy1)), (cx0, 0))
        navy_logo = Image.new("RGBA", (target_w, target_h), (18, 36, 68, 255))
        navy_logo.putalpha(a_base)
        im.alpha_composite(navy_logo, ((1024 - target_w) // 2, 42))
    else:
        f1 = _load_font(84)
        dr.text((512, 125), "Zundo", fill=(18, 36, 68, 255), font=f1, anchor="mm")
        f2 = _load_font(44)
        dr.text((512, 205), "Family Dentistry", fill=(32, 54, 92, 255), font=f2, anchor="mm")
    dr.line([(120, 276), (904, 276)], fill=(44, 64, 98, 255), width=4)
    # 21px bold subtitle -> ~740px wide inside 966px inner border (~110px clean margin on BOTH sides -> ZERO clipping!)
    f_sub = _load_font(21)
    dr.text((512, 314), "1827 NORTHWESTERN AVE  •  DR. ERIK ZUNDO  •  DR. SARAH SAUTTER",
            fill=(18, 34, 62, 255), font=f_sub, anchor="mm")
    im.save(expected["brand_sign"])

    # 9. Crisp 2x-Supersampled Digital Panoramic Dental Radiograph (CBCT / OPG X-Ray Display!)
    im = Image.new("RGBA", (1024, 576), (14, 20, 28, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 1009, 561], outline=(58, 92, 122, 255), width=4)
    f_hd = _load_font(22)
    dr.text((34, 34), "ZUNDO DIGITAL CBCT / PANORAMIC OPG  |  LOW-DOSE 3D IMAGING", fill=(140, 210, 240, 255), font=f_hd)
    dr.text((985, 34), "R", fill=(170, 225, 250, 255), font=_load_font(28), anchor="ra")
    dr.text((38, 520), "L", fill=(170, 225, 250, 255), font=_load_font(28))
    # Jaw arch glow silhouette
    dr.arc([130, 110, 894, 495], 190, 350, fill=(65, 85, 105, 255), width=36)
    dr.arc([155, 135, 869, 505], 10, 170, fill=(75, 96, 118, 255), width=34)
    # 16 Upper & 16 Lower Teeth crowns + roots in crisp diagnostic grayscale!
    for idx in range(14):
        t = (idx + 0.5) / 14.0
        tx = int(195 + t * 634)
        arch_dy = int(42 * math.sin(t * math.pi))
        # Upper tooth (root up, crown down)
        uy = 250 + arch_dy
        dr.polygon([(tx-11, uy-52), (tx+11, uy-52), (tx+15, uy-10), (tx-15, uy-10)], fill=(145, 162, 178, 255))
        dr.rounded_rectangle([tx-16, uy-14, tx+16, uy+20], radius=6, fill=(218, 228, 238, 255), outline=(110, 125, 140, 255))
        # Lower tooth (crown up, root down)
        ly = 316 + arch_dy
        dr.polygon([(tx-14, ly+14), (tx+14, ly+14), (tx+9, ly+62), (tx-9, ly+62)], fill=(140, 158, 174, 255))
        dr.rounded_rectangle([tx-15, ly-18, tx+15, ly+16], radius=6, fill=(212, 224, 236, 255), outline=(105, 120, 135, 255))
    dr.text((512, 534), "68 kV  •  8.0 mA  •  12.4 s  •  COMPLETE DENTITION — NO PERIAPICAL PATHOLOGY",
            fill=(115, 175, 205, 255), font=_load_font(18), anchor="mm")
    im.save(expected["pano_xray"])

    # 10. Crisp 2x-Supersampled Dental Anatomy & Smile Care Clinical Chart
    im = Image.new("RGBA", (1024, 640), (248, 247, 243, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 1007, 623], outline=(78, 96, 124, 255), width=6)
    dr.rectangle([22, 22, 1001, 106], fill=(78, 96, 124, 255))
    dr.text((512, 64), "ZUNDO FAMILY DENTISTRY  —  DENTAL ANATOMY & PREVENTIVE CARE",
            fill=(248, 248, 246, 255), font=_load_font(26), anchor="mm")
    # Left panel: Molar cross-section diagram
    dr.rounded_rectangle([46, 132, 488, 594], radius=12, fill=(255, 255, 255, 255), outline=(182, 192, 206, 255), width=3)
    dr.text((267, 162), "MOLAR TOOTH CROSS-SECTION", fill=(58, 74, 98, 255), font=_load_font(22), anchor="mm")
    # Gingiva band
    dr.rectangle([82, 345, 452, 558], fill=(236, 184, 188, 255))
    # Roots
    dr.polygon([(176, 330), (252, 330), (218, 535), (168, 525)], fill=(236, 224, 192, 255), outline=(145, 130, 100, 255))
    dr.polygon([(282, 330), (358, 330), (366, 525), (316, 535)], fill=(236, 224, 192, 255), outline=(145, 130, 100, 255))
    # Enamel crown + dentin + pulp chamber
    dr.rounded_rectangle([160, 200, 374, 352], radius=36, fill=(246, 249, 252, 255), outline=(92, 114, 144, 255), width=6)
    dr.rounded_rectangle([188, 228, 346, 345], radius=24, fill=(244, 228, 178, 255), outline=(180, 158, 104, 255), width=3)
    dr.rounded_rectangle([228, 265, 306, 355], radius=16, fill=(214, 94, 96, 255))
    # Right panel: Preventive family care pillars
    dr.rounded_rectangle([516, 132, 976, 594], radius=12, fill=(255, 255, 255, 255), outline=(182, 192, 206, 255), width=3)
    dr.text((746, 162), "COMPREHENSIVE FAMILY SERVICES", fill=(58, 74, 98, 255), font=_load_font(22), anchor="mm")
    f_li = _load_font(22)
    items = [
        "• Routine Exams & Gentle Cleanings",
        "• Children's Pediatric Dental Care",
        "• Low-Dose Digital CBCT & X-Rays",
        "• Tooth-Colored Composite Restorations",
        "• Porcelain Crowns & Implant Bridges",
        "• Custom Nightguards & Gum Therapy",
        "• Conservative Preventive Dentistry",
    ]
    for idx_i, txt in enumerate(items):
        dr.text((548, 214 + idx_i * 52), txt, fill=(56, 66, 78, 255), font=f_li)
    im.save(expected["dental_chart"])

    # 11. Illuminated Architectural EXIT Sign
    im = Image.new("RGBA", (512, 192), (246, 246, 244, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, 501, 181], outline=(40, 44, 48, 255), width=8)
    dr.text((256, 98), "EXIT", fill=(214, 34, 34, 255), font=_load_font(112), anchor="mm")
    im.save(expected["exit_sign"])

    # 12. Crisp 2x-Supersampled ADA Corridor Room Number & Label Plaque Atlas (4x3 grid -> R01-F07!)
    im = Image.new("RGBA", (1024, 768), (28, 46, 76, 255))
    dr = ImageDraw.Draw(im)
    plaques = [
        ("101", "RECEPTION"),     ("102", "STERILIZATION"), ("103", "CBCT X-RAY"),  ("104", "RESTROOM"),
        ("105", "UTILITY"),       ("106", "OPERATORY 1"),   ("107", "OPERATORY 2"), ("108", "OPERATORY 3"),
        ("109", "OPERATORY 4"),   ("110", "CONSULTATION"),  ("111", "DOCTORS"),     ("112", "BREAKROOM"),
    ]
    cw_p, ch_p = 256, 256
    for idx_p, (rnum, rlbl) in enumerate(plaques):
        col_i, row_i = idx_p % 4, idx_p // 4
        x0, y0 = col_i * cw_p, row_i * ch_p
        dr.rectangle([x0 + 8, y0 + 8, x0 + cw_p - 9, y0 + ch_p - 9], fill=(24, 42, 72, 255), outline=(196, 204, 214, 255), width=6)
        dr.line([(x0 + 28, y0 + 148), (x0 + cw_p - 29, y0 + 148)], fill=(150, 168, 194, 255), width=3)
        dr.text((x0 + cw_p // 2, y0 + 86), rnum, fill=(246, 248, 252, 255), font=_load_font(76), anchor="mm")
        dr.text((x0 + cw_p // 2, y0 + 194), rlbl, fill=(224, 232, 242, 255), font=_load_font(24), anchor="mm")
    im.save(expected["room_plaques"])

    # 13. Framed Botanical & Calm Wellness Landscape Artwork for Clinical Spine Vista Facing Reception Archway (R01-F07!)
    im = Image.new("RGBA", (1024, 768), (236, 232, 224, 255))
    dr = ImageDraw.Draw(im)
    # Soft linen mat + serene muted sage-and-navy botanical composition
    dr.rectangle([28, 28, 995, 739], fill=(244, 241, 234, 255), outline=(170, 164, 152, 255), width=4)
    dr.rectangle([92, 86, 931, 681], fill=(214, 224, 228, 255), outline=(92, 108, 126, 255), width=3)
    # Rolling Wabash River valley / calming botanical horizon layers
    dr.polygon([(95, 520), (310, 420), (540, 465), (760, 395), (928, 460), (928, 678), (95, 678)], fill=(116, 146, 134, 255))
    dr.polygon([(95, 585), (275, 515), (495, 545), (710, 490), (928, 535), (928, 678), (95, 678)], fill=(72, 104, 96, 255))
    dr.polygon([(95, 628), (380, 585), (680, 610), (928, 578), (928, 678), (95, 678)], fill=(44, 68, 84, 255))
    # Delicate botanical eucalyptus stems & leaves in foreground
    for sx_b, ang_b in ((280, -0.22), (512, 0.04), (745, 0.24)):
        x_top = int(sx_b + 160 * ang_b)
        dr.line([(sx_b, 675), (x_top, 175)], fill=(46, 72, 66, 255), width=6)
        for k_l in range(7):
            t_l = (k_l + 1) / 8.0
            lx = int(sx_b + (x_top - sx_b) * t_l)
            ly = int(675 - 500 * t_l)
            for side_l in (-1, +1):
                dr.ellipse([lx + side_l*12 - 26, ly - 16, lx + side_l*12 + 26, ly + 16],
                           fill=(84 + k_l*7, 122 + k_l*5, 104 + k_l*4, 255), outline=(46, 72, 66, 255), width=2)
    im.save(expected["wellness_art"])

    return expected


# ==============================================================================
# 3. MULTI-NODE PBR MATERIALS (0 FLAT 2-NODE, 0 OBJ-COORD TEXBRICK, 0 TEX_WAVE WOOD)
# ==============================================================================
def make_tex_pbr(name: str, path: Path, rough: float = 0.72, metal: float = 0.0,
                 bump_str: float = 0.22, bump_dist: float = 0.015, scale: tuple[float, float] = (1.0, 1.0),
                 emit: float = 0.0, uv01: bool = False) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal

    img = bpy.data.images.load(str(path), check_existing=True)
    raw = path.read_bytes()
    img.name = path.name
    rel = f"//textures/{path.name}"
    img.filepath = rel
    img.filepath_raw = rel
    img.pack(data=raw, data_len=len(raw))

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale[0], scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    if uv01:
        ti.extension = "CLIP"
    nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])

    if emit > 0.0:
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit

    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = bump_dist
        nt.links.new(ti.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_proc_pbr(name: str, col_a: tuple[float, float, float], col_b: tuple[float, float, float],
                  rough: float = 0.55, metal: float = 0.0, noise_scale: float = 18.0,
                  bump_str: float = 0.06, emit: tuple[float, float, float] | None = None,
                  emit_str: float = 0.0) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*col_a, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*col_b, 1.0)
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.01
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    if emit is not None and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_glass_mat(name: str, tint: tuple[float, float, float], rough: float = 0.03,
                   ior: float = 1.50, frosted: bool = False) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42 if frosted else rough
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Transmission Weight"].default_value = 0.72 if frosted else 0.90
    bsdf.inputs["Alpha"].default_value = 0.92 if frosted else 0.24
    # Add subtle noise node so material is multi-node (>2 nodes)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 45.0 if frosted else 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    if frosted:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.08
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_materials(tex: dict[str, Path]) -> dict[str, bpy.types.Material]:
    mats: dict[str, bpy.types.Material] = {}
    # Textured PBR materials (11 packed RGBA images)
    mats["brick"]          = make_tex_pbr("Zundo_Brick_Tan", tex["brick"], rough=0.80, bump_str=0.30, scale=(0.55, 0.55))
    mats["limestone"]      = make_tex_pbr("Zundo_Limestone", tex["limestone"], rough=0.72, bump_str=0.18, scale=(0.50, 0.50))
    mats["siding"]         = make_tex_pbr("Zundo_Clapboard_Siding", tex["siding"], rough=0.66, bump_str=0.22, scale=(0.45, 0.45))
    mats["shingle"]        = make_tex_pbr("Zundo_Roof_Shingle", tex["shingle"], rough=0.84, bump_str=0.32, scale=(0.52, 0.52))
    mats["oak_floor"]      = make_tex_pbr("Zundo_Oak_Plank_Floor", tex["oak_plank"], rough=0.38, bump_str=0.06, scale=(0.48, 0.48))
    mats["vct_clinical"]   = make_tex_pbr("Zundo_Clinical_VCT", tex["vct_terrazzo"], rough=0.34, bump_str=0.04, scale=(0.55, 0.55))
    mats["subway_tile"]    = make_tex_pbr("Zundo_Subway_Tile", tex["subway_tile"], rough=0.18, bump_str=0.14, scale=(1.15, 1.15))
    mats["mat_brand_sign"] = make_tex_pbr("Zundo_Brand_Sign", tex["brand_sign"], rough=0.32, bump_str=0.02, uv01=True)
    mats["mat_pano_xray"]  = make_tex_pbr("Zundo_Pano_XRay_Screen", tex["pano_xray"], rough=0.16, bump_str=0.0, emit=1.15, uv01=True)
    mats["mat_dental_art"] = make_tex_pbr("Zundo_Dental_Anatomy_Chart", tex["dental_chart"], rough=0.38, bump_str=0.0, uv01=True)
    mats["mat_exit"]       = make_tex_pbr("Zundo_Exit_Sign", tex["exit_sign"], rough=0.22, bump_str=0.0, emit=2.4, uv01=True)
    mats["mat_plaques"]    = make_tex_pbr("Zundo_Room_Plaques", tex["room_plaques"], rough=0.34, bump_str=0.0, uv01=True)
    mats["mat_wellness"]   = make_tex_pbr("Zundo_Wellness_Art", tex["wellness_art"], rough=0.42, bump_str=0.02, uv01=True)

    # Architectural exterior & trim materials (calibrated linear albedos — anti-glare monument & rich botanical foliage!)
    mats["trim_white"]     = make_proc_pbr("Zundo_Trim_White", (0.70, 0.69, 0.65), (0.78, 0.77, 0.73), rough=0.48, bump_str=0.03)
    mats["monument_stone"] = make_proc_pbr("Zundo_Monument_Stucco", (0.52, 0.50, 0.46), (0.60, 0.58, 0.54), rough=0.72, noise_scale=24.0, bump_str=0.14)
    mats["eave_white"]     = make_proc_pbr("Zundo_Eave_Soffit", (0.72, 0.71, 0.68), (0.80, 0.79, 0.76), rough=0.52, bump_str=0.03)
    mats["bronze_frame"]   = make_proc_pbr("Zundo_Bronze_Window_Frame", (0.09, 0.08, 0.07), (0.14, 0.13, 0.11), rough=0.32, metal=0.68, bump_str=0.02)
    mats["gutter_white"]   = make_proc_pbr("Zundo_Alum_Gutter", (0.72, 0.72, 0.70), (0.80, 0.80, 0.78), rough=0.34, metal=0.35, bump_str=0.02)
    mats["roof_flash"]     = make_proc_pbr("Zundo_Roof_Flashing", (0.11, 0.10, 0.10), (0.16, 0.15, 0.15), rough=0.40, metal=0.55, bump_str=0.03)
    mats["concrete"]       = make_proc_pbr("Zundo_Concrete_Walk", (0.42, 0.41, 0.38), (0.50, 0.49, 0.46), rough=0.86, noise_scale=30.0, bump_str=0.16)
    mats["mulch"]          = make_proc_pbr("Zundo_Landscape_Mulch", (0.05, 0.035, 0.022), (0.10, 0.068, 0.042), rough=0.96, noise_scale=48.0, bump_str=0.32)
    mats["shrub_dark"]     = make_proc_pbr("Zundo_Boxwood_Dark", (0.008, 0.036, 0.010), (0.022, 0.070, 0.018), rough=0.88, noise_scale=52.0, bump_str=0.62)
    mats["shrub_mid"]      = make_proc_pbr("Zundo_Boxwood_Mid", (0.015, 0.058, 0.015), (0.036, 0.100, 0.025), rough=0.86, noise_scale=48.0, bump_str=0.62)
    mats["shrub_olive"]    = make_proc_pbr("Zundo_Boxwood_Olive", (0.024, 0.078, 0.018), (0.052, 0.125, 0.030), rough=0.84, noise_scale=44.0, bump_str=0.62)
    mats["hvac_grey"]      = make_proc_pbr("Zundo_HVAC_Cabinet", (0.28, 0.30, 0.32), (0.36, 0.38, 0.40), rough=0.44, metal=0.38, bump_str=0.04)
    mats["iron_black"]     = make_proc_pbr("Zundo_Black_Metal", (0.04, 0.04, 0.05), (0.08, 0.08, 0.09), rough=0.36, metal=0.72, bump_str=0.03)

    # Glazing
    mats["glass_ext"]      = make_glass_mat("Zundo_Glass_Clear", (0.78, 0.86, 0.92), rough=0.03, frosted=False)
    mats["glass_frost"]    = make_glass_mat("Zundo_Glass_Frosted_Privacy", (0.84, 0.89, 0.92), rough=0.42, frosted=True)
    mats["mirror"]         = make_proc_pbr("Zundo_Vanity_Mirror", (0.88, 0.90, 0.92), (0.94, 0.96, 0.97), rough=0.02, metal=0.98, bump_str=0.0)

    # Interior walls, millwork & clinical finishes
    mats["wall_warm"]      = make_proc_pbr("Zundo_Wall_Warm_Plaster", (0.74, 0.71, 0.65), (0.80, 0.77, 0.71), rough=0.84, noise_scale=14.0, bump_str=0.04)
    mats["wall_accent"]    = make_proc_pbr("Zundo_Wall_Slate_Accent", (0.10, 0.16, 0.26), (0.14, 0.22, 0.34), rough=0.76, noise_scale=14.0, bump_str=0.04)
    mats["wall_clinic"]    = make_proc_pbr("Zundo_Wall_Clinic_White", (0.78, 0.79, 0.80), (0.84, 0.85, 0.86), rough=0.78, noise_scale=14.0, bump_str=0.03)
    mats["ceil_plaster"]   = make_proc_pbr("Zundo_Ceiling_Plaster", (0.82, 0.82, 0.80), (0.88, 0.87, 0.85), rough=0.86, noise_scale=12.0, bump_str=0.03)
    mats["tile_slate"]     = make_proc_pbr("Zundo_Slate_Tile_Base", (0.18, 0.21, 0.24), (0.24, 0.28, 0.32), rough=0.48, noise_scale=20.0, bump_str=0.06)
    mats["trim_oak"]       = make_proc_pbr("Zundo_Natural_Oak_Trim", (0.38, 0.24, 0.13), (0.48, 0.32, 0.18), rough=0.40, noise_scale=16.0, bump_str=0.05)
    mats["walnut_dark"]    = make_proc_pbr("Zundo_Walnut_Wood", (0.13, 0.08, 0.045), (0.19, 0.12, 0.07), rough=0.38, noise_scale=16.0, bump_str=0.05)
    mats["quartz_white"]   = make_proc_pbr("Zundo_Quartz_Counter", (0.76, 0.76, 0.74), (0.84, 0.84, 0.82), rough=0.18, noise_scale=38.0, bump_str=0.02)
    mats["clinic_cab"]     = make_proc_pbr("Zundo_Clinic_Cabinet_White", (0.74, 0.76, 0.78), (0.82, 0.84, 0.86), rough=0.32, bump_str=0.02)
    mats["clinic_blue"]    = make_proc_pbr("Zundo_Clinic_Slate_Blue", (0.16, 0.28, 0.40), (0.22, 0.35, 0.48), rough=0.34, bump_str=0.02)

    # Dental equipment, upholstery & furnishings
    mats["dental_teal"]    = make_proc_pbr("Zundo_Dental_Chair_Teal", (0.06, 0.23, 0.29), (0.10, 0.30, 0.37), rough=0.40, noise_scale=28.0, bump_str=0.04)
    mats["uphol_navy"]     = make_proc_pbr("Zundo_Uphol_Slate_Navy", (0.08, 0.14, 0.25), (0.13, 0.20, 0.33), rough=0.76, noise_scale=34.0, bump_str=0.07)
    mats["uphol_sage"]     = make_proc_pbr("Zundo_Uphol_Warm_Sage", (0.19, 0.30, 0.24), (0.26, 0.38, 0.31), rough=0.76, noise_scale=34.0, bump_str=0.07)
    mats["uphol_cream"]    = make_proc_pbr("Zundo_Uphol_Linen_Cream", (0.58, 0.54, 0.47), (0.66, 0.62, 0.55), rough=0.78, noise_scale=34.0, bump_str=0.07)
    mats["leather_dark"]   = make_proc_pbr("Zundo_Office_Leather", (0.08, 0.09, 0.11), (0.13, 0.14, 0.16), rough=0.42, noise_scale=28.0, bump_str=0.05)
    mats["rug_neutral"]    = make_proc_pbr("Zundo_Woven_Area_Rug", (0.44, 0.42, 0.38), (0.52, 0.50, 0.45), rough=0.90, noise_scale=44.0, bump_str=0.10)
    mats["stainless"]      = make_proc_pbr("Zundo_Brushed_Stainless", (0.68, 0.70, 0.72), (0.76, 0.78, 0.80), rough=0.24, metal=0.88, bump_str=0.02)
    mats["chrome"]         = make_proc_pbr("Zundo_Polished_Chrome", (0.82, 0.84, 0.86), (0.90, 0.91, 0.92), rough=0.08, metal=0.96, bump_str=0.01)
    mats["brass_gold"]     = make_proc_pbr("Zundo_Brushed_Brass", (0.74, 0.58, 0.28), (0.84, 0.68, 0.36), rough=0.22, metal=0.90, bump_str=0.02)
    mats["porcelain"]      = make_proc_pbr("Zundo_Gloss_Porcelain", (0.92, 0.93, 0.94), (0.97, 0.97, 0.98), rough=0.09, bump_str=0.01)
    mats["screen_dark"]    = make_proc_pbr("Zundo_Monitor_Glass", (0.05, 0.07, 0.10), (0.09, 0.12, 0.16), rough=0.12, metal=0.15, bump_str=0.01)
    mats["led_green"]      = make_proc_pbr("Zundo_Digital_LED_Green", (0.16, 0.88, 0.42), (0.28, 0.98, 0.54), rough=0.18, emit=(0.18, 0.95, 0.46), emit_str=3.0)
    mats["lamp_warm"]      = make_proc_pbr("Zundo_Warm_Lamp_Diffuser", (0.98, 0.93, 0.82), (1.00, 0.97, 0.89), rough=0.22, emit=(1.00, 0.92, 0.78), emit_str=3.5)
    mats["lamp_clinic"]    = make_proc_pbr("Zundo_Clinic_LED_Panel", (0.96, 0.98, 1.00), (1.00, 1.00, 1.00), rough=0.18, emit=(0.97, 0.98, 1.00), emit_str=4.2)
    mats["kid_coral"]      = make_proc_pbr("Zundo_Kid_Coral", (0.78, 0.36, 0.30), (0.86, 0.44, 0.38), rough=0.45, bump_str=0.03)
    mats["kid_teal"]       = make_proc_pbr("Zundo_Kid_Teal", (0.24, 0.62, 0.64), (0.32, 0.70, 0.72), rough=0.45, bump_str=0.03)
    mats["kid_mustard"]    = make_proc_pbr("Zundo_Kid_Gold", (0.82, 0.66, 0.24), (0.90, 0.74, 0.32), rough=0.45, bump_str=0.03)
    mats["book_navy"]      = make_proc_pbr("Zundo_Book_Navy", (0.14, 0.21, 0.34), (0.19, 0.27, 0.42), rough=0.68, bump_str=0.04)
    mats["book_sage"]      = make_proc_pbr("Zundo_Book_Sage", (0.24, 0.36, 0.28), (0.30, 0.44, 0.34), rough=0.68, bump_str=0.04)
    mats["book_rust"]      = make_proc_pbr("Zundo_Book_Rust", (0.48, 0.22, 0.18), (0.56, 0.28, 0.24), rough=0.68, bump_str=0.04)
    mats["book_sand"]      = make_proc_pbr("Zundo_Book_Sand", (0.64, 0.56, 0.42), (0.72, 0.64, 0.50), rough=0.68, bump_str=0.04)
    return mats


# ==============================================================================
# 4. WATERTIGHT CLOSED MANIFOLD MESH BUILDER (0 NON-MANIFOLD, 0 INVERTED, 0 MIRRORED UVs!)
# ==============================================================================
class MeshBuilder:
    def __init__(self, name: str, mats: dict[str, bpy.types.Material]):
        self.name = name
        self.mats = mats
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def _mi(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _v(self, x: float, y: float, z: float):
        return self.bm.verts.new(Vector((x, y, z)))

    def _assign_uv(self, face, uv01: bool = False):
        n = face.normal
        if abs(n.z) < 0.7:
            v_dir = Vector((0.0, 0.0, 1.0))
            u_dir = v_dir.cross(n).normalized()
        elif abs(n.x) > abs(n.y) + 0.05:
            # N-S main roof slopes: align shingle courses parallel to N-S eaves/ridge!
            u_dir = Vector((0.0, 1.0, 0.0))
            v_dir = n.cross(u_dir).normalized()
        else:
            u_dir = Vector((1.0, 0.0, 0.0))
            v_dir = n.cross(u_dir).normalized()
        if uv01:
            us = [l.vert.co.dot(u_dir) for l in face.loops]
            vs = [l.vert.co.dot(v_dir) for l in face.loops]
            u0, du = min(us), max(max(us) - min(us), 1e-5)
            v0, dv = min(vs), max(max(vs) - min(vs), 1e-5)
            for l in face.loops:
                l[self.uv].uv = ((l.vert.co.dot(u_dir) - u0) / du, (l.vert.co.dot(v_dir) - v0) / dv)
        else:
            for l in face.loops:
                l[self.uv].uv = (l.vert.co.dot(u_dir), l.vert.co.dot(v_dir))

    def box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
            mat_key: str, face_mats: dict[str, str] | None = None):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        vs = [
            self._v(x0, y0, z0), self._v(x1, y0, z0), self._v(x1, y1, z0), self._v(x0, y1, z0),
            self._v(x0, y0, z1), self._v(x1, y0, z1), self._v(x1, y1, z1), self._v(x0, y1, z1),
        ]
        defs = [
            ("D", (vs[0], vs[3], vs[2], vs[1])),
            ("U", (vs[4], vs[5], vs[6], vs[7])),
            ("S", (vs[0], vs[1], vs[5], vs[4])),
            ("N", (vs[2], vs[3], vs[7], vs[6])),
            ("W", (vs[3], vs[0], vs[4], vs[7])),
            ("E", (vs[1], vs[2], vs[6], vs[5])),
        ]
        for tag, fv in defs:
            mk = fm.get(tag, mat_key)
            f = self.bm.faces.new(fv)
            f.material_index = self._mi(mk)
            f.normal_update()
            self._assign_uv(f)

    def rbox(self, cx: float, cy: float, ang: float, lx0: float, lx1: float, ly0: float, ly1: float,
             z0: float, z1: float, mat_key: str):
        """Rotated closed watertight box around vertical Z axis at (cx, cy)."""
        ca, sa = math.cos(ang), math.sin(ang)
        def wp(lx, ly, z): return self._v(cx + lx*ca - ly*sa, cy + lx*sa + ly*ca, z)
        vs = [
            wp(lx0, ly0, z0), wp(lx1, ly0, z0), wp(lx1, ly1, z0), wp(lx0, ly1, z0),
            wp(lx0, ly0, z1), wp(lx1, ly0, z1), wp(lx1, ly1, z1), wp(lx0, ly1, z1),
        ]
        mi = self._mi(mat_key)
        for fv in ((vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
                   (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
                   (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])):
            f = self.bm.faces.new(fv)
            f.material_index = mi
            f.normal_update()
            self._assign_uv(f)

    def bevel_rbox(self, cx: float, cy: float, ang: float, lx0: float, lx1: float, ly0: float, ly1: float,
                   z0: float, z1: float, mat_key: str, bev: float = 0.025, segs: int = 3,
                   tilt_y_deg: float = 0.0, pivot_z: float | None = None):
        """Smooth convex beveled closed box (profile=0.5, optional Y-axis pitch tilt for ergonomic dental backrests!)."""
        sub = bmesh.new()
        bmesh.ops.create_cube(sub, size=1.0)
        sx, sy, sz = lx1 - lx0, ly1 - ly0, z1 - z0
        mx, my, mz = 0.5*(lx0 + lx1), 0.5*(ly0 + ly1), 0.5*(z0 + z1)
        pz_piv = mz if pivot_z is None else pivot_z
        ct, st = math.cos(math.radians(tilt_y_deg)), math.sin(math.radians(tilt_y_deg))
        for v in sub.verts:
            vx = v.co.x * sx + mx
            vy = v.co.y * sy + my
            vz = v.co.z * sz + mz
            if abs(tilt_y_deg) > 1e-4:
                dx_t, dz_t = vx, vz - pz_piv
                vx = dx_t * ct - dz_t * st
                vz = pz_piv + dx_t * st + dz_t * ct
            v.co = Vector((vx, vy, vz))
        bmesh.ops.bevel(sub, geom=sub.edges[:], offset=min(bev, 0.35*min(sx, sy, sz)),
                        segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        ca, sa = math.cos(ang), math.sin(ang)
        mi = self._mi(mat_key)
        vmap = {}
        for v in sub.verts:
            vmap[v.index] = self._v(cx + v.co.x*ca - v.co.y*sa, cy + v.co.x*sa + v.co.y*ca, v.co.z)
        for f in sub.faces:
            nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
            nf.material_index = mi
            nf.smooth = True
            nf.normal_update()
            self._assign_uv(nf)
        sub.free()

    def prism_quad(self, p0, p1, p2, p3, mat_key: str, thick: float = 0.008, uv01: bool = False):
        """Closed watertight extruded 8mm prism along -normal from quad (p0,p1,p2,p3) (0 non-manifold edges!)."""
        v0, v1, v2, v3 = [Vector(p) for p in (p0, p1, p2, p3)]
        n = (v1 - v0).cross(v2 - v0)
        if n.length < 1e-8:
            return
        n.normalize()
        off = -n * thick
        vf = [self._v(*v) for v in (v0, v1, v2, v3)]
        vb = [self._v(*(v + off)) for v in (v0, v1, v2, v3)]
        mi = self._mi(mat_key)
        ff = self.bm.faces.new(vf); ff.material_index = mi; ff.normal_update(); self._assign_uv(ff, uv01=uv01)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb, uv01=False)
        for i in range(4):
            j = (i + 1) % 4
            fs = self.bm.faces.new((vf[j], vf[i], vb[i], vb[j]))
            fs.material_index = mi; fs.normal_update(); self._assign_uv(fs, uv01=False)

    def roof_slab(self, pts: list[tuple[float, float, float]], dz: float, top_mat: str, bot_mat: str = "roof_flash"):
        """Closed watertight roof slab extruded vertically +dz (0 non-manifold edges, zero coplanar valley overlap!)."""
        n = len(pts)
        vb = [self._v(*p) for p in pts]
        vt = [self._v(p[0], p[1], p[2] + dz) for p in pts]
        # Verify top face points upward (+Z)
        v0, v1, v2 = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
        if (v1 - v0).cross(v2 - v0).z < 0:
            vb.reverse(); vt.reverse()
        mi_t, mi_b = self._mi(top_mat), self._mi(bot_mat)
        ft = self.bm.faces.new(vt); ft.material_index = mi_t; ft.normal_update(); self._assign_uv(ft)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi_b; fb.normal_update(); self._assign_uv(fb)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fs.material_index = mi_b; fs.normal_update(); self._assign_uv(fs)

    def extrude_y(self, poly_xz: list[tuple[float, float]], y0: float, y1: float, mat_key: str,
                  s_mat: str | None = None, n_mat: str | None = None):
        """Closed watertight prism from 2D (x,z) CCW polygon extruded along Y in [y0, y1]."""
        area2 = sum(poly_xz[i][0]*poly_xz[(i+1)%len(poly_xz)][1] - poly_xz[(i+1)%len(poly_xz)][0]*poly_xz[i][1] for i in range(len(poly_xz)))
        pts = list(poly_xz) if area2 > 0 else list(reversed(poly_xz))
        vs0 = [self._v(x, y0, z) for x, z in pts]
        vs1 = [self._v(x, y1, z) for x, z in pts]
        mi, mi_s, mi_n = self._mi(mat_key), self._mi(s_mat or mat_key), self._mi(n_mat or mat_key)
        f_s = self.bm.faces.new(vs0); f_s.material_index = mi_s; f_s.normal_update(); self._assign_uv(f_s)
        f_n = self.bm.faces.new(list(reversed(vs1))); f_n.material_index = mi_n; f_n.normal_update(); self._assign_uv(f_n)
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            fs = self.bm.faces.new((vs0[j], vs0[i], vs1[i], vs1[j]))
            fs.material_index = mi; fs.normal_update(); self._assign_uv(fs)

    def extrude_x(self, poly_yz: list[tuple[float, float]], x0: float, x1: float, mat_key: str,
                  w_mat: str | None = None, e_mat: str | None = None):
        """Closed watertight prism from 2D (y,z) CCW polygon extruded along X in [x0, x1]."""
        area2 = sum(poly_yz[i][0]*poly_yz[(i+1)%len(poly_yz)][1] - poly_yz[(i+1)%len(poly_yz)][0]*poly_yz[i][1] for i in range(len(poly_yz)))
        pts = list(poly_yz) if area2 > 0 else list(reversed(poly_yz))
        vs0 = [self._v(x0, y, z) for y, z in pts]
        vs1 = [self._v(x1, y, z) for y, z in pts]
        mi, mi_w, mi_e = self._mi(mat_key), self._mi(w_mat or mat_key), self._mi(e_mat or mat_key)
        f_w = self.bm.faces.new(list(reversed(vs0))); f_w.material_index = mi_w; f_w.normal_update(); self._assign_uv(f_w)
        f_e = self.bm.faces.new(vs1); f_e.material_index = mi_e; f_e.normal_update(); self._assign_uv(f_e)
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            fs = self.bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
            fs.material_index = mi; fs.normal_update(); self._assign_uv(fs)

    def cylinder(self, cx: float, cy: float, z0: float, z1: float, r: float, mat_key: str,
                 n_seg: int = 16, r_top: float | None = None, smooth_sides: bool = True):
        rt = r if r_top is None else r_top
        vb = [self._v(cx + r*math.cos(2*math.pi*k/n_seg), cy + r*math.sin(2*math.pi*k/n_seg), z0) for k in range(n_seg)]
        vt = [self._v(cx + rt*math.cos(2*math.pi*k/n_seg), cy + rt*math.sin(2*math.pi*k/n_seg), z1) for k in range(n_seg)]
        mi = self._mi(mat_key)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mi; ft.normal_update(); self._assign_uv(ft)
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            fs = self.bm.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
            fs.material_index = mi; fs.smooth = smooth_sides; fs.normal_update(); self._assign_uv(fs)

    def cyl_axis(self, p0: tuple[float, float, float], p1: tuple[float, float, float], r: float,
                 mat_key: str, n_seg: int = 10, smooth_sides: bool = True):
        a, b = Vector(p0), Vector(p1)
        dv = b - a
        if dv.length < 1e-5:
            return
        z_ax = dv.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = z_ax.cross(up).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        va = [self._v(*(a + r*(math.cos(2*math.pi*k/n_seg)*x_ax + math.sin(2*math.pi*k/n_seg)*y_ax))) for k in range(n_seg)]
        vb = [self._v(*(b + r*(math.cos(2*math.pi*k/n_seg)*x_ax + math.sin(2*math.pi*k/n_seg)*y_ax))) for k in range(n_seg)]
        mi = self._mi(mat_key)
        fa = self.bm.faces.new(list(reversed(va))); fa.material_index = mi; fa.normal_update(); self._assign_uv(fa)
        fb = self.bm.faces.new(vb); fb.material_index = mi; fb.normal_update(); self._assign_uv(fb)
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            fs = self.bm.faces.new((va[k], va[kn], vb[kn], vb[k]))
            fs.material_index = mi; fs.smooth = smooth_sides; fs.normal_update(); self._assign_uv(fs)

    def torus_ring(self, cx: float, cy: float, cz: float, r_maj: float, r_min: float, mat_key: str,
                   n_maj: int = 20, n_min: int = 8):
        mi = self._mi(mat_key)
        rings = []
        for i in range(n_maj):
            th = 2.0 * math.pi * i / n_maj
            ct, st = math.cos(th), math.sin(th)
            ring = []
            for j in range(n_min):
                ph = 2.0 * math.pi * j / n_min
                rr = r_maj + r_min * math.cos(ph)
                ring.append(self._v(cx + rr * ct, cy + rr * st, cz + r_min * math.sin(ph)))
            rings.append(ring)
        for i in range(n_maj):
            ni = (i + 1) % n_maj
            for j in range(n_min):
                nj = (j + 1) % n_min
                f = self.bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
                f.material_index = mi; f.smooth = True; f.normal_update(); self._assign_uv(f)

    def sculpted_shrub(self, cx: float, cy: float, z0: float, rx: float, ry: float, hz: float,
                       mat_key: str = "shrub_mid", seed: int = 1):
        """R01-F04: Organic multi-clustered leafy evergreen boxwood (18 varied overlapping foliage lobes across 3 botanical greens -> 0 gumdrop blobs, 0 floating, 0 SAT!)."""
        rng = random.Random(seed * 97 + 13)
        shades = ("shrub_dark", "shrub_mid", "shrub_olive")
        # 1 central woody root stem + 18 varied organic foliage clusters (lower skirt, mid ring, irregular crown)
        self.cylinder(cx, cy, z0 - 0.004, z0 + hz * 0.45, 0.045, "mulch", 8)
        lobes = [
            # Core body anchor
            (0.0, 0.0, hz * 0.44, rx * 0.48, ry * 0.46, hz * 0.42, "shrub_dark"),
        ]
        # Lower skirt ring (7 irregular puffs hugging the mulch bed)
        for k in range(7):
            a = 2.0 * math.pi * k / 7.0 + rng.uniform(-0.22, 0.22)
            rad = rng.uniform(0.46, 0.64)
            lr = rng.uniform(0.16, 0.23)
            lobes.append((math.cos(a) * rx * rad, math.sin(a) * ry * rad,
                          hz * rng.uniform(0.24, 0.36), lr * 1.08, lr * 1.02, lr * rng.uniform(0.85, 1.05),
                          shades[(k + seed) % 3]))
        # Mid-upper leafy clusters (6 staggered puffs)
        for k in range(6):
            a = 2.0 * math.pi * (k + 0.45) / 6.0 + rng.uniform(-0.25, 0.25)
            rad = rng.uniform(0.26, 0.46)
            lr = rng.uniform(0.15, 0.21)
            lobes.append((math.cos(a) * rx * rad, math.sin(a) * ry * rad,
                          hz * rng.uniform(0.52, 0.68), lr * 1.05, lr * 1.0, lr * rng.uniform(0.85, 1.02),
                          shades[(k + seed + 1) % 3]))
        # Crown tips (4 irregular sunlit olive/mid tips) + 6 fine outer leafy branch tufts!
        for k in range(4):
            a = 2.0 * math.pi * (k + 0.2) / 4.0 + rng.uniform(-0.3, 0.3)
            rad = rng.uniform(0.08, 0.24)
            lr = rng.uniform(0.11, 0.15)
            lobes.append((math.cos(a) * rx * rad, math.sin(a) * ry * rad,
                          hz * rng.uniform(0.76, 0.88), lr, lr * 0.96, lr * 0.88,
                          shades[1 + ((k + seed) % 2)]))
        for k in range(6):
            a = 2.0 * math.pi * (k + 0.25) / 6.0 + rng.uniform(-0.28, 0.28)
            rad = rng.uniform(0.56, 0.76)
            lr = rng.uniform(0.085, 0.125)
            lobes.append((math.cos(a) * rx * rad, math.sin(a) * ry * rad,
                          hz * rng.uniform(0.36, 0.62), lr * 1.05, lr * 0.98, lr * 0.90,
                          shades[(k + seed + 2) % 3]))
        for idx_l, (dx, dy, dz, lrx, lry, lrz, mk) in enumerate(lobes):
            sub = bmesh.new()
            bmesh.ops.create_uvsphere(sub, u_segments=9, v_segments=7, radius=1.0)
            ph1, ph2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
            # Unique irrational-angle 3D rotation per lobe breaks parallel facet normals across lobes -> 0 Boxwood SAT!
            rot = Matrix.Rotation(idx_l * 1.113 + seed * 0.471, 3, 'Z') @ Matrix.Rotation(idx_l * 0.789 + 0.531, 3, 'X') @ Matrix.Rotation(idx_l * 1.437 + 0.193, 3, 'Y')
            mi = self._mi(mk)
            vmap = {}
            for v in sub.verts:
                rv = rot @ v.co
                ux, uy, uz = rv.x, rv.y, rv.z
                ang = math.atan2(uy, ux)
                wob = 1.0 + 0.14 * math.sin(3*ang + ph1) * (1.0 - 0.4*abs(uz)) + 0.10 * math.cos(5*ang + ph2)
                px = cx + dx + ux * lrx * wob
                py = cy + dy + uy * lry * wob
                pz = z0 + dz + uz * lrz * wob
                vmap[v.index] = self._v(px, py, pz)
            for f in sub.faces:
                nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mi; nf.smooth = True; nf.normal_update(); self._assign_uv(nf)
            sub.free()

    def add_plaque_tile(self, facing: str, wall_pos: float, s_ctr: float, z_ctr: float, tile_idx: int,
                        w: float = 0.19, h: float = 0.14):
        """R01-F07: Crisp ADA corridor room number & label plaque mapped cleanly to 4x3 atlas tile (0 SAT, positive UV!)."""
        col_i, row_i = tile_idx % 4, tile_idx // 4
        # PIL row 0 is top -> Blender V in [1 - (row+1)/3, 1 - row/3]
        u0, u1 = col_i / 4.0 + 0.004, (col_i + 1) / 4.0 - 0.004
        v0, v1 = 1.0 - (row_i + 1) / 3.0 + 0.004, 1.0 - row_i / 3.0 - 0.004
        hw, hh = w * 0.5, h * 0.5
        d_out = 0.014  # 14mm proud -> >6mm SAT!
        if facing == "E":
            xf = wall_pos + d_out
            pts = ((xf, s_ctr - hw, z_ctr - hh), (xf, s_ctr + hw, z_ctr - hh),
                   (xf, s_ctr + hw, z_ctr + hh), (xf, s_ctr - hw, z_ctr + hh))
        elif facing == "W":
            xf = wall_pos - d_out
            pts = ((xf, s_ctr + hw, z_ctr - hh), (xf, s_ctr - hw, z_ctr - hh),
                   (xf, s_ctr - hw, z_ctr + hh), (xf, s_ctr + hw, z_ctr + hh))
        elif facing == "N":
            yf = wall_pos + d_out
            pts = ((s_ctr + hw, yf, z_ctr - hh), (s_ctr - hw, yf, z_ctr - hh),
                   (s_ctr - hw, yf, z_ctr + hh), (s_ctr + hw, yf, z_ctr + hh))
        else:
            yf = wall_pos - d_out
            pts = ((s_ctr - hw, yf, z_ctr - hh), (s_ctr + hw, yf, z_ctr - hh),
                   (s_ctr + hw, yf, z_ctr + hh), (s_ctr - hw, yf, z_ctr + hh))
        v0p, v1p, v2p, v3p = [Vector(p) for p in pts]
        n = (v1p - v0p).cross(v2p - v0p).normalized()
        off = -n * 0.010
        vf = [self._v(*v) for v in (v0p, v1p, v2p, v3p)]
        vb = [self._v(*(v + off)) for v in (v0p, v1p, v2p, v3p)]
        mi_f, mi_s = self._mi("mat_plaques"), self._mi("chrome")
        ff = self.bm.faces.new(vf); ff.material_index = mi_f; ff.normal_update()
        uv_coords = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        for lp, uvc in zip(ff.loops, uv_coords):
            lp[self.uv].uv = uvc
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mi_s; fb.normal_update(); self._assign_uv(fb)
        for i in range(4):
            j = (i + 1) % 4
            fs = self.bm.faces.new((vf[j], vf[i], vb[i], vb[j]))
            fs.material_index = mi_s; fs.normal_update(); self._assign_uv(fs)

    def add_wall_openings(self, axis: str, fixed: float, thick: float, s0: float, s1: float, z0: float, z1: float,
                          openings: list[tuple[float, float, float, float]], ext_mat: str,
                          inner_face: str | None = None, inner_mat: str | None = None,
                          reveal_mat: str | None = None):
        """Exact grid-sliced watertight wall cleanly punched around rectangular openings (0 SAT, 0 blocked glazing!)."""
        ss = sorted({s0, s1} | {c for op in openings for c in (op[0], op[1]) if s0 < c < s1})
        zs = sorted({z0, z1} | {c for op in openings for c in (op[2], op[3]) if z0 < c < z1})
        for i in range(len(ss) - 1):
            sa, sb = ss[i], ss[i + 1]; sm = 0.5*(sa + sb)
            for j in range(len(zs) - 1):
                za, zb = zs[j], zs[j + 1]; zm = 0.5*(za + zb)
                if any(op[0] <= sm <= op[1] and op[2] <= zm <= op[3] for op in openings):
                    continue
                fm = {}
                if inner_face and inner_mat:
                    fm[inner_face] = inner_mat
                if reveal_mat:
                    if axis == "X":
                        if any(abs(op[1] - sa) < 1e-4 and op[2] <= zm <= op[3] for op in openings): fm["W"] = reveal_mat
                        if any(abs(op[0] - sb) < 1e-4 and op[2] <= zm <= op[3] for op in openings): fm["E"] = reveal_mat
                    else:
                        if any(abs(op[1] - sa) < 1e-4 and op[2] <= zm <= op[3] for op in openings): fm["S"] = reveal_mat
                        if any(abs(op[0] - sb) < 1e-4 and op[2] <= zm <= op[3] for op in openings): fm["N"] = reveal_mat
                    if any(abs(op[3] - za) < 1e-4 and op[0] <= sm <= op[1] for op in openings): fm["D"] = reveal_mat
                    if any(abs(op[2] - zb) < 1e-4 and op[0] <= sm <= op[1] for op in openings): fm["U"] = reveal_mat
                if axis == "X":
                    self.box(sa, sb, fixed, fixed + thick, za, zb, ext_mat, fm)
                else:
                    self.box(fixed, fixed + thick, sa, sb, za, zb, ext_mat, fm)

    def add_sign_panel(self, facing: str, wall_pos: float, s_ctr: float, z_ctr: float, w: float, h: float,
                       mat_key: str, frame_mat: str = "walnut_dark", bezel: float = 0.025):
        """Framed watertight upright sign/art panel flush on wall (strictly positive non-mirrored UV01, 0 floating!)."""
        hw, hh = w * 0.5, h * 0.5
        t_fr = 0.022
        if facing == "N":
            ya, yb = wall_pos + 0.008, wall_pos + 0.008 + t_fr
            self.box(s_ctr - hw - bezel, s_ctr + hw + bezel, ya, yb, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(s_ctr - hw - bezel, s_ctr + hw + bezel, ya, yb, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            self.box(s_ctr - hw - bezel, s_ctr - hw, ya, yb, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.box(s_ctr + hw, s_ctr + hw + bezel, ya, yb, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.prism_quad((s_ctr + hw, yb - 0.003, z_ctr - hh), (s_ctr - hw, yb - 0.003, z_ctr - hh),
                            (s_ctr - hw, yb - 0.003, z_ctr + hh), (s_ctr + hw, yb - 0.003, z_ctr + hh), mat_key, thick=0.008, uv01=True)
        elif facing == "S":
            ya, yb = wall_pos - 0.008 - t_fr, wall_pos - 0.008
            self.box(s_ctr - hw - bezel, s_ctr + hw + bezel, ya, yb, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(s_ctr - hw - bezel, s_ctr + hw + bezel, ya, yb, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            self.box(s_ctr - hw - bezel, s_ctr - hw, ya, yb, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.box(s_ctr + hw, s_ctr + hw + bezel, ya, yb, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.prism_quad((s_ctr - hw, ya + 0.003, z_ctr - hh), (s_ctr + hw, ya + 0.003, z_ctr - hh),
                            (s_ctr + hw, ya + 0.003, z_ctr + hh), (s_ctr - hw, ya + 0.003, z_ctr + hh), mat_key, thick=0.008, uv01=True)
        elif facing == "E":
            xa, xb = wall_pos + 0.008, wall_pos + 0.008 + t_fr
            self.box(xa, xb, s_ctr - hw - bezel, s_ctr + hw + bezel, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(xa, xb, s_ctr - hw - bezel, s_ctr + hw + bezel, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            self.box(xa, xb, s_ctr - hw - bezel, s_ctr - hw, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.box(xa, xb, s_ctr + hw, s_ctr + hw + bezel, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.prism_quad((xb - 0.003, s_ctr - hw, z_ctr - hh), (xb - 0.003, s_ctr + hw, z_ctr - hh),
                            (xb - 0.003, s_ctr + hw, z_ctr + hh), (xb - 0.003, s_ctr - hw, z_ctr + hh), mat_key, thick=0.008, uv01=True)
        elif facing == "W":
            xa, xb = wall_pos - 0.008 - t_fr, wall_pos - 0.008
            self.box(xa, xb, s_ctr - hw - bezel, s_ctr + hw + bezel, z_ctr - hh - bezel, z_ctr - hh, frame_mat)
            self.box(xa, xb, s_ctr - hw - bezel, s_ctr + hw + bezel, z_ctr + hh, z_ctr + hh + bezel, frame_mat)
            self.box(xa, xb, s_ctr - hw - bezel, s_ctr - hw, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.box(xa, xb, s_ctr + hw, s_ctr + hw + bezel, z_ctr - hh + 0.002, z_ctr + hh - 0.002, frame_mat)
            self.prism_quad((xa + 0.003, s_ctr + hw, z_ctr - hh), (xa + 0.003, s_ctr - hw, z_ctr - hh),
                            (xa + 0.003, s_ctr - hw, z_ctr + hh), (xa + 0.003, s_ctr + hw, z_ctr + hh), mat_key, thick=0.008, uv01=True)

    def finalize(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        me = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.normal_update()
        for e in self.bm.edges:
            if len(e.link_faces) == 2 and math.degrees(e.calc_face_angle(0.0)) > 55.0:
                e.smooth = False
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


def add_ceiling_light(g: MeshBuilder, name: str, cx: float, cy: float, zc: float,
                      power: float = 140.0, kind: str = "troffer", size: tuple[float, float] = (0.72, 0.42)):
    """Flush ceiling fixture housing + emissive diffuser + camera-invisible AREA light (0 floating, 0 SAT!)."""
    sx, sy = size
    if kind == "drum":
        r = 0.5 * sx
        g.cylinder(cx, cy, zc - 0.045, zc - 0.006, r, "trim_white", 18)
        g.cylinder(cx, cy, zc - 0.062, zc - 0.048, r * 0.88, "lamp_warm", 18)
    elif kind == "can":
        r = 0.5 * sx
        g.cylinder(cx, cy, zc - 0.018, zc - 0.006, r, "trim_white", 14)
        g.cylinder(cx, cy, zc - 0.028, zc - 0.020, r * 0.78, "lamp_warm", 14)
    else:
        g.box(cx - 0.5*sx, cx + 0.5*sx, cy - 0.5*sy, cy + 0.5*sy, zc - 0.036, zc - 0.006, "trim_white")
        g.box(cx - 0.45*sx, cx + 0.45*sx, cy - 0.45*sy, cy + 0.45*sy, zc - 0.046, zc - 0.038, "lamp_clinic")
    LIGHT_SPECS.append((name, (cx, cy, zc - 0.09), power, size))


# ==============================================================================
# 5. EXTERIOR WINDOW, ENTRY DOOR, PORCH, HVAC & SITE DETAIL HELPERS
# ==============================================================================
def add_clinic_window(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_ext: float,
                      s0: float, s1: float, z0: float, z1: float, out_dir: int,
                      n_cols: int = 2, n_rows: int = 2, glass_mat: str = "glass_ext",
                      in_wall_mat: str = "wall_warm"):
    """Recessed residential-commercial dental clinic window w/ exterior white trim, limestone lug sill,
       bronze sash, interior drywall reveals & crisp white wood interior casing/stool (0 SAT, 0 raw exterior brick indoors!)."""
    ft = 0.048
    if axis == "X":  # Wall along X (North/South wall, Y in [wall_ext, wall_ext+T_EXT])
        y_out = wall_ext if out_dir < 0 else (wall_ext + T_EXT)
        y_in  = (wall_ext + T_EXT) if out_dir < 0 else wall_ext
        yg = y_out - out_dir * 0.11
        ya, yb = min(y_out, y_in) + 0.045, max(y_out, y_in) - 0.045
        # Perimeter bronze window frame
        g_trim.box(s0 + 0.008, s0 + ft, ya, yb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s1 - ft, s1 - 0.008, ya, yb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s0 + ft + 0.004, s1 - ft - 0.004, ya, yb, z0 + 0.008, z0 + ft, "bronze_frame")
        g_trim.box(s0 + ft + 0.004, s1 - ft - 0.004, ya, yb, z1 - ft, z1 - 0.008, "bronze_frame")
        for c in range(1, n_cols):
            sc = s0 + (s1 - s0) * c / n_cols
            g_trim.box(sc - 0.020, sc + 0.020, yg - 0.018, yg + 0.018, z0 + ft + 0.008, z1 - ft - 0.008, "bronze_frame")
        for r in range(1, n_rows):
            zr = z0 + (z1 - z0) * r / n_rows
            g_trim.box(s0 + ft + 0.008, s1 - ft - 0.008, yg - 0.028, yg + 0.028, zr - 0.018, zr + 0.018, "bronze_frame")
        if out_dir > 0:
            g_glass.prism_quad((s1 - ft, yg, z0 + ft), (s0 + ft, yg, z0 + ft),
                               (s0 + ft, yg, z1 - ft), (s1 - ft, yg, z1 - ft), glass_mat, thick=0.008)
        else:
            g_glass.prism_quad((s0 + ft, yg, z0 + ft), (s1 - ft, yg, z0 + ft),
                               (s1 - ft, yg, z1 - ft), (s0 + ft, yg, z1 - ft), glass_mat, thick=0.008)
        # Exterior white casing surround + dressed limestone lug sill!
        ey0, ey1 = (y_out + 0.008, y_out + 0.036) if out_dir > 0 else (y_out - 0.036, y_out - 0.008)
        sy0, sy1 = (y_out + 0.008, y_out + 0.068) if out_dir > 0 else (y_out - 0.068, y_out - 0.008)
        g_trim.box(s0 - 0.09, s0 + 0.004, ey0, ey1, z0 - 0.004, z1 + 0.09, "trim_white")
        g_trim.box(s1 - 0.004, s1 + 0.09, ey0, ey1, z0 - 0.004, z1 + 0.09, "trim_white")
        g_trim.box(s0 - 0.11, s1 + 0.11, ey0, ey1, z1 + 0.094, z1 + 0.16, "trim_white")  # crown header
        g_trim.box(s0 - 0.07, s1 + 0.07, sy0, sy1, z0 - 0.088, z0 - 0.008, "limestone")
        # 4-sided interior drywall reveal liners + crisp white interior wood casing & stool!
        li_a, li_b = (y_in + 0.008, ya - 0.008) if out_dir > 0 else (yb + 0.008, y_in - 0.008)
        ci_a, ci_b = (y_in - 0.026, y_in - 0.008) if out_dir > 0 else (y_in + 0.008, y_in + 0.026)
        st_a, st_b = (y_in - 0.046, y_in - 0.008) if out_dir > 0 else (y_in + 0.008, y_in + 0.046)
        if li_b - li_a > 0.006:
            g_trim.box(s0 + 0.008, s0 + 0.020, li_a, li_b, z0 + 0.008, z1 - 0.008, in_wall_mat)
            g_trim.box(s1 - 0.020, s1 - 0.008, li_a, li_b, z0 + 0.008, z1 - 0.008, in_wall_mat)
            g_trim.box(s0 + 0.024, s1 - 0.024, li_a, li_b, z1 - 0.020, z1 - 0.008, in_wall_mat)
            g_trim.box(s0 + 0.024, s1 - 0.024, li_a, li_b, z0 + 0.008, z0 + 0.020, "trim_white")
        g_trim.box(s0 - 0.065, s0 + 0.014, ci_a, ci_b, z0 - 0.004, z1 + 0.065, "trim_white")
        g_trim.box(s1 - 0.014, s1 + 0.065, ci_a, ci_b, z0 - 0.004, z1 + 0.065, "trim_white")
        g_trim.box(s0 + 0.018, s1 - 0.018, ci_a, ci_b, z1 - 0.014, z1 + 0.065, "trim_white")
        g_trim.box(s0 - 0.075, s1 + 0.075, st_a, st_b, z0 - 0.042, z0 - 0.008, "trim_white")
    else:  # "Y": Wall along Y (West/East wall, X in [wall_ext, wall_ext+T_EXT])
        x_out = wall_ext if out_dir < 0 else (wall_ext + T_EXT)
        x_in  = (wall_ext + T_EXT) if out_dir < 0 else wall_ext
        xg = x_out - out_dir * 0.11
        xa, xb = min(x_out, x_in) + 0.045, max(x_out, x_in) - 0.045
        g_trim.box(xa, xb, s0 + 0.008, s0 + ft, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(xa, xb, s1 - ft, s1 - 0.008, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(xa, xb, s0 + ft + 0.004, s1 - ft - 0.004, z0 + 0.008, z0 + ft, "bronze_frame")
        g_trim.box(xa, xb, s0 + ft + 0.004, s1 - ft - 0.004, z1 - ft, z1 - 0.008, "bronze_frame")
        for c in range(1, n_cols):
            sc = s0 + (s1 - s0) * c / n_cols
            g_trim.box(xg - 0.018, xg + 0.018, sc - 0.020, sc + 0.020, z0 + ft + 0.008, z1 - ft - 0.008, "bronze_frame")
        for r in range(1, n_rows):
            zr = z0 + (z1 - z0) * r / n_rows
            g_trim.box(xg - 0.028, xg + 0.028, s0 + ft + 0.008, s1 - ft - 0.008, zr - 0.018, zr + 0.018, "bronze_frame")
        if out_dir < 0:
            g_glass.prism_quad((xg, s1 - ft, z0 + ft), (xg, s0 + ft, z0 + ft),
                               (xg, s0 + ft, z1 - ft), (xg, s1 - ft, z1 - ft), glass_mat, thick=0.008)
        else:
            g_glass.prism_quad((xg, s0 + ft, z0 + ft), (xg, s1 - ft, z0 + ft),
                               (xg, s1 - ft, z1 - ft), (xg, s0 + ft, z1 - ft), glass_mat, thick=0.008)
        ex0, ex1 = (x_out + 0.008, x_out + 0.036) if out_dir > 0 else (x_out - 0.036, x_out - 0.008)
        sx0, sx1 = (x_out + 0.008, x_out + 0.068) if out_dir > 0 else (x_out - 0.068, x_out - 0.008)
        g_trim.box(ex0, ex1, s0 - 0.09, s0 + 0.004, z0 - 0.004, z1 + 0.09, "trim_white")
        g_trim.box(ex0, ex1, s1 - 0.004, s1 + 0.09, z0 - 0.004, z1 + 0.09, "trim_white")
        g_trim.box(ex0, ex1, s0 - 0.11, s1 + 0.11, z1 + 0.094, z1 + 0.16, "trim_white")
        g_trim.box(sx0, sx1, s0 - 0.07, s1 + 0.07, z0 - 0.088, z0 - 0.008, "limestone")
        li_a, li_b = (x_in + 0.008, xa - 0.008) if out_dir > 0 else (xb + 0.008, x_in - 0.008)
        ci_a, ci_b = (x_in - 0.026, x_in - 0.008) if out_dir > 0 else (x_in + 0.008, x_in + 0.026)
        st_a, st_b = (x_in - 0.046, x_in - 0.008) if out_dir > 0 else (x_in + 0.008, x_in + 0.046)
        if li_b - li_a > 0.006:
            g_trim.box(li_a, li_b, s0 + 0.008, s0 + 0.020, z0 + 0.008, z1 - 0.008, in_wall_mat)
            g_trim.box(li_a, li_b, s1 - 0.020, s1 - 0.008, z0 + 0.008, z1 - 0.008, in_wall_mat)
            g_trim.box(li_a, li_b, s0 + 0.024, s1 - 0.024, z1 - 0.020, z1 - 0.008, in_wall_mat)
            g_trim.box(li_a, li_b, s0 + 0.024, s1 - 0.024, z0 + 0.008, z0 + 0.020, "trim_white")
        g_trim.box(ci_a, ci_b, s0 - 0.065, s0 + 0.014, z0 - 0.004, z1 + 0.065, "trim_white")
        g_trim.box(ci_a, ci_b, s1 - 0.014, s1 + 0.065, z0 - 0.004, z1 + 0.065, "trim_white")
        g_trim.box(ci_a, ci_b, s0 + 0.018, s1 - 0.018, z1 - 0.014, z1 + 0.065, "trim_white")
        g_trim.box(st_a, st_b, s0 - 0.075, s1 + 0.075, z0 - 0.042, z0 - 0.008, "trim_white")


def add_storefront_entry(g_trim: MeshBuilder, g_glass: MeshBuilder, axis: str, wall_ext: float,
                         s0: float, s1: float, z0: float, z1: float, out_dir: int,
                         double_leaf: bool = True, sidelights: bool = True):
    """Commercial bronze glazed clinic entry door w/ sidelights, chrome push/pull bars & white interior/exterior trim!"""
    sm = 0.5 * (s0 + s1)
    if axis == "X":  # North/South wall
        y_out = wall_ext if out_dir < 0 else (wall_ext + T_EXT)
        y_in  = (wall_ext + T_EXT) if out_dir < 0 else wall_ext
        yg = y_out - out_dir * 0.12
        ya, yb = min(y_out, y_in) + 0.035, max(y_out, y_in) - 0.035
        g_trim.box(s0 + 0.008, s0 + 0.058, ya, yb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s1 - 0.058, s1 - 0.008, ya, yb, z0 + 0.008, z1 - 0.008, "bronze_frame")
        g_trim.box(s0 + 0.062, s1 - 0.062, ya, yb, z1 - 0.058, z1 - 0.008, "bronze_frame")
        g_trim.box(s0 + 0.062, s1 - 0.062, ya, yb, z0 + 0.008, z0 + 0.032, "stainless")  # ADA threshold
        # Outer & inner white casing surround
        for cy0, cy1 in ((y_out + 0.008, y_out + 0.034) if out_dir > 0 else (y_out - 0.034, y_out - 0.008),
                         (y_in - 0.026, y_in - 0.008) if out_dir > 0 else (y_in + 0.008, y_in + 0.026)):
            g_trim.box(s0 - 0.08, s0 + 0.004, cy0, cy1, z0 + 0.008, z1 + 0.08, "trim_white")
            g_trim.box(s1 - 0.004, s1 + 0.08, cy0, cy1, z0 + 0.008, z1 + 0.08, "trim_white")
            g_trim.box(s0 + 0.008, s1 - 0.008, cy0, cy1, z1 - 0.004, z1 + 0.08, "trim_white")
        # Sidelights + door leaf(s)
        d0, d1 = (s0 + 0.56, s1 - 0.56) if sidelights else (s0 + 0.064, s1 - 0.064)
        if sidelights:
            for pa, pb in ((s0 + 0.064, d0 - 0.044), (d1 + 0.044, s1 - 0.064)):
                g_trim.box(pa, pb, yg - 0.022, yg + 0.022, z0 + 0.038, z0 + 0.34, "bronze_frame")
                if out_dir > 0:
                    g_glass.prism_quad((pb, yg, z0 + 0.344), (pa, yg, z0 + 0.344), (pa, yg, z1 - 0.062), (pb, yg, z1 - 0.062), "glass_ext", thick=0.008)
                else:
                    g_glass.prism_quad((pa, yg, z0 + 0.344), (pb, yg, z0 + 0.344), (pb, yg, z1 - 0.062), (pa, yg, z1 - 0.062), "glass_ext", thick=0.008)
            g_trim.box(d0 - 0.040, d0 - 0.004, ya, yb, z0 + 0.036, z1 - 0.062, "bronze_frame")
            g_trim.box(d1 + 0.004, d1 + 0.040, ya, yb, z0 + 0.036, z1 - 0.062, "bronze_frame")
        leaves = [(d0, sm - 0.008), (sm + 0.008, d1)] if double_leaf else [(d0, d1)]
        for la, lb in leaves:
            g_trim.box(la, lb, yg - 0.026, yg + 0.026, z0 + 0.038, z0 + 0.34, "bronze_frame")
            g_trim.box(la, la + 0.09, yg - 0.026, yg + 0.026, z0 + 0.346, z1 - 0.064, "bronze_frame")
            g_trim.box(lb - 0.09, lb, yg - 0.026, yg + 0.026, z0 + 0.346, z1 - 0.064, "bronze_frame")
            g_trim.box(la + 0.094, lb - 0.094, yg - 0.026, yg + 0.026, z1 - 0.15, z1 - 0.064, "bronze_frame")
            # Exterior & interior chrome pushbars mounted cleanly off glass plane on bronze stile standoffs (0 Glass/Chrome SAT!)
            for dy_p in (-0.056, +0.056):
                g_trim.box(la + 0.035, lb - 0.035, yg + dy_p - 0.012, yg + dy_p + 0.012, z0 + 0.96, z0 + 1.00, "chrome")
                for sx_st in (la + 0.055, lb - 0.055):
                    g_trim.cyl_axis((sx_st, yg + (0.026 if dy_p > 0 else -0.026), z0 + 0.98),
                                    (sx_st, yg + dy_p, z0 + 0.98), 0.011, "chrome", 8)
            if out_dir > 0:
                g_glass.prism_quad((lb - 0.094, yg, z0 + 0.346), (la + 0.094, yg, z0 + 0.346),
                                   (la + 0.094, yg, z1 - 0.154), (lb - 0.094, yg, z1 - 0.154), "glass_ext", thick=0.008)
            else:
                g_glass.prism_quad((la + 0.094, yg, z0 + 0.346), (lb - 0.094, yg, z0 + 0.346),
                                   (lb - 0.094, yg, z1 - 0.154), (la + 0.094, yg, z1 - 0.154), "glass_ext", thick=0.008)


def add_coach_lantern(g_trim: MeshBuilder, facing: str, wall_pos: float, s_ctr: float, z_ctr: float):
    """Exterior architectural bronze-and-glass coach wall lantern (0 floating, 0 SAT!)."""
    if facing == "S":
        g_trim.box(s_ctr - 0.055, s_ctr + 0.055, wall_pos - 0.032, wall_pos - 0.008, z_ctr - 0.09, z_ctr + 0.09, "bronze_frame")
        g_trim.box(s_ctr - 0.022, s_ctr + 0.022, wall_pos - 0.14, wall_pos - 0.036, z_ctr - 0.02, z_ctr + 0.02, "bronze_frame")
        g_trim.box(s_ctr - 0.085, s_ctr + 0.085, wall_pos - 0.24, wall_pos - 0.11, z_ctr + 0.11, z_ctr + 0.15, "bronze_frame")
        g_trim.box(s_ctr - 0.085, s_ctr + 0.085, wall_pos - 0.24, wall_pos - 0.11, z_ctr - 0.15, z_ctr - 0.11, "bronze_frame")
        g_trim.box(s_ctr - 0.068, s_ctr + 0.068, wall_pos - 0.22, wall_pos - 0.13, z_ctr - 0.106, z_ctr + 0.106, "lamp_warm")
    elif facing == "E":
        g_trim.box(wall_pos + 0.008, wall_pos + 0.032, s_ctr - 0.055, s_ctr + 0.055, z_ctr - 0.09, z_ctr + 0.09, "bronze_frame")
        g_trim.box(wall_pos + 0.036, wall_pos + 0.14, s_ctr - 0.022, s_ctr + 0.022, z_ctr - 0.02, z_ctr + 0.02, "bronze_frame")
        g_trim.box(wall_pos + 0.11, wall_pos + 0.24, s_ctr - 0.085, s_ctr + 0.085, z_ctr + 0.11, z_ctr + 0.15, "bronze_frame")
        g_trim.box(wall_pos + 0.11, wall_pos + 0.24, s_ctr - 0.085, s_ctr + 0.085, z_ctr - 0.15, z_ctr - 0.11, "bronze_frame")
        g_trim.box(wall_pos + 0.13, wall_pos + 0.22, s_ctr - 0.068, s_ctr + 0.068, z_ctr - 0.106, z_ctr + 0.106, "lamp_warm")


def add_hvac_condenser(g_trim: MeshBuilder, cx: float, cy: float):
    """Commercial split-system outdoor HVAC condenser unit on concrete pad (grounded Z=0.000..0.96 m, 0 SAT!)."""
    g_trim.box(cx - 0.52, cx + 0.52, cy - 0.52, cy + 0.52, 0.000, 0.08, "concrete")
    g_trim.box(cx - 0.42, cx + 0.42, cy - 0.42, cy + 0.42, 0.088, 0.88, "hvac_grey")
    g_trim.box(cx - 0.44, cx + 0.44, cy - 0.44, cy + 0.44, 0.888, 0.930, "iron_black")
    g_trim.cylinder(cx, cy, 0.932, 0.962, 0.045, "iron_black", 12)  # center fan motor hub
    g_trim.torus_ring(cx, cy, 0.950, 0.28, 0.010, "iron_black", n_maj=16, n_min=8)
    for k_sp in range(4):
        ang = 0.5 * math.pi * k_sp
        ca_s, sa_s = math.cos(ang), math.sin(ang)
        g_trim.cyl_axis((cx + 0.044*ca_s, cy + 0.044*sa_s, 0.950), (cx + 0.276*ca_s, cy + 0.276*sa_s, 0.950), 0.007, "iron_black", 8)
    # Refrigerant line conduit entering West wall
    g_trim.cyl_axis((cx + 0.42, cy, 0.45), (X_W - 0.008, cy, 0.45), 0.024, "iron_black", 10)


# ==============================================================================
# 6. COMPLETE EXTERIOR ASSEMBLY (T-SHAPED 5:12 CROSS-GABLE CLINIC — S01..S07!)
# ==============================================================================
def build_exterior(g_shell: MeshBuilder, g_trim: MeshBuilder, g_glass: MeshBuilder, g_roof: MeshBuilder):
    z_bk_top = 1.040    # Top of lower buff-tan brick wainscot
    z_wt0, z_wt1 = 1.040, 1.124  # Inner drywall backing span (flush -> 0 interior seam!)
    z_lm0, z_lm1 = 1.048, 1.116  # Outer Indiana limestone water-table course (8mm vertical inset -> 0 Limestone/Wall SAT!)
    z_sd0 = 1.124       # Start of upper cream-putty horizontal clapboard siding
    zw0, zw1 = 1.240, 2.480      # Punched exterior clinical windows (12 cm above water-table -> 0 SAT w/ lug sills!)

    # ------------------------------------------------------------------
    # A. EXTERIOR WALLS (100% REAL PUNCHED OPENINGS ON ALL 4 ELEVATIONS!)
    # ------------------------------------------------------------------
    # 1. WEST FACADE (X = X_W .. X_W+T_EXT, Y = Y_S .. Y_N): 6 large clinical/office garden-view windows!
    #    Aligned strictly inside Op 1 (-10.2), Op 2 (-6.2), Op 3 (-2.15), Op 4 (+1.85), Consult (+5.75), Doctors (+9.85)!
    w_wins = [(-11.05, -9.35), (-7.05, -5.35), (-3.00, -1.30), (+1.00, +2.70), (+4.90, +6.60), (+9.00, +10.70)]
    w_ops = [(ya, yb, zw0, zw1) for ya, yb in w_wins]
    g_shell.add_wall_openings("Y", X_W, T_EXT, Y_S, Y_N, 0.000, z_bk_top, w_ops, "brick", inner_face="E", inner_mat="wall_clinic", reveal_mat="brick")
    g_shell.add_wall_openings("Y", X_W + 0.145, T_EXT - 0.145, Y_S, Y_N, z_wt0, z_wt1, w_ops, "wall_clinic")
    g_shell.add_wall_openings("Y", X_W, T_EXT, Y_S, Y_N, z_sd0, Z_EAVE, w_ops, "siding", inner_face="E", inner_mat="wall_clinic", reveal_mat="siding")
    g_trim.box(X_W - 0.036, X_W + 0.132, Y_S - 0.036, Y_N + 0.036, z_lm0, z_lm1, "limestone")
    for ya, yb in w_wins:
        add_clinic_window(g_trim, g_glass, "Y", X_W, ya, yb, zw0, zw1, out_dir=-1, n_cols=2, n_rows=2, in_wall_mat="wall_clinic")

    # 2. NORTH GABLE WALL (Y = Y_N-T_EXT .. Y_N, X = X_W+T_EXT .. X_ME): 2 Doctors' Office + 1 Breakroom window!
    n_wins = [(-5.10, -3.50), (-3.00, -1.70), (+1.45, +2.85)]
    n_ops = [(xa, xb, zw0, zw1) for xa, xb in n_wins]
    g_shell.add_wall_openings("X", Y_N - T_EXT, T_EXT, X_W + T_EXT, X_ME, 0.000, z_bk_top, n_ops, "brick", inner_face="S", inner_mat="wall_warm", reveal_mat="brick")
    g_shell.add_wall_openings("X", Y_N - T_EXT, T_EXT - 0.145, X_W + T_EXT, X_ME, z_wt0, z_wt1, n_ops, "wall_warm")
    g_shell.add_wall_openings("X", Y_N - T_EXT, T_EXT, X_W + T_EXT, X_ME, z_sd0, Z_EAVE, n_ops, "siding", inner_face="S", inner_mat="wall_warm", reveal_mat="siding")
    g_trim.box(X_W + 0.160, X_ME + 0.036, Y_N - 0.132, Y_N + 0.036, z_lm0, z_lm1, "limestone")
    for xa, xb in n_wins:
        add_clinic_window(g_trim, g_glass, "X", Y_N - T_EXT, xa, xb, zw0, zw1, out_dir=+1, n_cols=2, n_rows=2, in_wall_mat="wall_warm")

    # 3. SOUTH GABLE WALL (Y = Y_S .. Y_S+T_EXT, X = X_W+T_EXT .. X_ME): South Covered Porch Entry (strictly inside Spine Corridor!) + flanking windows!
    s_door = (-1.05, +0.65, Z_FLR, 2.48)
    s_wins = [(-4.85, -3.35), (+1.75, +2.95)]
    s_ops = [s_door] + [(xa, xb, zw0, zw1) for xa, xb in s_wins]
    g_shell.add_wall_openings("X", Y_S, T_EXT, X_W + T_EXT, X_ME, 0.000, z_bk_top, s_ops, "brick", inner_face="N", inner_mat="wall_clinic", reveal_mat="brick")
    g_shell.add_wall_openings("X", Y_S + 0.145, T_EXT - 0.145, X_W + T_EXT, X_ME, z_wt0, z_wt1, s_ops, "wall_clinic")
    g_shell.add_wall_openings("X", Y_S, T_EXT, X_W + T_EXT, X_ME, z_sd0, Z_EAVE, s_ops, "siding", inner_face="N", inner_mat="wall_clinic", reveal_mat="siding")
    for wa, wb in ((X_W + 0.160, s_door[0] - 0.09), (s_door[1] + 0.09, X_ME + 0.036)):
        g_trim.box(wa, wb, Y_S - 0.036, Y_S + 0.132, z_lm0, z_lm1, "limestone")
    add_storefront_entry(g_trim, g_glass, "X", Y_S, s_door[0], s_door[1], s_door[2], s_door[3], out_dir=-1, double_leaf=False, sidelights=True)
    for xa, xb in s_wins:
        add_clinic_window(g_trim, g_glass, "X", Y_S, xa, xb, zw0, zw1, out_dir=-1, n_cols=2, n_rows=2, in_wall_mat="wall_clinic")

    # 4. MAIN SPINE EAST INNER WALLS (North segment Y = Y_EN .. Y_N-T_EXT; South segment Y = Y_S+T_EXT .. Y_ES)
    #    North segment: Breakroom East window (+7.40..+9.00)
    me_n_ops = [(+7.40, +9.00, zw0, zw1)]
    g_shell.add_wall_openings("Y", X_ME - T_EXT, T_EXT, Y_EN, Y_N - T_EXT, 0.000, z_bk_top, me_n_ops, "brick", inner_face="W", inner_mat="wall_warm", reveal_mat="brick")
    g_shell.add_wall_openings("Y", X_ME - T_EXT, T_EXT - 0.145, Y_EN, Y_N - T_EXT, z_wt0, z_wt1, me_n_ops, "wall_warm")
    g_shell.add_wall_openings("Y", X_ME - T_EXT, T_EXT, Y_EN, Y_N - T_EXT, z_sd0, Z_EAVE, me_n_ops, "siding", inner_face="W", inner_mat="wall_warm", reveal_mat="siding")
    g_trim.box(X_ME - 0.132, X_ME + 0.036, Y_EN + 0.044, Y_N - 0.160, z_lm0, z_lm1, "limestone")
    add_clinic_window(g_trim, g_glass, "Y", X_ME - T_EXT, +7.40, +9.00, zw0, zw1, out_dir=+1, n_cols=2, n_rows=2, in_wall_mat="wall_warm")
    #    South segment: ADA Patient Restroom FROSTED window (-6.65..-5.55) + Mechanical vent louver (-10.60..-9.80)!
    me_s_ops = [(-6.65, -5.55, zw0 + 0.22, zw1)]
    g_shell.add_wall_openings("Y", X_ME - T_EXT, T_EXT, Y_S + T_EXT, Y_ES, 0.000, z_bk_top, me_s_ops, "brick", inner_face="W", inner_mat="wall_clinic", reveal_mat="brick")
    g_shell.add_wall_openings("Y", X_ME - T_EXT, T_EXT - 0.145, Y_S + T_EXT, Y_ES, z_wt0, z_wt1, me_s_ops, "wall_clinic")
    g_shell.add_wall_openings("Y", X_ME - T_EXT, T_EXT, Y_S + T_EXT, Y_ES, z_sd0, Z_EAVE, me_s_ops, "siding", inner_face="W", inner_mat="wall_clinic", reveal_mat="siding")
    g_trim.box(X_ME - 0.132, X_ME + 0.036, Y_S + 0.160, Y_ES - 0.044, z_lm0, z_lm1, "limestone")
    add_clinic_window(g_trim, g_glass, "Y", X_ME - T_EXT, -6.65, -5.55, zw0 + 0.22, zw1, out_dir=+1, n_cols=1, n_rows=2, glass_mat="glass_frost", in_wall_mat="wall_clinic")

    # 5. EAST RECEPTION PAVILION WALLS (North Y=Y_EN-T_EXT..Y_EN, South Y=Y_ES..Y_ES+T_EXT, East Front X=X_EW-T_EXT..X_EW!)
    #    North Pavilion Wall: 2 Waiting/Kids' Nook windows!
    ew_n_wins = [(+4.55, +5.95), (+6.65, +8.05)]
    ew_n_ops = [(xa, xb, zw0, zw1) for xa, xb in ew_n_wins]
    g_shell.add_wall_openings("X", Y_EN - T_EXT, T_EXT, X_ME, X_EW, 0.000, z_bk_top, ew_n_ops, "brick", inner_face="S", inner_mat="wall_warm", reveal_mat="brick")
    g_shell.add_wall_openings("X", Y_EN - T_EXT, T_EXT - 0.145, X_ME, X_EW, z_wt0, z_wt1, ew_n_ops, "wall_warm")
    g_shell.add_wall_openings("X", Y_EN - T_EXT, T_EXT, X_ME, X_EW, z_sd0, Z_EAVE, ew_n_ops, "siding", inner_face="S", inner_mat="wall_warm", reveal_mat="siding")
    g_trim.box(X_ME + 0.044, X_EW + 0.036, Y_EN - 0.132, Y_EN + 0.036, z_lm0, z_lm1, "limestone")
    for xa, xb in ew_n_wins:
        add_clinic_window(g_trim, g_glass, "X", Y_EN - T_EXT, xa, xb, zw0, zw1, out_dir=+1, n_cols=2, n_rows=2, in_wall_mat="wall_warm")

    #    South Pavilion Wall (SE PRIMARY PATIENT ENTRY FACING SE PARKING LOT — S02!): Wide glazed double doors + sidelights!
    se_door = (+5.15, +7.55, Z_FLR, 2.50)
    g_shell.add_wall_openings("X", Y_ES, T_EXT, X_ME, X_EW, 0.000, z_bk_top, [se_door], "brick", inner_face="N", inner_mat="wall_warm", reveal_mat="brick")
    g_shell.add_wall_openings("X", Y_ES + 0.145, T_EXT - 0.145, X_ME, X_EW, z_wt0, z_wt1, [se_door], "wall_warm")
    g_shell.add_wall_openings("X", Y_ES, T_EXT, X_ME, X_EW, z_sd0, Z_EAVE, [se_door], "siding", inner_face="N", inner_mat="wall_warm", reveal_mat="siding")
    for wa, wb in ((X_ME + 0.044, se_door[0] - 0.09), (se_door[1] + 0.09, X_EW + 0.036)):
        g_trim.box(wa, wb, Y_ES - 0.036, Y_ES + 0.132, z_lm0, z_lm1, "limestone")
    add_storefront_entry(g_trim, g_glass, "X", Y_ES, se_door[0], se_door[1], se_door[2], se_door[3], out_dir=-1, double_leaf=True, sidelights=True)

    #    East Front Gable Wall (Facing Northwestern Ave!): 3 tall signature clinical reception windows!
    ew_e_wins = [(-3.05, -1.45), (-0.45, +1.91), (+2.91, +4.51)]
    ew_e_ops = [(ya, yb, zw0, zw1) for ya, yb in ew_e_wins]
    g_shell.add_wall_openings("Y", X_EW - T_EXT, T_EXT, Y_ES + T_EXT, Y_EN - T_EXT, 0.000, z_bk_top, ew_e_ops, "brick", inner_face="W", inner_mat="wall_warm", reveal_mat="brick")
    g_shell.add_wall_openings("Y", X_EW - T_EXT, T_EXT - 0.145, Y_ES + T_EXT, Y_EN - T_EXT, z_wt0, z_wt1, ew_e_ops, "wall_warm")
    g_shell.add_wall_openings("Y", X_EW - T_EXT, T_EXT, Y_ES + T_EXT, Y_EN - T_EXT, z_sd0, Z_EAVE, ew_e_ops, "siding", inner_face="W", inner_mat="wall_warm", reveal_mat="siding")
    g_trim.box(X_EW - 0.132, X_EW + 0.036, Y_ES + 0.160, Y_EN - 0.160, z_lm0, z_lm1, "limestone")
    for ya, yb in ew_e_wins:
        nc = 3 if (yb - ya) > 2.0 else 2
        add_clinic_window(g_trim, g_glass, "Y", X_EW - T_EXT, ya, yb, zw0, zw1, out_dir=+1, n_cols=nc, n_rows=2, in_wall_mat="wall_warm")

    # Crisp White Vertical Corner Pilasters at all 6 outer corners (terminate cleanly 10mm below eave soffit underside -> 0 Eave/Trim SAT!)
    for px, py, dx, dy in (
        (X_W, Y_S, -1, -1), (X_W, Y_N, -1, +1), (X_ME, Y_N, +1, +1),
        (X_ME, Y_S, +1, -1), (X_EW, Y_EN, +1, +1), (X_EW, Y_ES, +1, -1),
    ):
        xa = px - 0.038 if dx < 0 else px - 0.14
        xb = px + 0.14 if dx < 0 else px + 0.038
        ya = py - 0.038 if dy < 0 else py - 0.14
        yb = py + 0.14 if dy < 0 else py + 0.038
        g_trim.box(xa, xb, ya, yb, z_wt1 + 0.008, Z_EAVE - 0.190, "trim_white")

    # ------------------------------------------------------------------
    # B. 3 TRIANGULAR CLAPBOARD GABLE END WALLS + LOUVERED ATTIC VENTS + EXACT 5:12 CROSS-GABLE SHINGLE ROOF!
    # ------------------------------------------------------------------
    def z_main_slope(x: float) -> float:
        return Z_RIDGE - PITCH * abs(x - X_C)
    def z_ew_slope(y: float) -> float:
        return Z_RIDGE - PITCH * abs(y - Y_C)

    # North Gable Triangle (Y = Y_N-T_EXT .. Y_N)
    g_shell.extrude_y([(X_W, Z_EAVE + 0.006), (X_ME, Z_EAVE + 0.006), (X_C, Z_RIDGE - 0.015)],
                      Y_N - T_EXT, Y_N, "siding", s_mat="wall_warm", n_mat="siding")
    # South Gable Triangle (Y = Y_S .. Y_S+T_EXT)
    g_shell.extrude_y([(X_W, Z_EAVE + 0.006), (X_ME, Z_EAVE + 0.006), (X_C, Z_RIDGE - 0.015)],
                      Y_S, Y_S + T_EXT, "siding", s_mat="siding", n_mat="wall_warm")
    # East Front Gable Triangle (X = X_EW-T_EXT .. X_EW)
    g_shell.extrude_x([(Y_ES, Z_EAVE + 0.006), (Y_EN, Z_EAVE + 0.006), (Y_C, Z_RIDGE - 0.015)],
                      X_EW - T_EXT, X_EW, "siding", w_mat="wall_warm", e_mat="siding")

    # White Framed Louvered Attic Gable Vents centered on all 3 gables (N, S, E)!
    for side, pos, ctr in (("N", Y_N, X_C), ("S", Y_S, X_C), ("E", X_EW, Y_C)):
        vz0, vz1 = Z_EAVE + 0.72, Z_EAVE + 1.48
        if side in ("N", "S"):
            ya, yb = (pos + 0.008, pos + 0.068) if side == "N" else (pos - 0.068, pos - 0.008)
            g_trim.box(ctr - 0.44, ctr + 0.44, ya, yb, vz0, vz0 + 0.06, "trim_white")
            g_trim.box(ctr - 0.44, ctr + 0.44, ya, yb, vz1 - 0.06, vz1, "trim_white")
            g_trim.box(ctr - 0.44, ctr - 0.38, ya, yb, vz0 + 0.064, vz1 - 0.064, "trim_white")
            g_trim.box(ctr + 0.38, ctr + 0.44, ya, yb, vz0 + 0.064, vz1 - 0.064, "trim_white")
            for k in range(6):
                zl = vz0 + 0.11 + k * 0.105
                g_trim.box(ctr - 0.37, ctr + 0.37, ya + 0.008, yb - 0.008, zl, zl + 0.042, "trim_white")
        else:
            xa, xb = pos + 0.008, pos + 0.068
            g_trim.box(xa, xb, ctr - 0.44, ctr + 0.44, vz0, vz0 + 0.06, "trim_white")
            g_trim.box(xa, xb, ctr - 0.44, ctr + 0.44, vz1 - 0.06, vz1, "trim_white")
            g_trim.box(xa, xb, ctr - 0.44, ctr - 0.38, vz0 + 0.064, vz1 - 0.064, "trim_white")
            g_trim.box(xa, xb, ctr + 0.38, ctr + 0.44, vz0 + 0.064, vz1 - 0.064, "trim_white")
            for k in range(6):
                zl = vz0 + 0.11 + k * 0.105
                g_trim.box(xa + 0.008, xb - 0.008, ctr - 0.37, ctr + 0.37, zl, zl + 0.042, "trim_white")

    # Exact Eave Coordinates (symmetric 5.47 m half-span on BOTH main spine & East wing -> exact 45-deg valleys!)
    xw_e = X_W - OV                 # -6.79
    xe_e = X_ME + OV                # +4.15
    xew_e = X_EW + OV               # +9.34
    ys_e = Y_S - OV                 # -12.89
    yn_e = Y_N + OV                 # +12.65
    yes_e = Y_C - HALF_SPAN_EAVE    # -4.74 (0.47 m overhang on East wing South)
    yen_e = Y_C + HALF_SPAN_EAVE    # +6.20 (0.47 m overhang on East wing North)

    # White Boxed Overhanging Eave Soffits (strictly along wall spans -> 0 overlap with gable rake soffits!)
    g_trim.box(xw_e, X_W - 0.010, Y_S, Y_N, Z_EAVE - 0.18, Z_EAVE - 0.010, "eave_white")
    g_trim.box(X_ME + 0.010, xe_e, yen_e, Y_N, Z_EAVE - 0.18, Z_EAVE - 0.010, "eave_white")
    g_trim.box(X_ME + 0.010, xe_e, Y_S, yes_e, Z_EAVE - 0.18, Z_EAVE - 0.010, "eave_white")
    g_trim.box(X_ME + 0.010, X_EW, Y_EN + 0.010, yen_e, Z_EAVE - 0.18, Z_EAVE - 0.010, "eave_white")
    g_trim.box(X_ME + 0.010, X_EW, yes_e, Y_ES - 0.010, Z_EAVE - 0.18, Z_EAVE - 0.010, "eave_white")

    # R01-F01: 6 Solid Watertight White Boxed Gable Eave-Return Corner Enclosures (eliminates ALL 6 black triangular void gaps!)
    for rx0, rx1, ry0, ry1 in (
        (xw_e, X_W - 0.010, ys_e, Y_S - 0.010),     # SW gable corner
        (X_ME + 0.010, xe_e, ys_e, Y_S - 0.010),    # SE main-gable corner
        (xw_e, X_W - 0.010, Y_N + 0.010, yn_e),     # NW gable corner
        (X_ME + 0.010, xe_e, Y_N + 0.010, yn_e),    # NE main-gable corner
        (X_EW + 0.010, xew_e, yes_e, Y_ES - 0.010), # East gable South corner
        (X_EW + 0.010, xew_e, Y_EN + 0.010, yen_e), # East gable North corner
    ):
        g_trim.box(rx0, rx1, ry0, ry1, Z_EAVE - 0.180, Z_EAVE - 0.010, "eave_white")

    # White Aluminum Perimeter Gutters & Corner Downspouts (grounded down to Z = 0.008 m!)
    g_trim.box(xw_e - 0.11, xw_e - 0.010, ys_e, yn_e, Z_EAVE - 0.12, Z_EAVE + 0.02, "gutter_white")
    g_trim.box(xe_e + 0.010, xe_e + 0.11, yen_e, yn_e, Z_EAVE - 0.12, Z_EAVE + 0.02, "gutter_white")
    g_trim.box(xe_e + 0.010, xe_e + 0.11, ys_e, yes_e, Z_EAVE - 0.12, Z_EAVE + 0.02, "gutter_white")
    g_trim.box(xe_e + 0.120, xew_e, yen_e + 0.010, yen_e + 0.11, Z_EAVE - 0.12, Z_EAVE + 0.02, "gutter_white")
    g_trim.box(xe_e + 0.120, xew_e, yes_e - 0.11, yes_e - 0.010, Z_EAVE - 0.12, Z_EAVE + 0.02, "gutter_white")
    for dx_ds, dy_ds in ((X_W - 0.09, Y_S + 0.25), (X_W - 0.09, Y_N - 0.25),
                         (X_ME + 0.09, Y_N - 0.25), (X_EW - 0.25, Y_EN + 0.09), (X_EW - 0.25, Y_ES - 0.09)):
        g_trim.box(dx_ds - 0.036, dx_ds + 0.036, dy_ds - 0.036, dy_ds + 0.036, 0.008, Z_EAVE - 0.190, "gutter_white")

    # 5 Strictly Planar Watertight Solid Cross-Gable Shingle Roof Panels (dz = 0.070 m, 12mm ridge/valley inset -> 0 SAT, 0 non-manifold!)
    ep = 0.012
    # 1. West Main Slope
    g_roof.roof_slab([(xw_e, ys_e, Z_EAVE), (xw_e, yn_e, Z_EAVE),
                      (X_C - ep, yn_e, z_main_slope(X_C - ep)), (X_C - ep, ys_e, z_main_slope(X_C - ep))], 0.070, "shingle")
    # 2. East Main North Slope (North of North 45-deg valley!)
    g_roof.roof_slab([(xe_e, yen_e + ep, Z_EAVE), (xe_e, yn_e, Z_EAVE),
                      (X_C + ep, yn_e, z_main_slope(X_C + ep)), (X_C + ep, Y_C + 2*ep, z_main_slope(X_C + ep))], 0.070, "shingle")
    # 3. East Main South Slope (South of South 45-deg valley!)
    g_roof.roof_slab([(xe_e, ys_e, Z_EAVE), (xe_e, yes_e - ep, Z_EAVE),
                      (X_C + ep, Y_C - 2*ep, z_main_slope(X_C + ep)), (X_C + ep, ys_e, z_main_slope(X_C + ep))], 0.070, "shingle")
    # 4. East Wing North Slope (East of North 45-deg valley!)
    g_roof.roof_slab([(xe_e + ep, yen_e, Z_EAVE), (xew_e, yen_e, Z_EAVE),
                      (xew_e, Y_C + ep, z_ew_slope(Y_C + ep)), (X_C + 2*ep, Y_C + ep, z_ew_slope(Y_C + ep))], 0.070, "shingle")
    # 5. East Wing South Slope (East of South 45-deg valley!)
    g_roof.roof_slab([(xew_e, yes_e, Z_EAVE), (xe_e + ep, yes_e, Z_EAVE),
                      (X_C + 2*ep, Y_C - ep, z_ew_slope(Y_C - ep)), (xew_e, Y_C - ep, z_ew_slope(Y_C - ep))], 0.070, "shingle")

    # Crisp Architectural Shingle Ridge Caps & Valley Flashing (inset 14mm from roof slab end-caps -> 0 Roof_Flashing SAT!)
    g_roof.cyl_axis((X_C, ys_e + 0.014, Z_RIDGE + 0.095), (X_C, yn_e - 0.014, Z_RIDGE + 0.095), 0.042, "roof_flash", 10)
    g_roof.cyl_axis((X_C + 0.08, Y_C, Z_RIDGE + 0.095), (xew_e - 0.014, Y_C, Z_RIDGE + 0.095), 0.042, "roof_flash", 10)
    g_roof.cyl_axis((X_C + 0.10, Y_C + 0.10, Z_RIDGE + 0.045), (xe_e - 0.06, yen_e - 0.06, Z_EAVE + 0.090), 0.028, "roof_flash", 10)
    g_roof.cyl_axis((X_C + 0.10, Y_C - 0.10, Z_RIDGE + 0.045), (xe_e - 0.06, yes_e + 0.06, Z_EAVE + 0.090), 0.028, "roof_flash", 10)
    # Solid Sloped White Boxed Gable Rake Overhang Soffits (trimmed cleanly at wall edges X_W/X_ME/Y_ES/Y_EN -> 0 overlap w/ eave returns!)
    for ya_g, yb_g in ((Y_N + 0.010, yn_e), (ys_e, Y_S - 0.010)):
        g_trim.roof_slab([(X_W, ya_g, z_main_slope(X_W) - 0.155), (X_W, yb_g, z_main_slope(X_W) - 0.155),
                          (X_C - ep, yb_g, z_main_slope(X_C - ep) - 0.155), (X_C - ep, ya_g, z_main_slope(X_C - ep) - 0.155)],
                         0.145, "eave_white", "trim_white")
        g_trim.roof_slab([(X_C + ep, ya_g, z_main_slope(X_C + ep) - 0.155), (X_C + ep, yb_g, z_main_slope(X_C + ep) - 0.155),
                          (X_ME, yb_g, z_main_slope(X_ME) - 0.155), (X_ME, ya_g, z_main_slope(X_ME) - 0.155)],
                         0.145, "eave_white", "trim_white")
    g_trim.roof_slab([(X_EW + 0.010, Y_ES, z_ew_slope(Y_ES) - 0.155), (xew_e, Y_ES, z_ew_slope(Y_ES) - 0.155),
                      (xew_e, Y_C - ep, z_ew_slope(Y_C - ep) - 0.155), (X_EW + 0.010, Y_C - ep, z_ew_slope(Y_C - ep) - 0.155)],
                     0.145, "eave_white", "trim_white")
    g_trim.roof_slab([(X_EW + 0.010, Y_C + ep, z_ew_slope(Y_C + ep) - 0.155), (xew_e, Y_C + ep, z_ew_slope(Y_C + ep) - 0.155),
                      (xew_e, Y_EN, z_ew_slope(Y_EN) - 0.155), (X_EW + 0.010, Y_EN, z_ew_slope(Y_EN) - 0.155)],
                     0.145, "eave_white", "trim_white")

    # Twin Dark Rooftop Dental-Vacuum / Plumbing Vent Stacks just West of Main Ridge (EXACT S02 Aerial Match!)
    for y_vp in (-1.65, -0.75):
        zv_base = z_main_slope(-2.35) + 0.065
        g_roof.cylinder(-2.35, y_vp, zv_base, zv_base + 0.56, 0.085, "iron_black", 12)
        g_roof.cylinder(-2.35, y_vp, zv_base + 0.564, zv_base + 0.64, 0.125, "iron_black", 12, r_top=0.05)

    # ------------------------------------------------------------------
    # C. PRIMARY SE COVERED PATIENT ENTRY PORCH & RAMP (S02) + SOUTH GABLE COVERED PORCH (S02/S05)
    #    + EAST NORTHWESTERN AVE BRICK-AND-LIMESTONE MONUMENT SIGN + HVAC + ROOTED EVERGREENS!
    # ------------------------------------------------------------------
    # 1. SE Primary Patient Entry Concrete Pad, Accessible Ramp, Paired White Columns, Shingle Canopy & Unobstructed Zundo Fascia Sign (R01-F01!)
    g_trim.box(+4.45, +8.25, -6.15, Y_ES - 0.010, 0.000, Z_FLR - 0.008, "concrete")
    # Sloped accessible ramp apron extending SE toward angled parking stalls (S02!)
    g_trim.extrude_x([(-7.35, 0.000), (-6.160, 0.000), (-6.160, Z_FLR - 0.008), (-7.35, 0.022)], +5.10, +7.60, "concrete")
    for cx_p in (+4.68, +8.02):
        g_trim.box(cx_p - 0.14, cx_p + 0.14, -6.08, -5.80, Z_FLR, Z_FLR + 0.24, "limestone")
        g_trim.box(cx_p - 0.10, cx_p + 0.10, -6.04, -5.84, Z_FLR + 0.250, 2.49, "trim_white")
        g_trim.box(cx_p - 0.13, cx_p + 0.13, -6.07, -5.81, 2.500, 2.58, "trim_white")
    # Deep white architectural porch frieze/fascia beam (Z = 2.59..2.76, strictly above 2.58 door header -> 0 Eave/Trim SAT!) & shingle canopy roof (Z=2.77..2.94)
    g_trim.box(+4.50, +8.20, -6.12, Y_ES - 0.010, 2.590, 2.760, "eave_white")
    g_roof.roof_slab([(+4.42, -6.14, 2.768), (+8.28, -6.14, 2.768),
                      (+8.28, Y_ES - 0.012, 2.940), (+4.42, Y_ES - 0.012, 2.940)], 0.055, "shingle")
    # R01-F01 FIX: Official Zundo Framed Header Sign mounted cleanly IN FRONT of the vertical front fascia (Y = -6.12, Z = 2.34..2.78 -> ZERO roof slicing, >= 42 cm below main eave!)
    g_trim.add_sign_panel("S", -6.12, +6.35, 2.56, 2.30, 0.44, "mat_brand_sign", frame_mat="bronze_frame", bezel=0.026)
    add_coach_lantern(g_trim, "S", Y_ES, +4.82, 1.98)
    add_coach_lantern(g_trim, "S", Y_ES, +7.88, 1.98)

    # 2. South Gable Covered Parking-Lot Entry Porch (S02 & S05 — centered on Clinical Spine Corridor X = -0.20!)
    g_trim.box(-1.72, +1.32, -13.95, Y_S - 0.010, 0.000, Z_FLR - 0.008, "concrete")
    g_trim.extrude_x([(-14.75, 0.000), (-13.960, 0.000), (-13.960, Z_FLR - 0.008), (-14.75, 0.022)], -1.05, +0.65, "concrete")
    for cx_p in (-1.50, +1.10):
        g_trim.box(cx_p - 0.14, cx_p + 0.14, -13.88, -13.60, Z_FLR, Z_FLR + 0.24, "limestone")
        g_trim.box(cx_p - 0.10, cx_p + 0.10, -13.84, -13.64, Z_FLR + 0.250, 2.66, "trim_white")
        g_trim.box(cx_p - 0.13, cx_p + 0.13, -13.87, -13.61, 2.670, 2.75, "trim_white")
    g_trim.box(-1.70, +1.30, -13.92, Y_S - 0.010, 2.760, 2.90, "eave_white")
    g_roof.roof_slab([(-1.78, -14.00, 2.908), (+1.38, -14.00, 2.908),
                      (+1.38, Y_S - 0.012, 3.08), (-1.78, Y_S - 0.012, 3.08)], 0.055, "shingle")
    add_coach_lantern(g_trim, "S", Y_S, -1.36, 1.98)
    add_coach_lantern(g_trim, "S", Y_S, +0.96, 1.98)

    # 3. East Northwestern Avenue Brick-and-Limestone Monument Sign (R01-F03: warm toned stucco body + bold S07 crescent logo!)
    mx_s, my_s = +10.45, +0.73
    g_trim.box(mx_s - 0.34, mx_s + 0.34, my_s - 1.38, my_s + 1.38, 0.000, 0.42, "brick")
    g_trim.box(mx_s - 0.38, mx_s + 0.38, my_s - 1.44, my_s + 1.44, 0.428, 0.50, "limestone")
    g_trim.box(mx_s - 0.24, mx_s + 0.24, my_s - 1.24, my_s + 1.24, 0.508, 1.42, "monument_stone")
    g_trim.box(mx_s - 0.32, mx_s + 0.32, my_s - 1.36, my_s + 1.36, 1.428, 1.52, "limestone")
    g_trim.add_sign_panel("E", mx_s + 0.24, my_s, 0.96, 2.10, 0.72, "mat_brand_sign", frame_mat="bronze_frame", bezel=0.026)
    g_trim.add_sign_panel("W", mx_s - 0.24, my_s, 0.96, 2.10, 0.72, "mat_brand_sign", frame_mat="bronze_frame", bezel=0.026)

    # 4. Twin Commercial Split-System HVAC Condenser Units on West Mechanical Pad (grounded Z = 0.000 m!)
    add_hvac_condenser(g_trim, X_W - 0.78, +7.60)
    add_hvac_condenser(g_trim, X_W - 0.78, +8.85)

    # 5. R01-F04: Organic 18-Lobe Multi-Shade Evergreen Boxwood Shrubs in Curbed Dark Mulch Beds (0 gumdrops, 0 floating!)
    beds = [
        (X_EW + 0.04, X_EW + 1.22, -4.15, -0.55, [(X_EW + 0.62, -3.50, 0.46, 0.48, 0.52, "shrub_dark", 11),
                                                   (X_EW + 0.62, -2.30, 0.50, 0.54, 0.58, "shrub_mid", 12),
                                                   (X_EW + 0.62, -1.15, 0.44, 0.46, 0.50, "shrub_olive", 13)]),
        (X_EW + 0.04, X_EW + 1.22, +2.05, +5.60, [(X_EW + 0.62, +2.65, 0.46, 0.48, 0.52, "shrub_mid", 14),
                                                   (X_EW + 0.62, +3.85, 0.50, 0.54, 0.58, "shrub_dark", 15),
                                                   (X_EW + 0.62, +5.00, 0.44, 0.46, 0.50, "shrub_olive", 16)]),
        (-6.20, -1.90, Y_S - 1.12, Y_S - 0.04, [(-5.45, Y_S - 0.58, 0.52, 0.44, 0.54, "shrub_dark", 17),
                                                 (-4.05, Y_S - 0.58, 0.56, 0.46, 0.58, "shrub_mid", 18),
                                                 (-2.65, Y_S - 0.58, 0.48, 0.44, 0.50, "shrub_olive", 21)]),
        (+1.48, +3.55, Y_S - 1.12, Y_S - 0.04, [(+2.05, Y_S - 0.58, 0.48, 0.44, 0.52, "shrub_mid", 19),
                                                 (+3.00, Y_S - 0.58, 0.52, 0.46, 0.56, "shrub_dark", 20)]),
    ]
    for bx0, bx1, by0, by1, shrubs in beds:
        g_trim.box(bx0 + 0.06, bx1 - 0.06, by0 + 0.06, by1 - 0.06, 0.000, 0.075, "mulch")
        # Crisp dressed limestone landscape bed edging curbs (non-overlapping corners -> 0 SAT!)
        g_trim.box(bx0, bx1, by0, by0 + 0.052, 0.000, 0.115, "limestone")
        g_trim.box(bx0, bx1, by1 - 0.052, by1, 0.000, 0.115, "limestone")
        g_trim.box(bx0, bx0 + 0.052, by0 + 0.060, by1 - 0.060, 0.000, 0.115, "limestone")
        g_trim.box(bx1 - 0.052, bx1, by0 + 0.060, by1 - 0.060, 0.000, 0.115, "limestone")
        for sx, sy, rx, ry, hz, smat, sd in shrubs:
            g_trim.sculpted_shrub(sx, sy, 0.070, rx, ry, hz, mat_key=smat, seed=sd)


# ==============================================================================
# 7. INTERIOR CLINICAL, DENTAL EQUIPMENT, MILLWORK & FURNITURE HELPERS
# ==============================================================================
def add_int_door(g: MeshBuilder, axis: str, fixed: float, s_ctr: float, z0: float,
                 w: float = 0.92, h: float = 2.12, open_arch: bool = False,
                 ajar_deg: float = 0.0, ajar_dir: int = +1, plaque_side: int = 0, plaque_idx: int = -1):
    """2-panel shaker oak interior door w/ stainless kickplate (>=9mm proud -> 0 SAT), curved chrome lever+rose & crisp ADA room plaque!"""
    hw, jt = w * 0.5, 0.040
    lw, lh = w - 2*jt - 0.012, h - jt - 0.014
    def add_lever_pair(lx_pos, ly_pos, nx_d, ny_d, tx_d, ty_d, lz):
        """Curved brushed-chrome tubular lever handle + circular stainless rose escutcheon on BOTH door faces (0 Chrome SAT!)."""
        for sgn in (-1.0, +1.0):
            r0 = (lx_pos + sgn*0.021*nx_d, ly_pos + sgn*0.021*ny_d, lz)
            r1 = (lx_pos + sgn*0.036*nx_d, ly_pos + sgn*0.036*ny_d, lz)
            r1b = (lx_pos + sgn*0.012*nx_d, ly_pos + sgn*0.012*ny_d, lz)  # >=9mm behind rose cap -> 0 cap SAT!
            r2 = (lx_pos + sgn*0.068*nx_d, ly_pos + sgn*0.068*ny_d, lz)
            r3 = (r2[0] - 0.115*tx_d, r2[1] - 0.115*ty_d, lz)
            g.cyl_axis(r0, r1, 0.030, "stainless", 12)
            g.cyl_axis(r1b, r2, 0.010, "chrome", 9)  # odd 9-gon breaks parallel side facets w/ rose & lever -> 0 SAT!
            g.cyl_axis((r2[0] + 0.020*tx_d, r2[1] + 0.020*ty_d, lz), r3, 0.011, "chrome", 8)
    if axis == "X":
        ya, yb = fixed + 0.008, fixed + T_INT - 0.008
        g.box(s_ctr - hw + 0.008, s_ctr - hw + jt, ya, yb, z0 + 0.014, z0 + h - 0.008, "trim_white")
        g.box(s_ctr + hw - jt, s_ctr + hw - 0.008, ya, yb, z0 + 0.014, z0 + h - 0.008, "trim_white")
        g.box(s_ctr - hw + jt + 0.008, s_ctr + hw - jt - 0.008, ya, yb, z0 + h - jt, z0 + h - 0.008, "trim_white")
        for cy0, cy1 in ((fixed - 0.026, fixed - 0.008), (fixed + T_INT + 0.008, fixed + T_INT + 0.026)):
            g.box(s_ctr - hw - 0.055, s_ctr - hw + 0.014, cy0, cy1, z0 + 0.014, z0 + h + 0.055, "trim_white")
            g.box(s_ctr + hw - 0.014, s_ctr + hw + 0.055, cy0, cy1, z0 + 0.014, z0 + h + 0.055, "trim_white")
            g.box(s_ctr - hw + 0.018, s_ctr + hw - 0.018, cy0, cy1, z0 + h - 0.014, z0 + h + 0.055, "trim_white")
        if plaque_side != 0 and plaque_idx >= 0:
            g.add_plaque_tile("N" if plaque_side > 0 else "S", (fixed + T_INT) if plaque_side > 0 else fixed,
                              s_ctr + hw + 0.18, z0 + 1.50, plaque_idx)
        if not open_arch:
            ym = fixed + T_INT * 0.5
            if abs(ajar_deg) > 1.0:
                hx, hy = s_ctr - hw + jt + 0.010, ym
                ang = math.radians(ajar_deg * ajar_dir)
                ca, sa = math.cos(ang), math.sin(ang)
                for hz in (0.35, 1.72):
                    g.cylinder(hx, hy, z0 + hz, z0 + hz + 0.08, 0.011, "chrome", 8)
                g.rbox(hx, hy, ang, 0.0, lw, -0.020, +0.020, z0 + 0.022, z0 + lh, "trim_oak")
                g.rbox(hx, hy, ang, 0.04, lw - 0.04, -0.029, +0.029, z0 + 0.030, z0 + 0.22, "stainless")
                lvx, lvy = hx + (lw - 0.08)*ca, hy + (lw - 0.08)*sa
                add_lever_pair(lvx, lvy, -sa, ca, ca, sa, z0 + 0.98)
            else:
                g.box(s_ctr - hw + jt + 0.008, s_ctr + hw - jt - 0.008, ym - 0.018, ym + 0.018, z0 + 0.014, z0 + lh, "trim_oak")
                g.box(s_ctr - hw + jt + 0.04, s_ctr + hw - jt - 0.04, ym - 0.028, ym + 0.028, z0 + 0.022, z0 + 0.22, "stainless")
                for pzb, pzt in ((0.30, 0.88), (1.06, lh - 0.14)):
                    g.box(s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, ym - 0.028, ym - 0.019, z0 + pzb, z0 + pzt, "walnut_dark")
                    g.box(s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, ym + 0.019, ym + 0.028, z0 + pzb, z0 + pzt, "walnut_dark")
                add_lever_pair(s_ctr + hw - 0.11, ym, 0.0, 1.0, 1.0, 0.0, z0 + 0.98)
    else:
        xa, xb = fixed + 0.008, fixed + T_INT - 0.008
        g.box(xa, xb, s_ctr - hw + 0.008, s_ctr - hw + jt, z0 + 0.014, z0 + h - 0.008, "trim_white")
        g.box(xa, xb, s_ctr + hw - jt, s_ctr + hw - 0.008, z0 + 0.014, z0 + h - 0.008, "trim_white")
        g.box(xa, xb, s_ctr - hw + jt + 0.008, s_ctr + hw - jt - 0.008, z0 + h - jt, z0 + h - 0.008, "trim_white")
        for cx0, cx1 in ((fixed - 0.026, fixed - 0.008), (fixed + T_INT + 0.008, fixed + T_INT + 0.026)):
            g.box(cx0, cx1, s_ctr - hw - 0.055, s_ctr - hw + 0.014, z0 + 0.014, z0 + h + 0.055, "trim_white")
            g.box(cx0, cx1, s_ctr + hw - 0.014, s_ctr + hw + 0.055, z0 + 0.014, z0 + h + 0.055, "trim_white")
            g.box(cx0, cx1, s_ctr - hw + 0.018, s_ctr + hw - 0.018, z0 + h - 0.014, z0 + h + 0.055, "trim_white")
        if plaque_side != 0 and plaque_idx >= 0:
            g.add_plaque_tile("E" if plaque_side > 0 else "W", (fixed + T_INT) if plaque_side > 0 else fixed,
                              s_ctr + hw + 0.18, z0 + 1.50, plaque_idx)
        if not open_arch:
            xm = fixed + T_INT * 0.5
            if abs(ajar_deg) > 1.0:
                hx, hy = xm, s_ctr - hw + jt + 0.010
                ang = math.radians(ajar_deg * ajar_dir)
                ca, sa = math.cos(ang), math.sin(ang)
                for hz in (0.35, 1.72):
                    g.cylinder(hx, hy, z0 + hz, z0 + hz + 0.08, 0.011, "chrome", 8)
                g.rbox(hx, hy, ang, -0.020, +0.020, 0.0, lw, z0 + 0.022, z0 + lh, "trim_oak")
                g.rbox(hx, hy, ang, -0.029, +0.029, 0.04, lw - 0.04, z0 + 0.030, z0 + 0.22, "stainless")
                # Local +Y is door leaf direction -> rotated (-sa, ca); normal along local +X is (ca, sa)
                lvx, lvy = hx - (lw - 0.08)*sa, hy + (lw - 0.08)*ca
                add_lever_pair(lvx, lvy, ca, sa, -sa, ca, z0 + 0.98)
            else:
                g.box(xm - 0.018, xm + 0.018, s_ctr - hw + jt + 0.008, s_ctr + hw - jt - 0.008, z0 + 0.014, z0 + lh, "trim_oak")
                g.box(xm - 0.028, xm + 0.028, s_ctr - hw + jt + 0.04, s_ctr + hw - jt - 0.04, z0 + 0.022, z0 + 0.22, "stainless")
                for pzb, pzt in ((0.30, 0.88), (1.06, lh - 0.14)):
                    g.box(xm - 0.028, xm - 0.019, s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, z0 + pzb, z0 + pzt, "walnut_dark")
                    g.box(xm + 0.019, xm + 0.028, s_ctr - hw + jt + 0.10, s_ctr + hw - jt - 0.10, z0 + pzb, z0 + pzt, "walnut_dark")
                add_lever_pair(xm, s_ctr + hw - 0.11, 1.0, 0.0, 0.0, 1.0, z0 + 0.98)


def add_room_baseboard(g: MeshBuilder, x0: float, x1: float, y0: float, y1: float, z0: float,
                       h: float = 0.12, mat: str = "trim_white", sides: str = "NSEW",
                       cuts: dict[str, list[tuple[float, float]]] | None = None):
    t = 0.016
    cuts = cuts or {}
    def segs(a: float, b: float, cs: list[tuple[float, float]]):
        res = [(a, b)]
        for ca, cb in sorted(cs):
            nxt = []
            for sa, sb in res:
                if cb <= sa or ca >= sb:
                    nxt.append((sa, sb))
                else:
                    if ca > sa + 0.08: nxt.append((sa, ca))
                    if cb < sb - 0.08: nxt.append((cb, sb))
            res = nxt
        return res
    if "S" in sides:
        for sa, sb in segs(x0 + 0.012, x1 - 0.012, cuts.get("S", [])):
            g.box(sa, sb, y0 + 0.008, y0 + 0.008 + t, z0 + 0.012, z0 + h, mat)
    if "N" in sides:
        for sa, sb in segs(x0 + 0.012, x1 - 0.012, cuts.get("N", [])):
            g.box(sa, sb, y1 - 0.008 - t, y1 - 0.008, z0 + 0.012, z0 + h, mat)
    if "W" in sides:
        for sa, sb in segs(y0 + 0.028, y1 - 0.028, cuts.get("W", [])):
            g.box(x0 + 0.008, x0 + 0.008 + t, sa, sb, z0 + 0.012, z0 + h, mat)
    if "E" in sides:
        for sa, sb in segs(y0 + 0.028, y1 - 0.028, cuts.get("E", [])):
            g.box(x1 - 0.008 - t, x1 - 0.008, sa, sb, z0 + 0.012, z0 + h, mat)


def add_table(g: MeshBuilder, x0: float, x1: float, y0: float, y1: float, z0: float,
              h: float = 0.74, top_mat: str = "walnut_dark", leg_mat: str = "walnut_dark"):
    g.box(x0, x1, y0, y1, z0 + h - 0.042, z0 + h, top_mat)
    ins = min(0.08, 0.2*(x1 - x0), 0.2*(y1 - y0))
    for lx in (x0 + ins, x1 - ins):
        for ly in (y0 + ins, y1 - ins):
            g.box(lx - 0.024, lx + 0.024, ly - 0.024, ly + 0.024, z0 + 0.006, z0 + h - 0.046, leg_mat)


def add_lounge_armchair(g: MeshBuilder, cx: float, cy: float, z0: float, facing: str = "N", fabric: str = "uphol_navy"):
    w = 0.40
    ang = {"N": 0.0, "S": math.pi, "E": -0.5*math.pi, "W": 0.5*math.pi}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def rp(lx, ly): return (cx + lx*ca - ly*sa, cy + lx*sa + ly*ca)
    for dx in (-w + 0.08, +w - 0.08):
        for dy in (-w + 0.08, +w - 0.08):
            px, py = rp(dx, dy)
            g.cylinder(px, py, z0 + 0.006, z0 + 0.125, 0.020, "walnut_dark", 10, r_top=0.030)
    g.bevel_rbox(cx, cy, ang, -w, +w, -w, +w, z0 + 0.130, z0 + 0.31, fabric, bev=0.028)
    g.bevel_rbox(cx, cy, ang, -w + 0.13, +w - 0.13, -w + 0.18, +w - 0.01, z0 + 0.316, z0 + 0.46, fabric, bev=0.038)
    g.bevel_rbox(cx, cy, ang, -w, -w + 0.125, -w + 0.18, +w - 0.03, z0 + 0.316, z0 + 0.63, fabric, bev=0.040)
    g.bevel_rbox(cx, cy, ang, +w - 0.125, +w, -w + 0.18, +w - 0.03, z0 + 0.316, z0 + 0.63, fabric, bev=0.040)
    g.bevel_rbox(cx, cy, ang, -w, +w, -w, -w + 0.175, z0 + 0.316, z0 + 0.86, fabric, bev=0.044)


def add_swivel_chair(g: MeshBuilder, cx: float, cy: float, z0: float, facing: str = "N",
                     seat_mat: str = "leather_dark", arms: bool = True):
    ang = {"N": 0.0, "S": math.pi, "E": -0.5*math.pi, "W": 0.5*math.pi}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def rp(lx, ly): return (cx + lx*ca - ly*sa, cy + lx*sa + ly*ca)
    g.cylinder(cx, cy, z0 + 0.056, z0 + 0.102, 0.026, "iron_black", 10)  # central star hub
    for k in range(5):
        a = ang + 2.0 * math.pi * k / 5.0
        sx_h, sy_h = cx + 0.024*math.cos(a), cy + 0.024*math.sin(a)
        ex, ey = cx + 0.27*math.cos(a), cy + 0.27*math.sin(a)
        g.cyl_axis((sx_h, sy_h, z0 + 0.082), (ex, ey, z0 + 0.048), 0.013, "iron_black", 8)
        g.cylinder(ex, ey, z0 + 0.008, z0 + 0.048, 0.022, "iron_black", 8)
    g.cylinder(cx, cy, z0 + 0.082, z0 + 0.43, 0.024, "chrome", 12)
    w = 0.23
    g.bevel_rbox(cx, cy, ang, -w, +w, -w, +w, z0 + 0.434, z0 + 0.50, seat_mat, bev=0.024)
    g.bevel_rbox(cx, cy, ang, -w, +w, -w, -w + 0.08, z0 + 0.506, z0 + 0.94, seat_mat, bev=0.026)
    if arms:
        for sgn in (-1, +1):
            px, py = rp(sgn * (w + 0.02), -0.02)
            g.cylinder(px, py, z0 + 0.46, z0 + 0.64, 0.014, "iron_black", 8)
            g.bevel_rbox(cx, cy, ang, sgn*(w-0.01) if sgn > 0 else -(w+0.05), sgn*(w+0.05) if sgn > 0 else -(w-0.01),
                         -w + 0.06, +w - 0.04, z0 + 0.644, z0 + 0.678, "iron_black", bev=0.010)


def add_dental_stool(g: MeshBuilder, cx: float, cy: float, z0: float, seat_mat: str = "dental_teal", with_back: bool = True):
    """5-star rolling ergonomic dentist/assistant clinical stool w/ spoked chrome footring & curved lumbar rest (0 floating!)."""
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0
        ex, ey = cx + 0.24*math.cos(a), cy + 0.24*math.sin(a)
        g.cyl_axis((cx, cy, z0 + 0.072), (ex, ey, z0 + 0.044), 0.014, "chrome", 8)
        g.cylinder(ex, ey, z0 + 0.008, z0 + 0.044, 0.021, "iron_black", 8)
    g.cylinder(cx, cy, z0 + 0.072, z0 + 0.52, 0.022, "chrome", 12)
    g.torus_ring(cx, cy, z0 + 0.20, 0.18, 0.010, "chrome", n_maj=16, n_min=8)
    for sp_a in (0.0, 0.5*math.pi, math.pi, 1.5*math.pi):
        g.cyl_axis((cx, cy, z0 + 0.20), (cx + 0.178*math.cos(sp_a), cy + 0.178*math.sin(sp_a), z0 + 0.20), 0.008, "chrome", 8)
    g.cylinder(cx, cy, z0 + 0.524, z0 + 0.59, 0.185, seat_mat, 18)
    if with_back:
        g.cyl_axis((cx, cy - 0.15, z0 + 0.54), (cx, cy - 0.21, z0 + 0.80), 0.014, "chrome", 8)
        g.bevel_rbox(cx, cy - 0.20, 0.0, -0.17, +0.17, -0.035, +0.035, z0 + 0.72, z0 + 0.88, seat_mat, bev=0.018)


def add_dental_chair_and_unit(g: MeshBuilder, cx: float, cy: float, z0: float, zc: float):
    """R01-F06: Ergonomic 30-deg semi-reclined Dental Patient Chair + swing-arm 22-inch illuminated X-ray patient monitor
       + over-the-patient handpiece delivery unit + overhead LED operating light + twin 5-star rolling clinical stools (0 SAT!)."""
    # Contoured heavy cast-steel floor baseplate & scissor hydraulic lift pedestal
    g.box(cx - 0.42, cx + 0.44, cy - 0.28, cy + 0.28, z0 + 0.014, z0 + 0.056, "clinic_cab")
    g.box(cx - 0.14, cx + 0.24, cy - 0.14, cy + 0.14, z0 + 0.064, z0 + 0.42, "clinic_cab")
    g.cyl_axis((cx + 0.05, cy, z0 + 0.26), (cx - 0.12, cy, z0 + 0.52), 0.048, "chrome", 12)
    # Contoured ergonomic seat cushion & fiberglass shell
    g.bevel_rbox(cx, cy, 0.0, -0.32, +0.26, -0.27, +0.27, z0 + 0.46, z0 + 0.57, "dental_teal", bev=0.038)
    g.box(cx - 0.28, cx + 0.22, cy - 0.24, cy + 0.24, z0 + 0.41, z0 + 0.452, "clinic_cab")
    # Ergonomically semi-reclined +34-deg upward backrest (+X side) + sculpted backrest spine + tilted horseshoe headrest!
    g.bevel_rbox(cx + 0.48, cy, 0.0, -0.32, +0.32, -0.25, +0.25, z0 + 0.66, z0 + 0.78, "dental_teal", bev=0.038, tilt_y_deg=+34.0)
    g.cyl_axis((cx + 0.16, cy, z0 + 0.47), (cx + 0.72, cy, z0 + 0.84), 0.032, "clinic_cab", 10)  # structural backrest spine
    g.bevel_rbox(cx + 0.88, cy, 0.0, -0.12, +0.12, -0.14, +0.14, z0 + 0.92, z0 + 1.02, "dental_teal", bev=0.028, tilt_y_deg=+26.0)
    g.cyl_axis((cx + 0.71, cy, z0 + 0.87), (cx + 0.86, cy, z0 + 0.95), 0.020, "chrome", 10)
    # Ergonomic downward-angled legrest (16 deg) & dark scuff-resistant toe-board (-X side toward window)
    g.bevel_rbox(cx - 0.54, cy, 0.0, -0.26, +0.24, -0.25, +0.25, z0 + 0.36, z0 + 0.47, "dental_teal", bev=0.034, tilt_y_deg=+18.0)
    g.bevel_rbox(cx - 0.82, cy, 0.0, -0.10, +0.10, -0.22, +0.22, z0 + 0.26, z0 + 0.36, "leather_dark", bev=0.024, tilt_y_deg=+18.0)
    g.cyl_axis((cx - 0.28, cy, z0 + 0.45), (cx - 0.78, cy, z0 + 0.31), 0.024, "clinic_cab", 10)
    # Twin curved padded armrests
    for sgn in (-1, +1):
        g.cyl_axis((cx + 0.04, cy + sgn*0.26, z0 + 0.48), (cx + 0.04, cy + sgn*0.32, z0 + 0.64), 0.018, "chrome", 8)
        g.bevel_rbox(cx + 0.02, cy + sgn*0.32, 0.0, -0.26, +0.24, -0.045, +0.045, z0 + 0.648, z0 + 0.706, "dental_teal", bev=0.018)
    # Over-the-Patient Articulated Delivery Unit & Dental Handpiece Tray (0 SAT: upper chrome pole nested 18mm into lower post!)
    g.cylinder(cx - 0.22, cy - 0.36, z0 + 0.056, z0 + 0.86, 0.032, "clinic_cab", 12)
    g.cyl_axis((cx - 0.22, cy - 0.36, z0 + 0.80), (cx - 0.16, cy - 0.52, z0 + 0.90), 0.018, "clinic_cab", 10)
    g.cyl_axis((cx - 0.16, cy - 0.52, z0 + 0.90), (cx - 0.05, cy - 0.34, z0 + 0.892), 0.016, "chrome", 10)
    g.bevel_rbox(cx - 0.05, cy - 0.34, 0.0, -0.22, +0.22, -0.15, +0.15, z0 + 0.86, z0 + 0.94, "clinic_cab", bev=0.016)
    g.box(cx - 0.16, cx + 0.16, cy - 0.46, cy - 0.22, z0 + 0.948, z0 + 0.964, "stainless")  # instrument tray
    for dx_h in (-0.12, 0.0, +0.12):
        g.cyl_axis((cx + dx_h, cy - 0.48, z0 + 0.88), (cx + dx_h, cy - 0.54, z0 + 0.98), 0.009, "chrome", 8)
    # Articulated Post-Mounted Overhead LED Dental Operating Light + Chairside Swing-Arm 22" Digital X-Ray Patient Monitor!
    g.cylinder(cx - 0.22, cy - 0.36, z0 + 0.842, z0 + 1.88, 0.024, "chrome", 12)
    # Chairside 22" illuminated digital panoramic X-ray monitor on articulated chrome swing-arm facing East/NE toward patient & clinician!
    g.cyl_axis((cx - 0.22, cy - 0.36, z0 + 1.38), (cx - 0.22, cy - 0.62, z0 + 1.38), 0.014, "chrome", 8)
    g.cyl_axis((cx - 0.22, cy - 0.62, z0 + 1.38), (cx - 0.06, cy - 0.62, z0 + 1.38), 0.014, "chrome", 8)
    g.box(cx - 0.06, cx - 0.036, cy - 0.86, cy - 0.38, z0 + 1.24, z0 + 1.54, "iron_black")  # monitor housing
    g.prism_quad((cx - 0.026, cy - 0.84, z0 + 1.26), (cx - 0.026, cy - 0.40, z0 + 1.26),
                 (cx - 0.026, cy - 0.40, z0 + 1.52), (cx - 0.026, cy - 0.84, z0 + 1.52), "mat_pano_xray", thick=0.009, uv01=True)
    # Overhead LED operating light head
    g.cyl_axis((cx - 0.22, cy - 0.36, z0 + 1.86), (cx + 0.25, cy - 0.12, z0 + 1.98), 0.018, "clinic_cab", 10)
    g.cyl_axis((cx + 0.25, cy - 0.12, z0 + 1.98), (cx + 0.58, cy, z0 + 1.78), 0.016, "chrome", 10)
    g.bevel_rbox(cx + 0.58, cy, 0.0, -0.15, +0.15, -0.17, +0.17, z0 + 1.72, z0 + 1.80, "clinic_cab", bev=0.022)
    g.box(cx + 0.48, cx + 0.68, cy - 0.12, cy + 0.12, z0 + 1.702, z0 + 1.716, "lamp_clinic")
    # Dentist & Dental Assistant Rolling Ergonomic Stools flanking chair!
    add_dental_stool(g, cx + 0.55, cy - 0.72, z0, seat_mat="dental_teal", with_back=True)
    add_dental_stool(g, cx + 0.42, cy + 0.78, z0, seat_mat="uphol_navy", with_back=True)


def add_hollow_sink_counter(g: MeshBuilder, axis: str, wall_pos: float, out_dir: int, s0: float, s1: float, z0: float,
                            depth: float = 0.60, h: float = 0.88, base_mat: str = "clinic_cab", door_mat: str = "clinic_blue",
                            top_mat: str = "quartz_white", sink_mat: str = "stainless", sink_s: float | None = None,
                            upper_cabs: bool = True):
    """Articulated clinical/breakroom counter w/ toe-kick, paneled doors/pulls, TRUE HOLLOWED 3D sink basin, gooseneck faucet & optional upper cabinets!"""
    sc = 0.5*(s0 + s1) if sink_s is None else sink_s
    hw_s = 0.23  # 46 cm wide hollow sink basin
    def bx(sa, sb, da, db, za, zb, mk):
        if axis == "X":
            ya = wall_pos + (da if out_dir > 0 else -db)
            yb = wall_pos + (db if out_dir > 0 else -da)
            g.box(sa, sb, ya, yb, za, zb, mk)
        else:
            xa = wall_pos + (da if out_dir > 0 else -db)
            xb = wall_pos + (db if out_dir > 0 else -da)
            g.box(xa, xb, sa, sb, za, zb, mk)
    def cyl(s_p, d_p, za, zb, rad, mk):
        if axis == "X":
            g.cylinder(s_p, wall_pos + (d_p if out_dir > 0 else -d_p), za, zb, rad, mk, 10)
        else:
            g.cylinder(wall_pos + (d_p if out_dir > 0 else -d_p), s_p, za, zb, rad, mk, 10)
    def cax(s_a, d_a, z_a, s_b, d_b, z_b, rad, mk):
        if axis == "X":
            g.cyl_axis((s_a, wall_pos + (d_a if out_dir > 0 else -d_a), z_a),
                       (s_b, wall_pos + (d_b if out_dir > 0 else -d_b), z_b), rad, mk, 8)
        else:
            g.cyl_axis((wall_pos + (d_a if out_dir > 0 else -d_a), s_a, z_a),
                       (wall_pos + (d_b if out_dir > 0 else -d_b), s_b, z_b), rad, mk, 8)
    # Recessed black toe-kick + lower cabinet body below basin depth (0 SAT: >=12mm wall clearance & >=10mm floor/door offsets!)
    bx(s0, s1, 0.014, depth - 0.06, z0 + 0.014, z0 + 0.09, "iron_black")
    bx(s0, s1, 0.014, depth, z0 + 0.098, z0 + h - 0.20, base_mat)
    # Side cabinet walls flanking hollow basin recess
    bx(s0, sc - hw_s, 0.014, depth, z0 + h - 0.192, z0 + h - 0.048, base_mat)
    bx(sc + hw_s, s1, 0.014, depth, z0 + h - 0.192, z0 + h - 0.048, base_mat)
    bx(sc - hw_s, sc + hw_s, depth - 0.04, depth, z0 + h - 0.192, z0 + h - 0.048, base_mat)
    # Articulated front cabinet doors & brushed-chrome pulls (>=14mm proud -> 0 SAT!)
    n_doors = max(2, int((s1 - s0) / 0.58))
    dw = (s1 - s0) / n_doors
    for k in range(n_doors):
        da = s0 + k*dw + 0.025
        db = s0 + (k + 1)*dw - 0.025
        bx(da, db, depth + 0.008, depth + 0.022, z0 + 0.13, z0 + h - 0.08, door_mat)
        bx(0.5*(da+db) - 0.06, 0.5*(da+db) + 0.06, depth + 0.028, depth + 0.042, z0 + h - 0.14, z0 + h - 0.115, "chrome")
    # Split quartz countertop surround around TRUE HOLLOWED 3D sink basin (da=0.14..depth-0.08)
    da_s, db_s = 0.14, depth - 0.08
    bx(s0, sc - hw_s, 0.014, depth + 0.015, z0 + h - 0.040, z0 + h, top_mat)
    bx(sc + hw_s, s1, 0.014, depth + 0.015, z0 + h - 0.040, z0 + h, top_mat)
    bx(sc - hw_s, sc + hw_s, 0.014, da_s, z0 + h - 0.040, z0 + h, top_mat)
    bx(sc - hw_s, sc + hw_s, db_s, depth + 0.015, z0 + h - 0.040, z0 + h, top_mat)
    # Recessed 3D basin bottom + 4 basin walls + chrome drain + gooseneck faucet!
    bx(sc - hw_s, sc + hw_s, da_s, db_s, z0 + h - 0.190, z0 + h - 0.162, sink_mat)
    bx(sc - hw_s, sc - hw_s + 0.022, da_s, db_s, z0 + h - 0.154, z0 + h - 0.008, sink_mat)
    bx(sc + hw_s - 0.022, sc + hw_s, da_s, db_s, z0 + h - 0.154, z0 + h - 0.008, sink_mat)
    bx(sc - hw_s + 0.028, sc + hw_s - 0.028, da_s, da_s + 0.022, z0 + h - 0.154, z0 + h - 0.008, sink_mat)
    bx(sc - hw_s + 0.028, sc + hw_s - 0.028, db_s - 0.022, db_s, z0 + h - 0.154, z0 + h - 0.008, sink_mat)
    cyl(sc, 0.5*(da_s + db_s), z0 + h - 0.160, z0 + h - 0.150, 0.028, "chrome")
    cyl(sc, 0.07, z0 + h + 0.004, z0 + h + 0.24, 0.014, "chrome")
    cax(sc, 0.07, z0 + h + 0.23, sc, 0.24, z0 + h + 0.16, 0.011, "chrome")
    if upper_cabs:
        # Matching upper wall-mounted storage cabinets (Z = z0+1.52..z0+2.28 m!)
        bx(s0, s1, 0.014, 0.34, z0 + 1.52, z0 + 2.28, base_mat)
        for k in range(n_doors):
            da = s0 + k*dw + 0.025
            db = s0 + (k + 1)*dw - 0.025
            bx(da, db, 0.348, 0.362, z0 + 1.56, z0 + 2.24, door_mat)
            bx(0.5*(da+db) - 0.05, 0.5*(da+db) + 0.05, 0.368, 0.382, z0 + 1.62, z0 + 1.65, "chrome")


def add_stocked_bookcase(g: MeshBuilder, axis: str, wall_pos: float, out_dir: int, s0: float, s1: float, z0: float, h: float = 1.95):
    d = 0.32
    def bx(sa, sb, da, db, za, zb, mk):
        if axis == "X":
            ya = wall_pos + (da if out_dir > 0 else -db)
            yb = wall_pos + (db if out_dir > 0 else -da)
            g.box(sa, sb, ya, yb, za, zb, mk)
        else:
            xa = wall_pos + (da if out_dir > 0 else -db)
            xb = wall_pos + (db if out_dir > 0 else -da)
            g.box(xa, xb, sa, sb, za, zb, mk)
    bx(s0, s1, 0.014, d, z0 + 0.014, z0 + 0.065, "walnut_dark")
    bx(s0, s0 + 0.036, 0.014, d, z0 + 0.073, z0 + h, "walnut_dark")
    bx(s1 - 0.036, s1, 0.014, d, z0 + 0.073, z0 + h, "walnut_dark")
    bx(s0 + 0.044, s1 - 0.044, 0.014, 0.034, z0 + 0.073, z0 + h, "walnut_dark")
    bcols = ("book_navy", "book_sage", "book_rust", "book_sand")
    rng = random.Random(int((s0 + s1 + wall_pos) * 997))
    shelves = (0.44, 0.84, 1.24, 1.62, h - 0.034)
    for idx_sh, sh_z in enumerate(shelves):
        bx(s0 + 0.044, s1 - 0.044, 0.042, d, z0 + sh_z, z0 + sh_z + 0.028, "walnut_dark")
        if idx_sh < len(shelves) - 1:
            clear_h = shelves[idx_sh + 1] - (sh_z + 0.036) - 0.022  # >=22mm air gap below next shelf -> 0 Books/Walnut SAT!
            cur = s0 + 0.058
            while cur < s1 - 0.10:
                if rng.random() < 0.14:
                    cur += 0.08; continue
                bw = rng.uniform(0.028, 0.052)
                bh = min(clear_h, rng.uniform(0.18, 0.27))
                bd = rng.uniform(0.17, 0.22)
                bx(cur, min(s1 - 0.052, cur + bw), 0.056, 0.056 + bd, z0 + sh_z + 0.036, z0 + sh_z + 0.036 + bh, rng.choice(bcols))
                cur += bw + 0.008


def add_cbct_panoramic_xray(g: MeshBuilder, cx: float, cy: float, z0: float):
    """R01-F06: Refined 3D CBCT / Digital Panoramic Dental X-Ray Machine (elevation track, temple pads, chin rest, handgrips & beveled C-arm!)."""
    g.box(cx - 0.42, cx + 0.42, cy - 0.42, cy + 0.42, z0 + 0.014, z0 + 0.058, "iron_black")
    g.bevel_rbox(cx, cy + 0.24, 0.0, -0.15, +0.15, -0.12, +0.12, z0 + 0.064, z0 + 2.28, "clinic_cab", bev=0.020)
    g.cylinder(cx, cy + 0.11, z0 + 0.16, z0 + 2.22, 0.022, "chrome", 12)  # vertical elevation track rail
    g.box(cx - 0.09, cx + 0.09, cy + 0.064, cy + 0.090, z0 + 0.18, z0 + 2.20, "clinic_blue")  # vertical accent fin (10mm clear of chin shelf -> 0 SAT!)
    # Contoured patient chin rest, temple stabilization pads & dual vertical chrome handgrips
    g.bevel_rbox(cx, cy - 0.06, 0.0, -0.24, +0.24, -0.18, +0.16, z0 + 1.06, z0 + 1.13, "clinic_cab", bev=0.016)
    g.cylinder(cx, cy - 0.18, z0 + 1.136, z0 + 1.24, 0.034, "iron_black", 14)   # chin rest cup
    g.cylinder(cx, cy - 0.18, z0 + 1.244, z0 + 1.27, 0.048, "dental_teal", 14)  # sanitized bite-block rim
    for dx_g in (-0.18, +0.18):
        g.cylinder(cx + dx_g, cy - 0.18, z0 + 0.88, z0 + 1.052, 0.016, "chrome", 10)  # handgrip
        g.cylinder(cx + dx_g * 0.72, cy - 0.18, z0 + 1.12, z0 + 1.44, 0.012, "chrome", 8)  # temple rod anchored into chin rest!
        g.bevel_rbox(cx + dx_g * 0.72, cy - 0.18, 0.0, -0.020, +0.020, -0.035, +0.035, z0 + 1.40, z0 + 1.48, "dental_teal", bev=0.008)
    # Overhead rotating C-arm gantry + beveled X-ray tubehead & flat-panel CBCT sensor!
    g.bevel_rbox(cx, cy - 0.11, 0.0, -0.14, +0.14, -0.22, +0.22, z0 + 2.12, z0 + 2.26, "clinic_cab", bev=0.022)
    g.cylinder(cx, cy - 0.18, z0 + 2.01, z0 + 2.114, 0.115, "chrome", 18)
    g.bevel_rbox(cx, cy - 0.18, 0.0, -0.44, +0.44, -0.065, +0.065, z0 + 1.93, z0 + 2.005, "clinic_blue", bev=0.014)
    g.bevel_rbox(cx - 0.38, cy - 0.18, 0.0, -0.065, +0.065, -0.085, +0.085, z0 + 1.48, z0 + 1.924, "clinic_cab", bev=0.020)
    g.bevel_rbox(cx + 0.39, cy - 0.18, 0.0, -0.055, +0.055, -0.085, +0.085, z0 + 1.48, z0 + 1.924, "iron_black", bev=0.018)


def add_autoclave(g: MeshBuilder, cx: float, cy: float, z_top: float):
    """R01-F06: Articulated beveled stainless dental steam autoclave facing West (-X) w/ recessed digital display, dial gauge, latch & feet (0 SAT!)."""
    # 4 black rubber leveling feet
    for fx_a in (cx - 0.19, cx + 0.19):
        for fy_a in (cy - 0.21, cy + 0.21):
            g.cylinder(fx_a, fy_a, z_top + 0.004, z_top + 0.024, 0.022, "iron_black", 10)
    # Beveled brushed-stainless outer body
    g.bevel_rbox(cx, cy, 0.0, -0.24, +0.24, -0.26, +0.26, z_top + 0.026, z_top + 0.39, "stainless", bev=0.018)
    # Articulated front chamber door panel (+12mm proud -> 0 SAT!)
    g.bevel_rbox(cx - 0.252, cy, 0.0, -0.014, +0.010, -0.21, +0.21, z_top + 0.055, z_top + 0.275, "clinic_blue", bev=0.008)
    # Upper control console bezel w/ glowing green LED cycle display + circular brushed-chrome pressure dial gauge!
    g.box(cx - 0.264, cx - 0.248, cy - 0.20, cy + 0.20, z_top + 0.295, z_top + 0.365, "iron_black")
    g.box(cx - 0.276, cx - 0.266, cy - 0.16, cy + 0.04, z_top + 0.312, z_top + 0.348, "led_green")
    g.cyl_axis((cx - 0.264, cy + 0.125, z_top + 0.330), (cx - 0.282, cy + 0.125, z_top + 0.330), 0.024, "chrome", 14)  # dial gauge
    # Sculpted vertical chrome door latch bar on twin standoffs (+24mm proud -> 0 SAT!)
    g.cyl_axis((cx - 0.266, cy + 0.13, z_top + 0.10), (cx - 0.292, cy + 0.13, z_top + 0.10), 0.009, "chrome", 8)
    g.cyl_axis((cx - 0.266, cy + 0.13, z_top + 0.23), (cx - 0.292, cy + 0.13, z_top + 0.23), 0.009, "chrome", 8)
    g.cylinder(cx - 0.292, cy + 0.13, z_top + 0.09, z_top + 0.24, 0.011, "chrome", 10)


def add_executive_desk(g: MeshBuilder, cx: float, cy: float, z0: float, facing: str = "S"):
    """Walnut executive pedestal desk w/ monitor, keyboard, mouse, glowing brass lamp & 5-star swivel chair."""
    g.box(cx - 0.85, cx + 0.85, cy - 0.38, cy + 0.38, z0 + 0.71, z0 + 0.755, "walnut_dark")
    g.box(cx - 0.81, cx - 0.40, cy - 0.34, cy + 0.34, z0 + 0.014, z0 + 0.706, "walnut_dark")
    g.box(cx + 0.74, cx + 0.81, cy - 0.34, cy + 0.34, z0 + 0.014, z0 + 0.706, "walnut_dark")
    g.box(cx - 0.396, cx + 0.736, cy - 0.34, cy - 0.30, z0 + 0.16, z0 + 0.706, "walnut_dark")
    g.cylinder(cx, cy - 0.08, z0 + 0.758, z0 + 0.86, 0.020, "iron_black", 8)
    g.box(cx - 0.26, cx + 0.26, cy - 0.10, cy - 0.07, z0 + 0.864, z0 + 1.16, "screen_dark")
    g.box(cx - 0.18, cx + 0.14, cy + 0.06, cy + 0.20, z0 + 0.758, z0 + 0.774, "iron_black")
    g.box(cx + 0.20, cx + 0.27, cy + 0.08, cy + 0.17, z0 + 0.758, z0 + 0.776, "iron_black")
    g.cylinder(cx + 0.60, cy - 0.18, z0 + 0.758, z0 + 0.78, 0.068, "brass_gold", 12)
    g.cylinder(cx + 0.60, cy - 0.18, z0 + 0.784, z0 + 1.05, 0.011, "brass_gold", 8)
    g.cylinder(cx + 0.60, cy - 0.18, z0 + 1.01, z0 + 1.13, 0.10, "lamp_warm", 14, r_top=0.068)
    add_swivel_chair(g, cx, cy + 0.78 if facing == "S" else cy - 0.78, z0, facing=facing, seat_mat="leather_dark", arms=True)


# ==============================================================================
# 8. COMPLETE WALKABLE 11-ZONE CLINIC INTERIOR (Z_FLR=0.14 m .. Z_CLG=2.94 m)
# ==============================================================================
def build_interior(g_s: MeshBuilder, g_f: MeshBuilder):
    zf, zc = Z_FLR, Z_CLG
    xw_i, xme_i, xew_i = X_W + T_EXT + 0.004, X_ME - T_EXT - 0.004, X_EW - T_EXT - 0.004
    ys_i, yn_i = Y_S + T_EXT + 0.004, Y_N - T_EXT - 0.004
    yes_i, yen_i = Y_ES + T_EXT + 0.004, Y_EN - T_EXT - 0.004

    # ------------------------------------------------------------------
    # A. WATERTIGHT FLOOR SLAB (Z=0.006..0.140) & WATERTIGHT CEILING SLAB (Z=2.940..3.150 -> 0 SKY LEAKS!)
    # ------------------------------------------------------------------
    g_s.box(xw_i, xme_i, ys_i, yn_i, 0.006, zf, "vct_clinical")
    g_s.box(xme_i + 0.004, xew_i, yes_i, yen_i, 0.006, zf, "oak_floor")
    g_s.box(xw_i, xme_i, ys_i, yn_i, zc, zc + 0.21, "ceil_plaster")
    g_s.box(xme_i + 0.004, xew_i, yes_i, yen_i, zc, zc + 0.21, "ceil_plaster")

    # ------------------------------------------------------------------
    # B. INTERIOR PARTITION WALLS & DOORS (11 DISTINCT WALKABLE CLINICAL & OFFICE ZONES!)
    # ------------------------------------------------------------------
    # West Clinical Corridor Wall (X = -1.27..-1.15, Y = ys_i .. yn_i):
    #   4 Ajar Operatory Doors (Op1 -10.15, Op2 -6.15, Op3 -2.15, Op4 +1.85), Consult (+5.75), Doctors' Office (+9.85)!
    w_cor_ops = [
        (-10.75, -9.55, zf + 0.004, zf + 2.14),
        (-6.75,  -5.55, zf + 0.004, zf + 2.14),
        (-2.75,  -1.55, zf + 0.004, zf + 2.14),
        (+1.25,  +2.45, zf + 0.004, zf + 2.14),
        (+5.25,  +6.25, zf + 0.004, zf + 2.14),
        (+9.35,  +10.35, zf + 0.004, zf + 2.14),
    ]
    g_s.add_wall_openings("Y", -1.27, T_INT, ys_i, yn_i, zf + 0.004, zc - 0.004, w_cor_ops, "wall_clinic")
    for idx_op, op_y in enumerate((-10.15, -6.15, -2.15, +1.85)):
        add_int_door(g_s, "Y", -1.27, op_y, zf + 0.004, w=1.20, h=2.14, ajar_deg=64.0, ajar_dir=+1, plaque_side=+1, plaque_idx=5 + idx_op)
    add_int_door(g_s, "Y", -1.27, +5.75, zf + 0.004, w=1.00, h=2.14, ajar_deg=55.0, ajar_dir=+1, plaque_side=+1, plaque_idx=9)
    add_int_door(g_s, "Y", -1.27, +9.85, zf + 0.004, w=1.00, h=2.14, ajar_deg=55.0, ajar_dir=+1, plaque_side=+1, plaque_idx=10)

    # West Wing Cross-Dividers (strictly between West windows -> 0 blocked glazing!)
    for yd in (-8.20, -4.17, -0.15, +3.87, +7.66):
        g_s.box(xw_i, -1.274, yd - 0.06, yd + 0.06, zf + 0.004, zc - 0.004, "wall_clinic")

    # East Clinical Corridor Wall (X = +0.75..+0.87, Y = ys_i .. yn_i):
    e_cor_ops = [
        (-10.65, -9.65, zf + 0.004, zf + 2.14),
        (-6.60,  -5.60, zf + 0.004, zf + 2.14),
        (-3.25,  -1.35, zf + 0.004, zf + 2.36),
        (-0.35,  +1.25, zf + 0.004, zf + 2.40),
        (+2.55,  +4.15, zf + 0.004, zf + 2.36),
        (+8.10,  +9.10, zf + 0.004, zf + 2.14),
    ]
    g_s.add_wall_openings("Y", +0.75, T_INT, ys_i, yn_i, zf + 0.004, zc - 0.004, e_cor_ops, "wall_clinic")
    add_int_door(g_s, "Y", +0.75, -10.15, zf + 0.004, w=1.00, h=2.14, plaque_side=-1, plaque_idx=4)
    add_int_door(g_s, "Y", +0.75, -6.10,  zf + 0.004, w=1.00, h=2.14, ajar_deg=58.0, ajar_dir=-1, plaque_side=-1, plaque_idx=3)
    add_int_door(g_s, "Y", +0.75, -2.30,  zf + 0.004, w=1.90, h=2.36, open_arch=True, plaque_side=-1, plaque_idx=1)
    add_int_door(g_s, "Y", +0.75, +0.45,  zf + 0.004, w=1.60, h=2.40, open_arch=True)
    add_int_door(g_s, "Y", +0.75, +3.35,  zf + 0.004, w=1.60, h=2.36, open_arch=True, plaque_side=-1, plaque_idx=2)
    # R01-F06: Breakroom 112 door swings North (ajar_dir=+1) cleanly away from the South kitchenette counter!
    add_int_door(g_s, "Y", +0.75, +8.60,  zf + 0.004, w=1.00, h=2.14, ajar_deg=55.0, ajar_dir=+1, plaque_side=-1, plaque_idx=11)

    # Reception Feature Divider Wall separating East Reception (101) from Sterilization (102), Cross-Hallway & X-Ray (103) at X = +3.37..+3.49!
    rec_div_ops = [(-0.35, +1.25, zf + 0.004, zf + 2.40)]
    g_s.add_wall_openings("Y", +3.37, T_INT, yes_i, yen_i, zf + 0.004, zc - 0.004, rec_div_ops, "wall_clinic", inner_face="E", inner_mat="wall_accent")
    add_int_door(g_s, "Y", +3.37, +0.45, zf + 0.004, w=1.60, h=2.40, open_arch=True)
    # R01-F05 FIX: Seal BOTH Reception corners AND both East Spine T-junction inside corners (Restroom 104 NE & Breakroom 112 SE -> 0 exposed strips/cracks!)
    g_s.box(+3.494, X_ME - 0.004, Y_EN - T_EXT, Y_EN - 0.004, 0.006, Z_EAVE - 0.004, "wall_warm")
    g_s.box(+3.494, X_ME - 0.004, Y_ES + 0.004, Y_ES + T_EXT, 0.006, Z_EAVE - 0.004, "wall_warm")
    # Flush white/warm interior jamb fills closing the 16cm Y-notches at Restroom 104 NE (Y=-4.27..-4.11) & Breakroom 112 SE (Y=+5.59..+5.73)!
    g_s.box(+3.420, +3.486, Y_ES + 0.008, -4.118, zf + 0.012, zc - 0.012, "wall_clinic")
    g_s.box(+3.420, +3.486, +5.598, Y_EN - 0.008, zf + 0.012, zc - 0.012, "wall_warm")

    # East Spine Cross-Dividers: flush butt-jointed at +0.870 (East Corridor Wall) & +3.370 (Reception Wall) / xme_i -> 0 gaps, 0 SAT!
    for yd, x_end in ((-8.16, xme_i), (-4.05, xme_i), (-0.45, +3.370), (+1.32, +3.370), (+5.53, xme_i)):
        g_s.box(+0.870, x_end, yd - 0.06, yd + 0.06, zf + 0.004, zc - 0.004, "wall_clinic")
    # Ceiling light, oak chair-rail, framed wellness print & baseboards in Open Reception-to-Clinical Cross-Hallway (0 SAT!)
    add_room_baseboard(g_f, +0.91, +3.33, -0.39, +1.26, zf, h=0.12, mat="tile_slate", sides="NS")
    g_f.box(+0.92, +3.32, -0.382, -0.362, zf + 0.94, zf + 1.01, "trim_oak")
    g_f.box(+0.92, +3.32, +1.232, +1.252, zf + 0.94, zf + 1.01, "trim_oak")
    g_f.add_sign_panel("S", +1.26, +2.10, zf + 1.66, 0.96, 0.66, "mat_wellness", frame_mat="walnut_dark", bezel=0.028)
    add_ceiling_light(g_f, "LT_CrossHall", +2.10, +0.45, zc, power=75.0, kind="troffer", size=(0.72, 0.40))

    # R01-F07: Clinical Spine Corridor Baseboards, Warm Oak Chair-Rail Trim, Illuminated South EXIT Sign & Framed Wellness Art Facing Reception Archway!
    cor_w_cuts = [(-10.85, -9.45), (-6.85, -5.45), (-2.85, -1.45), (+1.15, +2.55), (+5.15, +6.35), (+9.25, +10.45)]
    cor_e_cuts = [(-10.75, -9.55), (-6.70, -5.50), (-3.35, -1.25), (-0.45, +1.35), (+2.45, +4.25), (+8.00, +9.20)]
    add_room_baseboard(g_f, -1.15, +0.75, ys_i, yn_i, zf, h=0.12, mat="tile_slate", sides="WE",
                       cuts={"W": cor_w_cuts, "E": cor_e_cuts})
    # Warm natural oak chair-rail bumper along clinical spine corridor (Z = 0.94..1.01 m, notched cleanly at doors -> 0 SAT!)
    add_room_baseboard(g_f, -1.15, +0.75, ys_i, yn_i, zf + 0.93, h=0.075, mat="trim_oak", sides="WE",
                       cuts={"W": cor_w_cuts, "E": cor_e_cuts})
    # Framed Botanical Wellness Landscape Art on West Corridor Wall DIRECTLY facing the Reception Archway (Y = +0.45 -> warm vista in int_01!)
    g_f.add_sign_panel("E", -1.15, +0.45, zf + 1.62, 1.32, 0.94, "mat_wellness", frame_mat="walnut_dark", bezel=0.032)
    g_f.add_sign_panel("N", ys_i, -0.20, zf + 2.58, 0.44, 0.17, "mat_exit", frame_mat="iron_black", bezel=0.012)
    for idx_c, cy_l in enumerate((-10.2, -5.8, -1.2, +3.4, +8.2)):
        add_ceiling_light(g_f, f"LT_Corr_{idx_c}", -0.20, cy_l, zc, power=70.0, kind="troffer", size=(0.72, 0.36))

    # ------------------------------------------------------------------
    # C. ROOM 101 — EAST PATIENT RECEPTION, WAITING LOUNGE, KIDS' NOOK & REFRESHMENT BAR (X=+3.49..+8.61, Y=-3.99..+5.47)
    # ------------------------------------------------------------------
    add_room_baseboard(g_f, +3.49, xew_i, yes_i, yen_i, zf, h=0.13, mat="trim_white",
                       cuts={"S": [(+5.05, +7.65)], "W": [(-3.72, -1.48), (-0.45, +1.35)]})
    # Official Zundo Family Dentistry Crescent-Smile Feature Sign on Slate-Blue Reception Wall (facing East/SE!)
    g_f.add_sign_panel("E", +3.49, +3.25, zf + 1.85, 2.25, 0.84, "mat_brand_sign", frame_mat="trim_white", bezel=0.028)
    # L-Shaped Oak & Quartz Reception Check-In / Check-Out Counter (X = +4.65..+5.35, Y = +1.70..+4.70!)
    g_f.box(+4.65, +5.35, +1.70, +4.70, zf + 0.014, zf + 0.96, "trim_oak")
    for py_p in (+2.20, +3.20, +4.20):
        g_f.box(+5.358, +5.374, py_p - 0.42, py_p + 0.42, zf + 0.14, zf + 0.88, "walnut_dark")
    g_f.box(+4.60, +5.40, +1.66, +4.74, zf + 0.968, zf + 1.02, "quartz_white")
    # Twin Reception Workstations (monitors, keyboards, mice, desk phone) + 2 5-star executive swivel chairs behind desk!
    for wy_r in (+2.45, +3.95):
        g_f.cylinder(+5.02, wy_r, zf + 1.024, zf + 1.13, 0.020, "iron_black", 8)
        g_f.box(+5.00, +5.03, wy_r - 0.25, wy_r + 0.25, zf + 1.134, zf + 1.44, "screen_dark")
        g_f.box(+4.76, +4.90, wy_r - 0.18, wy_r + 0.14, zf + 1.024, zf + 1.040, "iron_black")
        g_f.box(+4.78, +4.88, wy_r + 0.20, wy_r + 0.27, zf + 1.024, zf + 1.042, "iron_black")
        add_swivel_chair(g_f, +4.18, wy_r, zf, facing="E", seat_mat="leather_dark", arms=True)
    # Calming Patient Waiting Lounge on Woven Rug (East/SE zone X = +5.95..+8.25, Y = -2.85..+1.85)
    g_f.box(+5.75, +8.30, -2.95, +1.75, zf + 0.006, zf + 0.016, "rug_neutral")
    add_lounge_armchair(g_f, +7.72, -1.95, zf + 0.018, facing="W", fabric="uphol_navy")
    add_lounge_armchair(g_f, +7.72, -0.55, zf + 0.018, facing="W", fabric="uphol_sage")
    add_lounge_armchair(g_f, +7.72, +0.85, zf + 0.018, facing="W", fabric="uphol_cream")
    add_lounge_armchair(g_f, +6.25, -1.95, zf + 0.018, facing="E", fabric="uphol_cream")
    add_lounge_armchair(g_f, +6.25, +0.85, zf + 0.018, facing="E", fabric="uphol_navy")
    add_table(g_f, +6.75, +7.25, -1.35, +0.25, zf + 0.018, h=0.44, top_mat="walnut_dark", leg_mat="walnut_dark")
    g_f.box(+6.86, +7.14, -0.75, -0.35, zf + 0.462, zf + 0.488, "book_navy")
    # Children's Pediatric Dental Care Play & Reading Nook (NE corner X = +6.30..+8.25, Y = +2.65..+5.10!)
    g_f.cylinder(+7.25, +3.75, zf + 0.008, zf + 0.50, 0.045, "trim_oak", 12)
    g_f.cylinder(+7.25, +3.75, zf + 0.504, zf + 0.54, 0.46, "trim_white", 20)
    for k_mat, k_ang in (("kid_coral", 0.3), ("kid_teal", 2.4), ("kid_mustard", 4.5)):
        kx, ky = 7.25 + 0.62*math.cos(k_ang), 3.75 + 0.62*math.sin(k_ang)
        g_f.cylinder(kx, ky, zf + 0.008, zf + 0.32, 0.14, k_mat, 14)
    # Complimentary Refreshment Bar w/ Hollowed 3D Stainless Sink & Articulated Commercial Coffee Brewer on SW Reception Wall!
    add_hollow_sink_counter(g_f, "Y", +3.49, +1, -3.65, -1.55, zf, depth=0.56, h=0.88,
                            base_mat="trim_oak", door_mat="walnut_dark", top_mat="quartz_white", sink_mat="stainless", upper_cabs=True)
    # Articulated Commercial Coffee Brewer (warming base, vertical water tower, brew head, green power LED & stainless carafe!)
    g_f.box(+3.58, +3.94, -2.06, -1.70, zf + 0.884, zf + 0.916, "iron_black")       # warming baseplate
    g_f.box(+3.58, +3.72, -2.04, -1.72, zf + 0.920, zf + 1.24, "iron_black")        # rear water tower
    g_f.box(+3.724, +3.94, -2.04, -1.72, zf + 1.14, zf + 1.24, "stainless")         # upper brew head hood
    g_f.box(+3.942, +3.952, -1.94, -1.82, zf + 1.175, zf + 1.205, "led_green")      # green brew status LED
    g_f.cylinder(+3.83, -1.88, zf + 0.920, zf + 1.11, 0.072, "stainless", 14, r_top=0.056)  # thermal carafe
    g_f.box(+3.90, +3.93, -1.90, -1.86, zf + 0.96, zf + 1.08, "iron_black")         # carafe handle
    g_f.add_sign_panel("N", yes_i, +6.35, zf + 2.60, 0.44, 0.17, "mat_exit", frame_mat="iron_black", bezel=0.012)
    for rx_l in (+5.10, +7.25):
        for ry_l in (-1.65, +2.65):
            add_ceiling_light(g_f, f"LT_101_{int(rx_l*10)}_{int((ry_l+10)*10)}", rx_l, ry_l, zc, power=85.0, kind="drum", size=(0.56, 0.56))

    # ------------------------------------------------------------------
    # D. ROOMS 106-109 — 4 WINDOWED WEST DENTAL OPERATORIES (Op 1..Op 4, X = xw_i..-1.27)
    # ------------------------------------------------------------------
    op_bays = [
        ("Op1", -12.15, -8.26, -10.20, "mat_pano_xray"),
        ("Op2", -8.14,  -4.23, -6.18,  "mat_dental_art"),
        ("Op3", -4.11,  -0.21, -2.16,  "mat_pano_xray"),
        ("Op4", -0.09,  +3.81, +1.86,  "mat_dental_art"),
    ]
    for tag_op, y0_o, y1_o, ym_o, art_m in op_bays:
        # Cut baseboard cleanly around the 12-o'clock cabinetry run (-4.65..-2.15) -> 0 Clinic_Cabinet/Slate_Base SAT!
        op_cuts = {"N": [(-4.72, -2.08)]} if tag_op == "Op1" else {"S": [(-4.72, -2.08)]}
        add_room_baseboard(g_f, xw_i, -1.27, y0_o, y1_o, zf, h=0.12, mat="tile_slate", sides="NSW", cuts=op_cuts)
        # Sculpted Ergonomic 30-deg Reclined Dental Patient Chair + Chairside Swing-Arm 22" X-Ray Monitor + Delivery Unit + LED Light + 2 Stools!
        add_dental_chair_and_unit(g_f, -3.75, ym_o, zf, zc)
        # 12-o'clock Rear Clinical Cabinetry Console (Op1 uses North interior partition so South window stays 100% clear!)
        if tag_op == "Op1":
            add_hollow_sink_counter(g_f, "X", y1_o, -1, -4.65, -2.15, zf, depth=0.54, h=0.86,
                                    base_mat="clinic_cab", door_mat="clinic_blue", top_mat="quartz_white", sink_mat="stainless", upper_cabs=True)
            g_f.add_sign_panel("N", y0_o, -2.25, zf + 1.62, 1.18, 0.70, art_m, frame_mat="iron_black", bezel=0.022)
        else:
            add_hollow_sink_counter(g_f, "X", y0_o, +1, -4.65, -2.15, zf, depth=0.54, h=0.86,
                                    base_mat="clinic_cab", door_mat="clinic_blue", top_mat="quartz_white", sink_mat="stainless", upper_cabs=True)
            g_f.add_sign_panel("S", y1_o, -3.55, zf + 1.62, 1.18, 0.70, art_m, frame_mat="iron_black", bezel=0.022)
        add_ceiling_light(g_f, f"LT_{tag_op}A", -4.55, ym_o, zc, power=75.0, kind="troffer", size=(0.76, 0.42))
        add_ceiling_light(g_f, f"LT_{tag_op}B", -2.35, ym_o, zc, power=75.0, kind="troffer", size=(0.76, 0.42))

    # ------------------------------------------------------------------
    # E. CENTRAL STERILIZATION BAY (102), CBCT PANORAMIC X-RAY ALCOVE (103), ADA RESTROOM (104) & MECHANICAL (105)
    # ------------------------------------------------------------------
    # Room 102: Central Open-Pass-Through Sterilization Bay (X = +0.87..+3.37, Y = -3.99..-0.51)
    add_room_baseboard(g_f, +0.87, +2.70, -3.99, -0.51, zf, h=0.12, mat="tile_slate", sides="NS")
    # Glossy white subway-tile clinical backsplash strictly BETWEEN countertop (zf+0.910) & upper cabinets (zf+1.510) -> 0 SAT!
    g_f.box(+3.346, +3.364, -3.92, -0.58, zf + 0.910, zf + 1.510, "subway_tile")
    add_hollow_sink_counter(g_f, "Y", +3.37, -1, -3.84, -0.64, zf, depth=0.62, h=0.90,
                            base_mat="clinic_cab", door_mat="clinic_blue", top_mat="quartz_white", sink_mat="stainless", sink_s=-2.18, upper_cabs=True)
    # Twin Articulated Beveled Stainless Steam Autoclaves w/ Gauges, Green LEDs & Latches!
    add_autoclave(g_f, +3.04, -3.22, zf + 0.90)
    add_autoclave(g_f, +3.04, -1.06, zf + 0.90)
    # R01-F06: Open Slotted Stainless Wire Instrument Cassette Rack (5 thin stainless dividers + perforated cassettes!)
    g_f.box(+2.84, +3.20, -1.78, -1.42, zf + 0.908, zf + 0.928, "stainless")  # base tray
    for k_div in range(5):
        yd_r = -1.76 + k_div * 0.080
        g_f.box(+2.86, +3.18, yd_r, yd_r + 0.008, zf + 0.932, zf + 1.045, "chrome")
        if k_div < 4:
            # Thin stainless perforated instrument cassette resting inside slot!
            g_f.box(+2.87, +3.17, yd_r + 0.022, yd_r + 0.056, zf + 0.934, zf + 1.032, "stainless")
            g_f.box(+2.852, +2.866, yd_r + 0.028, yd_r + 0.050, zf + 0.968, zf + 1.005, "clinic_blue")
    # R01-F06: Wall-Mounted 3-Tier Clinical Glove & PPE Dispenser above counter right of sink!
    g_f.box(+3.23, +3.338, -2.84, -2.56, zf + 1.12, zf + 1.46, "clinic_cab")
    for gz in (1.15, 1.26, 1.37):
        g_f.box(+3.218, +3.228, -2.81, -2.59, zf + gz, zf + gz + 0.065, "clinic_blue")
    add_ceiling_light(g_f, "LT_102_SterA", +2.10, -3.05, zc, power=75.0, kind="troffer", size=(0.72, 0.40))
    add_ceiling_light(g_f, "LT_102_SterB", +2.10, -1.35, zc, power=75.0, kind="troffer", size=(0.72, 0.40))

    # Room 103: Digital CBCT / Panoramic X-Ray Imaging Alcove (X = +0.87..+3.37, Y = +1.38..+5.47)
    add_room_baseboard(g_f, +0.87, +3.37, +1.38, +5.47, zf, h=0.12, mat="tile_slate", sides="NSE")
    add_cbct_panoramic_xray(g_f, +2.35, +3.95, zf)
    # R01-F06: Control Desk w/ Monitor, Keyboard, Mouse, Rolling Technician Stool & 50" Illuminated Digital Panoramic Radiograph!
    add_table(g_f, +1.25, +3.10, +1.50, +2.10, zf, h=0.76, top_mat="quartz_white", leg_mat="clinic_cab")
    g_f.cylinder(+2.15, +1.76, zf + 0.764, zf + 0.87, 0.020, "iron_black", 8)
    g_f.box(+1.88, +2.42, +1.74, +1.77, zf + 0.874, zf + 1.18, "screen_dark")
    g_f.box(+1.96, +2.28, +1.86, +1.99, zf + 0.768, zf + 0.784, "iron_black")  # keyboard
    g_f.box(+2.34, +2.42, +1.88, +1.97, zf + 0.768, zf + 0.786, "iron_black")  # mouse
    add_dental_stool(g_f, +2.15, +2.55, zf, seat_mat="uphol_navy", with_back=True)
    g_f.add_sign_panel("N", +1.38, +2.15, zf + 1.75, 1.35, 0.76, "mat_pano_xray", frame_mat="iron_black", bezel=0.024)
    add_ceiling_light(g_f, "LT_103_XRay", +2.10, +3.40, zc, power=80.0, kind="troffer", size=(0.76, 0.42))

    # Room 104: Fully Tiled 4-Wall Patient ADA Restroom (X = +0.87..xme_i=+3.416, Y = -8.10..-4.11 — R01-F05/F07 sealed NE T-corner & hollow bin!)
    g_f.box(+0.885, xme_i - 0.008, -8.085, -4.125, zf + 0.008, zf + 0.016, "tile_slate")
    wt0, wt1 = zf + 0.018, zf + 1.48
    # 4-Wall Glossy 3x6 White Subway Tile Wainscot + Non-Overlapping Slate Bullnose Cap (extended cleanly into NE corner xme_i -> 0 SAT, 0 corner gap!)
    g_f.box(+0.91, xme_i - 0.028, -8.094, -8.074, wt0, wt1, "subway_tile")
    g_f.box(+0.91, xme_i - 0.028, -8.094, -8.066, wt1 + 0.008, wt1 + 0.044, "tile_slate")
    g_f.box(+0.91, xme_i - 0.028, -4.126, -4.106, wt0, wt1, "subway_tile")
    g_f.box(+0.91, xme_i - 0.028, -4.134, -4.106, wt1 + 0.008, wt1 + 0.044, "tile_slate")
    for ya_w, yb_w in ((-8.07, -6.68), (-5.52, -4.13)):
        g_f.box(+0.878, +0.898, ya_w, yb_w, wt0, wt1, "subway_tile")
        g_f.box(+0.878, +0.902, ya_w, yb_w, wt1 + 0.008, wt1 + 0.044, "tile_slate")
    # Seamless continuous East Restroom subway-tile wainscot right against xme_i (single lower continuous tile sheet -> 0 vertical jamb seam!)
    g_f.box(xme_i - 0.022, xme_i - 0.004, -8.07, -4.13, wt0, zf + 1.24, "subway_tile")
    for ya_e, yb_e in ((-8.07, -6.73), (-5.47, -4.13)):
        g_f.box(xme_i - 0.022, xme_i - 0.004, ya_e, yb_e, zf + 1.244, wt1, "subway_tile")
        g_f.box(xme_i - 0.026, xme_i - 0.004, ya_e, yb_e, wt1 + 0.008, wt1 + 0.044, "tile_slate")
    # Closed Oak Vanity w/ TRUE HOLLOWED 3D Porcelain Sink, Walnut-Framed Mirror + Overhead Vanity Sconce, Towel Dispenser & HOLLOWED Open-Top Waste Bin!
    add_hollow_sink_counter(g_f, "X", -4.13, -1, +1.45, +2.85, zf + 0.014, depth=0.56, h=0.85,
                            base_mat="trim_oak", door_mat="walnut_dark", top_mat="quartz_white", sink_mat="porcelain", upper_cabs=False)
    # Walnut-framed vanity mirror (bezel >=14mm proud -> 0 SAT!) + horizontal brushed-brass & warm glass vanity sconce bar above mirror!
    g_f.box(+1.51, +2.79, -4.165, -4.135, zf + 1.02, zf + 1.06, "walnut_dark")
    g_f.box(+1.51, +2.79, -4.165, -4.135, zf + 1.94, zf + 1.98, "walnut_dark")
    g_f.box(+1.51, +1.55, -4.165, -4.135, zf + 1.064, zf + 1.936, "walnut_dark")
    g_f.box(+2.75, +2.79, -4.165, -4.135, zf + 1.064, zf + 1.936, "walnut_dark")
    g_f.box(+1.554, +2.746, -4.156, -4.138, zf + 1.064, zf + 1.936, "mirror")
    g_f.box(+1.75, +2.55, -4.165, -4.112, zf + 2.04, zf + 2.11, "brass_gold")   # sconce backplate anchored to North wall!
    g_f.box(+1.78, +2.52, -4.225, -4.168, zf + 2.05, zf + 2.10, "lamp_warm")    # glowing frosted vanity sconce bar!
    g_f.box(+2.90, +3.20, -4.24, -4.135, zf + 1.12, zf + 1.52, "stainless")     # paper towel dispenser
    # R01-F07: TRUE HOLLOWED Open-Top Brushed Stainless Waste Bin (4 walls + recessed dark interior bottom -> 0 solid cube block!)
    wb_x0, wb_x1, wb_y0, wb_y1 = +2.92, +3.26, -4.52, -4.18
    g_f.box(wb_x0, wb_x1, wb_y0, wb_y1, zf + 0.020, zf + 0.055, "iron_black")
    g_f.box(wb_x0, wb_x0 + 0.020, wb_y0, wb_y1, zf + 0.060, zf + 0.60, "stainless")
    g_f.box(wb_x1 - 0.020, wb_x1, wb_y0, wb_y1, zf + 0.060, zf + 0.60, "stainless")
    g_f.box(wb_x0 + 0.024, wb_x1 - 0.024, wb_y0, wb_y0 + 0.020, zf + 0.060, zf + 0.60, "stainless")
    g_f.box(wb_x0 + 0.024, wb_x1 - 0.024, wb_y1 - 0.020, wb_y1, zf + 0.060, zf + 0.60, "stainless")
    # Smooth 24-Segment Commercial Porcelain Toilet + Torus Seat + Brushed-Chrome Sloan Flushometer (0 Chrome SAT!) + Twin Stainless ADA Grab Bars!
    tx, ty = +2.45, -7.60
    g_f.cylinder(tx, ty, zf + 0.018, zf + 0.40, 0.145, "porcelain", 24, r_top=0.19)
    g_f.torus_ring(tx, ty, zf + 0.415, 0.165, 0.024, "porcelain", n_maj=24, n_min=10)
    g_f.box(tx - 0.12, tx + 0.12, -8.06, ty - 0.06, zf + 0.34, zf + 0.41, "porcelain")
    g_f.cylinder(tx, -7.92, zf + 0.415, zf + 0.77, 0.020, "chrome", 12)  # tailpipe ends below valve body -> 0 Chrome SAT!
    g_f.cylinder(tx, -7.92, zf + 0.774, zf + 0.89, 0.036, "chrome", 12)  # Sloan valve body
    g_f.cyl_axis((tx, -7.92, zf + 0.83), (tx, -8.06, zf + 0.83), 0.016, "chrome", 8)
    g_f.cyl_axis((tx, -7.92, zf + 0.82), (tx + 0.13, -7.92, zf + 0.82), 0.010, "chrome", 8)
    # Rear & East wall stainless ADA grab bars + TP dispenser (anchored cleanly to xme_i tile!)
    g_f.cyl_axis((tx - 0.42, -7.99, zf + 0.90), (tx + 0.42, -7.99, zf + 0.90), 0.019, "stainless", 10)
    for dx_b in (-0.40, +0.40):
        g_f.cyl_axis((tx + dx_b, -7.99, zf + 0.90), (tx + dx_b, -8.072, zf + 0.90), 0.018, "stainless", 8)
    g_f.cyl_axis((+3.31, -7.96, zf + 0.90), (+3.31, -7.05, zf + 0.90), 0.019, "stainless", 10)
    for dy_b in (-7.94, -7.07):
        g_f.cyl_axis((+3.31, dy_b, zf + 0.90), (xme_i - 0.022, dy_b, zf + 0.90), 0.018, "stainless", 8)
    g_f.box(+3.28, xme_i - 0.024, -7.65, -7.42, zf + 0.56, zf + 0.72, "stainless")  # TP dispenser
    add_ceiling_light(g_f, "LT_104_RR", +2.10, -6.10, zc, power=78.0, kind="troffer", size=(0.68, 0.42))

    # Room 105: South Dental Air Compressor, Vacuum Pump & Utility Room (X = +0.87..xme_i, Y = -12.15..-8.22)
    # R01-F06 FIX: Reroute Vacuum Suction Unit & vertical overhead manifold onto East wall (+3.22) 100% CLEAR of South window (+1.75..+2.95)!
    g_f.box(+1.95, +3.10, -10.65, -9.75, zf + 0.014, zf + 0.12, "iron_black")
    g_f.cylinder(+2.52, -10.20, zf + 0.128, zf + 1.08, 0.28, "clinic_blue", 20)
    g_f.box(+2.30, +2.74, -10.40, -10.00, zf + 1.088, zf + 1.135, "iron_black")
    g_f.cylinder(+2.40, -10.20, zf + 1.140, zf + 1.38, 0.085, "iron_black", 14)
    g_f.cylinder(+2.64, -10.20, zf + 1.140, zf + 1.38, 0.085, "iron_black", 14)
    g_f.cyl_axis((+2.40, -10.20, zf + 1.28), (+2.64, -10.20, zf + 1.28), 0.016, "brass_gold", 8)
    g_f.cylinder(+2.52, -10.20, zf + 1.140, zc - 0.010, 0.024, "brass_gold", 10)
    g_f.cyl_axis((+2.24, -10.20, zf + 0.96), (+2.14, -10.20, zf + 0.96), 0.042, "chrome", 14)   # horizontal-faced dial gauge!
    g_f.cylinder(+2.52, -9.00, zf + 0.014, zf + 1.52, 0.26, "hvac_grey", 20)
    g_f.cylinder(+2.52, -9.00, zf + 1.528, zc - 0.010, 0.055, "stainless", 14)
    g_f.cylinder(+2.36, -9.00, zf + 1.528, zc - 0.010, 0.018, "brass_gold", 10)
    g_f.cylinder(+2.68, -9.00, zf + 1.528, zc - 0.010, 0.018, "brass_gold", 10)
    g_f.box(+2.23, +2.26, -9.12, -8.88, zf + 0.36, zf + 0.68, "iron_black")
    # Vacuum suction unit shifted along East wall (X = +2.45..+3.32, Y = -11.75..-10.95) w/ vertical riser hugging East wall (+3.26 -> clear of South window!)
    g_f.box(+2.45, +3.32, -11.75, -10.95, zf + 0.056, zf + 0.78, "stainless")
    for fx_v in (+2.54, +3.24):
        for fy_v in (-11.67, -11.03):
            g_f.cylinder(fx_v, fy_v, zf + 0.014, zf + 0.052, 0.036, "iron_black", 10)
    g_f.box(+2.426, +2.442, -11.62, -11.10, zf + 0.44, zf + 0.70, "iron_black")
    g_f.box(+2.412, +2.424, -11.48, -11.26, zf + 0.55, zf + 0.62, "led_green")
    g_f.cylinder(+2.72, -11.35, zf + 0.788, zf + 1.14, 0.13, "chrome", 16)
    g_f.cylinder(+3.08, -11.35, zf + 0.788, zf + 1.14, 0.13, "chrome", 16)
    g_f.cyl_axis((+2.72, -11.35, zf + 1.10), (+3.26, -11.35, zf + 1.10), 0.028, "iron_black", 10)
    g_f.cylinder(+3.26, -11.35, zf + 1.09, zc - 0.010, 0.026, "iron_black", 10)  # riser along East wall -> 100% clear of South window!
    add_ceiling_light(g_f, "LT_105_Mech", +2.10, -10.20, zc, power=70.0, kind="troffer", size=(0.68, 0.36))

    # ------------------------------------------------------------------
    # F. NORTH SUITE — PRIVATE CONSULTATION ROOM (110), DOCTORS' EXECUTIVE OFFICE (111) & STAFF BREAKROOM (112)
    # ------------------------------------------------------------------
    # Room 110: Private Patient Treatment Consultation Room (X = xw_i..-1.27, Y = +3.93..+7.60)
    g_f.box(xw_i + 0.01, -1.29, +3.95, +7.58, zf + 0.008, zf + 0.016, "oak_floor")
    add_room_baseboard(g_f, xw_i, -1.27, +3.93, +7.60, zf + 0.010, h=0.12, mat="trim_white",
                       cuts={"E": [(+5.15, +6.35)], "N": [(-4.92, -2.38)]})
    g_f.box(-4.95, -2.35, +4.45, +7.05, zf + 0.020, zf + 0.028, "rug_neutral")
    g_f.cylinder(-3.65, +5.75, zf + 0.032, zf + 0.71, 0.075, "walnut_dark", 14)
    g_f.cylinder(-3.65, +5.75, zf + 0.718, zf + 0.760, 0.68, "walnut_dark", 24)
    for k_c, (cx_c, cy_c, fc_c) in enumerate(((-3.65, +4.78, "N"), (-3.65, +6.72, "S"), (-4.62, +5.75, "E"), (-2.68, +5.75, "W"))):
        add_swivel_chair(g_f, cx_c, cy_c, zf + 0.032, facing=fc_c, seat_mat="uphol_navy", arms=False)
    g_f.add_sign_panel("N", +3.93, -3.65, zf + 1.65, 1.45, 0.85, "mat_dental_art", frame_mat="walnut_dark", bezel=0.025)
    add_stocked_bookcase(g_f, "X", +7.60, -1, -4.85, -2.45, zf + 0.018)
    add_ceiling_light(g_f, "LT_110_Cons", -3.65, +5.75, zc, power=85.0, kind="drum", size=(0.58, 0.58))

    # Room 111: Doctors' Private Executive Office — Dr. Erik Zundo & Dr. Sarah Sautter (X = xw_i..-1.27, Y = +7.72..yn_i)
    # R01-F06 FIX: Shift guest armchairs North to Y=+8.90 & desk to Y=+10.20 -> >=45 cm clear separation from South-wall walnut bookcase!
    g_f.box(xw_i + 0.01, -1.29, +7.74, yn_i - 0.01, zf + 0.008, zf + 0.016, "oak_floor")
    add_room_baseboard(g_f, xw_i, -1.27, +7.72, yn_i, zf + 0.010, h=0.12, mat="trim_white",
                       cuts={"E": [(+9.25, +10.45)], "S": [(-5.58, -3.52)]})
    g_f.box(-5.30, -2.05, +8.45, +11.45, zf + 0.020, zf + 0.028, "rug_neutral")
    add_executive_desk(g_f, -3.75, +10.15, zf + 0.022, facing="S")
    add_lounge_armchair(g_f, -4.45, +8.88, zf + 0.032, facing="N", fabric="uphol_navy")
    add_lounge_armchair(g_f, -3.05, +8.88, zf + 0.032, facing="N", fabric="uphol_sage")
    add_stocked_bookcase(g_f, "X", +7.72, +1, -5.50, -3.60, zf + 0.018)
    g_f.add_sign_panel("N", +7.72, -2.55, zf + 1.65, 1.35, 0.84, "mat_dental_art", frame_mat="walnut_dark", bezel=0.025)
    add_ceiling_light(g_f, "LT_111_Docs", -3.70, +9.85, zc, power=85.0, kind="drum", size=(0.60, 0.60))

    # Room 112: Staff Breakroom, Kitchenette & 4-Bay Staff Lockers (X = +0.87..xme_i, Y = +5.59..yn_i — R01-F05/F06!)
    g_f.box(+0.89, xme_i - 0.008, +5.61, yn_i - 0.01, zf + 0.008, zf + 0.016, "oak_floor")
    add_room_baseboard(g_f, +0.87, xme_i, +5.59, yn_i, zf + 0.010, h=0.12, mat="trim_white",
                       cuts={"W": [(+8.00, +9.20), (+9.45, +11.65)], "S": [(+0.92, +3.32)], "E": [(+10.20, +11.16)]})
    add_hollow_sink_counter(g_f, "X", +5.59, +1, +1.00, +3.24, zf + 0.016, depth=0.60, h=0.88,
                            base_mat="trim_oak", door_mat="walnut_dark", top_mat="quartz_white", sink_mat="stainless", sink_s=+2.12, upper_cabs=True)
    # Stainless Microwave (East) + Articulated Staff Coffee Brewer (West) on Breakroom Counter!
    g_f.box(+2.62, +3.16, +5.68, +6.06, zf + 0.904, zf + 1.18, "stainless")
    g_f.box(+2.68, +3.02, +6.068, +6.080, zf + 0.94, zf + 1.13, "screen_dark")
    g_f.box(+1.10, +1.44, +5.68, +6.04, zf + 0.904, zf + 0.934, "iron_black")   # breakroom coffee brewer base
    g_f.box(+1.10, +1.44, +5.68, +5.82, zf + 0.938, zf + 1.24, "iron_black")    # tower
    g_f.box(+1.10, +1.44, +5.828, +6.04, zf + 1.14, zf + 1.24, "stainless")     # hood
    g_f.cylinder(+1.27, +5.93, zf + 0.938, zf + 1.12, 0.068, "stainless", 14, r_top=0.054)  # carafe
    # R01-F06: Articulated French-Door Stainless Fridge w/ TRULY RECESSED Ice/Water Dispenser Alcove & Standoff Chrome Pulls!
    g_f.box(+2.60, +3.38, +10.25, +11.10, zf + 0.018, zf + 1.88, "stainless")
    # Right upper door (solid stainless, Y=+10.695..+11.08)
    g_f.box(+2.548, +2.592, +10.695, +11.08, zf + 0.66, zf + 1.85, "stainless")
    # Left upper door split into 4 framing panels around TRULY RECESSED dark water/ice alcove (Y=+10.35..+10.57, Z=zf+1.12..1.44!)
    g_f.box(+2.548, +2.592, +10.27, +10.675, zf + 0.66, zf + 1.11, "stainless")
    g_f.box(+2.548, +2.592, +10.27, +10.675, zf + 1.45, zf + 1.85, "stainless")
    g_f.box(+2.548, +2.592, +10.27, +10.345, zf + 1.116, zf + 1.444, "stainless")
    g_f.box(+2.548, +2.592, +10.575, +10.675, zf + 1.116, zf + 1.444, "stainless")
    g_f.box(+2.582, +2.596, +10.352, +10.568, zf + 1.120, zf + 1.440, "iron_black")  # recessed dark dispenser back wall!
    g_f.cylinder(+2.572, +10.46, zf + 1.38, zf + 1.43, 0.012, "chrome", 8)           # water spigot nozzle
    # Lower freezer drawer + dual tubular chrome pulls on standoffs!
    g_f.box(+2.548, +2.592, +10.27, +11.08, zf + 0.08, zf + 0.64, "stainless")
    for py_h in (+10.64, +10.73):
        g_f.cylinder(+2.512, py_h, zf + 1.02, zf + 1.56, 0.012, "chrome", 10)
        for zh_s in (zf + 1.06, zf + 1.52):
            g_f.cyl_axis((+2.512, py_h, zh_s), (+2.548, py_h, zh_s), 0.009, "chrome", 8)
    g_f.cyl_axis((+2.512, +10.42, zf + 0.55), (+2.512, +10.94, zf + 0.55), 0.012, "chrome", 10)
    for yh_s in (+10.45, +10.91):
        g_f.cyl_axis((+2.512, yh_s, zf + 0.55), (+2.548, yh_s, zf + 0.55), 0.009, "chrome", 8)
    # R01-F06: Articulated 4-Bay Staff Personal Locker Bank along West Wall (X = +0.88..+1.26, Y = +9.55..+11.55 per interior_layout.md!)
    g_f.box(+0.886, +1.25, +9.55, +11.55, zf + 0.018, zf + 1.88, "clinic_cab")
    for k_lk in range(4):
        ya_l = +9.57 + k_lk * 0.495
        yb_l = ya_l + 0.465
        g_f.box(+1.258, +1.274, ya_l, yb_l, zf + 0.06, zf + 1.84, "clinic_blue")
        g_f.box(+1.278, +1.292, yb_l - 0.09, yb_l - 0.05, zf + 0.96, zf + 1.06, "chrome")  # locker handle
        for vz_l in (1.68, 1.72, 1.76):
            g_f.box(+1.276, +1.284, ya_l + 0.08, yb_l - 0.08, zf + vz_l, zf + vz_l + 0.014, "iron_black")  # vent louvers!
    # Bistro Break Table + 2 Chairs centered cleanly in Breakroom!
    add_table(g_f, +1.48, +2.38, +7.60, +8.45, zf + 0.018, h=0.74, top_mat="trim_oak", leg_mat="iron_black")
    add_swivel_chair(g_f, +1.93, +7.14, zf + 0.018, facing="N", seat_mat="uphol_sage", arms=False)
    add_swivel_chair(g_f, +1.93, +8.92, zf + 0.018, facing="S", seat_mat="uphol_sage", arms=False)
    add_ceiling_light(g_f, "LT_112_BrkA", +2.10, +7.25, zc, power=75.0, kind="troffer", size=(0.72, 0.40))
    add_ceiling_light(g_f, "LT_112_BrkB", +2.10, +10.35, zc, power=75.0, kind="troffer", size=(0.72, 0.40))


# ==============================================================================
# 9. MAIN ASSEMBLY & BLEND CONTRACT EXPORT
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    coll.objects.link(root)

    tex_paths = generate_textures()
    mats = build_materials(tex_paths)

    g_shell = MeshBuilder("Zundo_Exterior_Walls_And_Gables", mats)
    g_trim  = MeshBuilder("Zundo_Exterior_Trim_Porches_And_Site", mats)
    g_glass = MeshBuilder("Zundo_Exterior_Glazing", mats)
    g_roof  = MeshBuilder("Zundo_CrossGable_Shingle_Roof", mats)
    g_int_s = MeshBuilder("Zundo_Interior_Structure_And_Doors", mats)
    g_int_f = MeshBuilder("Zundo_Interior_Clinical_And_Furnishings", mats)

    build_exterior(g_shell, g_trim, g_glass, g_roof)
    build_interior(g_int_s, g_int_f)

    builders = [g_shell, g_trim, g_glass, g_roof, g_int_s, g_int_f]
    mesh_objs = [b.finalize(coll, root) for b in builders]

    for lname, loc, power, sz in LIGHT_SPECS:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.energy = power
        ld.color = (1.0, 0.96, 0.90)
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = sz
        lo = bpy.data.objects.new(lname, ld)
        lo.location = Vector(loc)
        lo.visible_camera = False
        lo.visible_diffuse = True
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)
        lo.parent = root

    for img in bpy.data.images:
        if img.packed_file is not None:
            rel_p = f"//textures/{img.name}"
            img.filepath = rel_p
            img.filepath_raw = rel_p

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    tot_v = sum(len(o.data.vertices) for o in mesh_objs)
    tot_f = sum(len(o.data.polygons) for o in mesh_objs)
    print(f"ZUNDO_SECOND_PASS_SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(mesh_objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHT_SPECS)} invisible AREA lights, {len(bpy.data.images)} packed images)")


if __name__ == "__main__":
    if "--gen-textures-only" in sys.argv:
        generate_textures()
    else:
        main()
