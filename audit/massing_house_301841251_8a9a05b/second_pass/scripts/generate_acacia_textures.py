import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "massing_house_301841251_8a9a05b"
TEX_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "textures")
os.makedirs(TEX_DIR, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def fnt(sz, kind="serif"):
    return ImageFont.truetype(FONT_SANS if kind == "sans" else FONT_SERIF, sz)

def save_ss(im, name):
    w, h = im.size
    im.resize((w // 2, h // 2), Image.LANCZOS).convert("RGBA").save(os.path.join(TEX_DIR, name))

def make_tudor_brick():
    """Authentic deep dark red-brown/russet 1929 Terry House / Acacia Tudor running-bond brick (sv_01..05!)."""
    rng = random.Random(1929)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (118, 112, 104, 255))
    dr = ImageDraw.Draw(im)
    cols = [(94, 38, 28), (82, 32, 24), (108, 46, 34), (72, 30, 24), (116, 52, 38), (64, 28, 24)]
    rows, nc = 22, 8
    rh, cw = H / rows, W / nc
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, nc + 1):
            x0, y0 = int(c * cw + off + 3), int(r * rh + 3)
            x1, y1 = int((c + 1) * cw + off - 3), int((r + 1) * rh - 3)
            bc = rng.choice(cols); j = rng.randint(-9, 9)
            dr.rectangle([x0, y0, x1, y1], fill=tuple(max(0, min(255, v + j)) for v in bc) + (255,))
    save_ss(im, "acacia_brick.png")

def make_variegated_roof_tile():
    """Iconic Acacia variegated rust-red, weathered-rose & slate-gray clay/slate roof tile (sv_01, sv_04, sv_05!)."""
    rng = random.Random(608)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (52, 42, 40, 255))
    dr = ImageDraw.Draw(im)
    palette = [
        (126, 62, 54), (114, 54, 48), (138, 74, 66),   # weathered rose-terracotta
        (104, 96, 94), (92, 86, 86), (116, 106, 102),  # warm slate gray
        (98, 56, 48), (82, 68, 66),                    # dark russet/charcoal blend
    ]
    rows, cols = 18, 12
    rh, cw = H / rows, W / cols
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, cols + 1):
            bc = rng.choice(palette); j = rng.randint(-8, 8)
            x0, y0 = int(c * cw + off + 2), int(r * rh + 2)
            x1, y1 = int((c + 1) * cw + off - 2), int((r + 1) * rh - 2)
            dr.rectangle([x0, y0, x1, y1], fill=tuple(max(0, min(255, v + j)) for v in bc) + (255,))
            dr.line([(x0, y1 - 2), (x1, y1 - 2)], fill=(42, 34, 32, 255), width=3)
    save_ss(im, "acacia_roof_tile.png")

def make_stucco_and_stone():
    # Cream Tudor roughcast stucco
    rng = random.Random(1959)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (226, 222, 212, 255))
    dr = ImageDraw.Draw(im)
    for _ in range(1800):
        px, py = rng.randint(0, W - 8), rng.randint(0, H - 8)
        v = rng.randint(212, 236)
        dr.rectangle([px, py, px + rng.randint(3, 8), py + rng.randint(3, 8)], fill=(v, v - 3, v - 10, 255))
    save_ss(im, "acacia_stucco.png")

    # Pale Indiana limestone ashlar (for arched surrounds, porch pavilion & quoins!)
    im = Image.new("RGBA", (W, H), (168, 160, 146, 255))
    dr = ImageDraw.Draw(im)
    rows = 8; rh = H / rows
    for r in range(rows):
        x = -(r % 2) * 140
        while x < W:
            bw = rng.randint(240, 360); v = rng.randint(196, 212)
            dr.rectangle([x + 3, int(r * rh) + 3, x + bw - 3, int((r + 1) * rh) - 3], fill=(v + 4, v, v - 14, 255))
            x += bw
    save_ss(im, "acacia_limestone.png")

    # Warm oak hardwood plank floor
    im = Image.new("RGBA", (W, H), (54, 38, 24, 255))
    dr = ImageDraw.Draw(im)
    for r in range(12):
        x = -rng.randint(0, 220); y0, y1 = int(r * H / 12), int((r + 1) * H / 12)
        while x < W:
            pw = rng.randint(260, 420); dv = rng.randint(-12, 12)
            dr.rectangle([x + 2, y0 + 2, x + pw - 2, y1 - 2], fill=(148 + dv, 104 + dv, 62 + dv, 255))
            x += pw
    save_ss(im, "acacia_oak_floor.png")

    # Cream terrazzo lobby floor
    im = Image.new("RGBA", (W, H), (220, 214, 200, 255))
    dr = ImageDraw.Draw(im)
    for _ in range(900):
        px, py = rng.randint(0, W - 10), rng.randint(0, H - 10); sz = rng.randint(4, 10)
        col = rng.choice([(168, 158, 140, 255), (120, 110, 96, 255), (196, 168, 92, 255), (242, 240, 234, 255)])
        dr.ellipse([px, py, px + sz, py + sz], fill=col)
    for k in range(0, W, 256):
        dr.line([(k, 0), (k, H)], fill=(176, 144, 72, 255), width=4)
        dr.line([(0, k), (W, k)], fill=(176, 144, 72, 255), width=4)
    save_ss(im, "acacia_terrazzo.png")

    # White subway tile (bathrooms) + ceramic tile floor w/ crisp grout
    im = Image.new("RGBA", (W, H), (176, 178, 180, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8; rh, cw = H / rows, W / cols
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, cols + 1):
            dr.rectangle([int(c*cw+off+3), int(r*rh+3), int((c+1)*cw+off-3), int((r+1)*rh-3)], fill=(242, 242, 238, 255))
    save_ss(im, "acacia_subway_tile.png")

    im = Image.new("RGBA", (W, H), (156, 160, 164, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            j = ((r * 5 + c * 9) % 7) - 3
            dr.rectangle([c*128+4, r*128+4, (c+1)*128-4, (r+1)*128-4], fill=(214+j, 214+j, 212+j, 255))
    save_ss(im, "acacia_bath_floor.png")

def make_acacia_branding_and_art():
    # 1. Segmental Indiana Limestone Porch Arch Spandrel w/ Curved Backlit Gold "ACACIA" Letters (exact sv_05_waldron_west_zoom.jpg!)
    W_p, H_p = 1800, 720
    im = Image.new("RGBA", (W_p, H_p), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Draw pale Indiana limestone spandrel above segmental arch opening (center x=900, arch crown y=290, springings y=680!)
    arch_pts = [(0, 0), (W_p, 0), (W_p, H_p)]
    for i in range(41):
        t = 1.0 - i / 40.0  # right to left
        ang = math.radians(24.0 + t * 132.0)  # gentle segmental arch
        x = int(W_p * 0.5 + (W_p * 0.54) * math.cos(ang))
        y = int(H_p * 1.62 - (H_p * 1.24) * math.sin(ang))
        arch_pts.append((max(0, min(W_p, x)), max(220, min(H_p, y))))
    arch_pts.append((0, H_p))
    dr.polygon(arch_pts, fill=(212, 204, 186, 255))
    # Subtle warm gold inner arch trim molding
    trim_pts = arch_pts[3:-1]
    dr.line(trim_pts, fill=(176, 166, 146, 255), width=22)
    dr.line([(x, y - 16) for x, y in trim_pts], fill=(232, 198, 128, 255), width=6)
    # 6 individually curved, unstretched gold-serif "A C A C I A" letters hugging the exact segmental arch curve!
    f_arch = fnt(132)
    letters = "ACACIA"
    for idx, ch in enumerate(letters):
        u = (idx - 2.5) / 2.5  # -1.0 .. +1.0
        ang_rad = math.radians(90.0 - u * 23.0)
        cx = int(W_p * 0.5 + 880 * math.cos(ang_rad))
        cy = int(H_p * 1.56 - 920 * math.sin(ang_rad))
        rot_deg = -u * 16.0
        tile = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
        tdr = ImageDraw.Draw(tile)
        # Warm backlit golden halo + crisp dark-bronze embossed gold letter face
        tdr.text((112, 114), ch, fill=(76, 52, 18, 220), font=f_arch, anchor="mm")
        tdr.text((110, 110), ch, fill=(214, 168, 52, 255), font=f_arch, anchor="mm")
        rot = tile.rotate(rot_deg, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(rot, (cx - rot.width // 2, cy - rot.height // 2))
    save_ss(im, "acacia_porch_arch.png")

    # 2. Iconic Black & Gold "Acacia / AKAKIA" Patio Terrace Sign (exact sv_04/sv_05!)
    im = Image.new("RGBA", (1200, 600), (18, 18, 20, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 1184, 584], outline=(218, 176, 48, 255), width=14)
    dr.text((600, 215), "Acacia", fill=(236, 194, 58, 255), font=fnt(182), anchor="mm")
    dr.line([(180, 330), (1020, 330)], fill=(218, 176, 48, 255), width=8)
    dr.text((600, 455), "A K A K I A  •  EST. 1907", fill=(232, 192, 62, 255), font=fnt(74, "sans"), anchor="mm")
    save_ss(im, "acacia_patio_sign.png")

    # 3. SW Front Lawn Stone Monument Sign ("ACACIA FRATERNITY • 608 WALDRON STREET")
    im = Image.new("RGBA", (1400, 560), (206, 198, 178, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 1380, 540], fill=(26, 24, 22, 255), outline=(216, 176, 56, 255), width=14)
    dr.text((700, 185), "ACACIA FRATERNITY", fill=(234, 194, 62, 255), font=fnt(92), anchor="mm")
    dr.line([(160, 285), (1240, 285)], fill=(216, 176, 56, 255), width=6)
    dr.text((700, 365), "PURDUE CHAPTER  •  ESTABLISHED 1907", fill=(242, 238, 226, 255), font=fnt(44, "sans"), anchor="mm")
    dr.text((700, 450), "608 WALDRON STREET  •  WEST LAFAYETTE", fill=(214, 180, 74, 255), font=fnt(36, "sans"), anchor="mm")
    save_ss(im, "acacia_monument_sign.png")

    # 4. Flush Circular Inlaid Lobby Terrazzo Crest Medallion (TRANSPARENT outer corners — ZERO square patch!)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse([36, 36, 988, 988], fill=(24, 22, 20, 255), outline=(218, 178, 56, 255), width=26)
    dr.ellipse([88, 88, 936, 936], outline=(218, 178, 56, 255), width=10)
    # Iconic Acacia 3-4-5 right triangle emblem in gold!
    dr.polygon([(512, 192), (266, 688), (758, 688)], outline=(232, 192, 62, 255), width=18)
    dr.text((512, 498), "A", fill=(232, 192, 62, 255), font=fnt(204), anchor="mm")
    dr.text((512, 792), "ACACIA • 1907", fill=(238, 202, 76, 255), font=fnt(64, "sans"), anchor="mm")
    save_ss(im, "acacia_lobby_crest.png")

    # 5. Founders' Wall Bronze Roster Plaque (Founders' Room!)
    im = Image.new("RGBA", (1400, 760), (24, 22, 20, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([22, 22, 1378, 738], outline=(216, 176, 56, 255), width=14)
    dr.text((700, 120), "ACACIA FRATERNITY • PURDUE CHAPTER", fill=(232, 192, 64, 255), font=fnt(52), anchor="mm")
    dr.text((700, 205), "FOUNDERS' WALL & HUMAN SERVICE HONOR ROLL", fill=(244, 240, 228, 255), font=fnt(36, "sans"), anchor="mm")
    dr.line([(140, 260), (1260, 260)], fill=(216, 176, 56, 255), width=5)
    cols_t = ["CHARTERED OCT 11, 1907", "TERRY HOUSE • 1959", "RENEW ACACIA • 2024",
              "HUMAN SERVICE MOTTO", "ORDER OF PYTHAGORAS", "PURDUE CHAPTER HOUSE"]
    for i, t in enumerate(cols_t):
        cx = 380 if i < 3 else 1020; cy = 360 + (i % 3) * 120
        dr.rectangle([cx - 250, cy - 38, cx + 250, cy + 38], outline=(188, 152, 54, 255), width=4)
        dr.text((cx, cy), t, fill=(234, 212, 146, 255), font=fnt(30, "sans"), anchor="mm")
    save_ss(im, "acacia_founders_wall.png")

    # 6. Chapter Composite Portrait Board (Heritage Room / Corridor)
    im = Image.new("RGBA", (1400, 900), (22, 20, 18, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([22, 22, 1378, 878], outline=(218, 178, 56, 255), width=12)
    dr.text((700, 88), "PURDUE ACACIA • CHAPTER COMPOSITE", fill=(234, 194, 64, 255), font=fnt(40, "sans"), anchor="mm")
    for r in range(3):
        for c in range(8):
            x0, y0 = 110 + c * 150, 170 + r * 220
            dr.rectangle([x0, y0, x0 + 114, y0 + 150], fill=(42, 38, 34, 255), outline=(212, 174, 58, 255), width=3)
            dr.ellipse([x0 + 36, y0 + 22, x0 + 78, y0 + 68], fill=(220, 188, 164, 255))
            dr.polygon([(x0+18, y0+148), (x0+36, y0+80), (x0+78, y0+80), (x0+96, y0+148)], fill=(24, 24, 26, 255))
    save_ss(im, "acacia_composite.png")

    # 7. Heritage Room Chapter Charter & Heraldry Painting
    im = Image.new("RGBA", (1024, 760), (242, 236, 222, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([30, 30, 994, 730], outline=(168, 132, 42, 255), width=10)
    dr.text((512, 130), "ACACIA FRATERNITY", fill=(32, 26, 20, 255), font=fnt(64), anchor="mm")
    dr.text((512, 215), "PURDUE UNIVERSITY CHAPTER CHARTER", fill=(142, 104, 24, 255), font=fnt(34, "sans"), anchor="mm")
    dr.polygon([(512, 275), (370, 520), (654, 520)], fill=(26, 24, 22, 255), outline=(212, 172, 48, 255), width=10)
    dr.text((512, 430), "A", fill=(232, 192, 62, 255), font=fnt(130), anchor="mm")
    dr.text((512, 615), "HUMAN SERVICE • ESTABLISHED 1907", fill=(42, 38, 32, 255), font=fnt(34, "sans"), anchor="mm")
    save_ss(im, "acacia_charter.png")

    # 8. Study Hall Academic Whiteboard
    im = Image.new("RGBA", (1400, 760), (248, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 1384, 744], outline=(150, 154, 160, 255), width=12)
    dr.text((80, 88), "ACACIA CHAPTER STUDY HALL • ACADEMIC SCHEDULE", fill=(28, 28, 32, 255), font=fnt(40, "sans"))
    dr.line([(76, 152), (1320, 152)], fill=(204, 162, 42, 255), width=6)
    for idx, line in enumerate([
        "• Quiet Study Hours: Sunday – Thursday, 7:00 PM – 11:00 PM",
        "• Engineering & CS Peer Tutoring: Heritage & Study Tables",
        "• Calculus III / Thermodynamics Review: Wednesday 8:00 PM",
        "• Chapter Philanthropy — Human Service Week Planning",
        "• Maintain 3.45+ House GPA • Respect Shared Study Space",
    ]):
        dr.text((84, 210 + idx * 96), line, fill=(36, 40, 48, 255), font=fnt(32, "sans"))
    save_ss(im, "acacia_study_board.png")

    # 9. Framed Purdue Bell Tower Fine Art Print + Laptop UI + Vertical Brick ACACIA Lettering + Library Art
    im = Image.new("RGBA", (1024, 760), (244, 239, 228, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 1004, 740], outline=(182, 146, 56, 255), width=6)
    # Atmospheric sunset-blue campus sky gradient
    for y in range(48, 465):
        t = (y - 48) / 417.0
        dr.line([(48, y), (976, y)], fill=(int(96 + 128*t), int(146 + 74*t), int(204 - 24*t), 255))
    dr.rectangle([48, 465, 976, 616], fill=(64, 98, 48, 255))
    # Distant campus oak silhouettes
    for tx, ty, rx, ry in [(170, 460, 110, 72), (310, 472, 95, 58), (735, 468, 115, 68), (875, 456, 105, 76)]:
        dr.ellipse([tx - rx, ty - ry, tx + rx, ty + ry], fill=(42, 72, 34, 255))
    # Stepped limestone base & iconic Purdue red-brick Bell Tower shaft + arched belfry + illuminated clock + spire!
    dr.rectangle([430, 480, 594, 540], fill=(214, 204, 182, 255))
    dr.rectangle([458, 170, 566, 480], fill=(142, 54, 38, 255))
    for bz in (245, 325, 405, 475):
        dr.rectangle([454, bz, 570, bz + 12], fill=(214, 204, 182, 255))
    dr.rectangle([470, 180, 554, 240], fill=(42, 38, 36, 255))  # arched belfry shadow
    dr.rectangle([498, 180, 526, 240], fill=(142, 54, 38, 255))
    dr.ellipse([484, 266, 540, 322], fill=(248, 242, 224, 255), outline=(196, 156, 56, 255), width=6)
    dr.line([(512, 294), (512, 276)], fill=(28, 26, 24, 255), width=4)
    dr.line([(512, 294), (528, 294)], fill=(28, 26, 24, 255), width=4)
    dr.polygon([(448, 170), (576, 170), (512, 74)], fill=(216, 206, 186, 255), outline=(146, 136, 118, 255))
    dr.line([(512, 52), (512, 78)], fill=(208, 172, 62, 255), width=5)
    dr.rectangle([48, 48, 976, 616], outline=(168, 132, 46, 255), width=5)
    dr.text((512, 682), "PURDUE UNIVERSITY • WEST LAFAYETTE", fill=(36, 32, 26, 255), font=fnt(36), anchor="mm")
    save_ss(im, "acacia_purdue_art.png")

    im = Image.new("RGBA", (800, 500), (20, 24, 34, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 800, 62], fill=(32, 30, 26, 255))
    dr.text((24, 31), "PURDUE BRIGHTSPACE  |  ME 200 THERMODYNAMICS", fill=(232, 194, 72, 255), font=fnt(24, "sans"), anchor="lm")
    for k in range(5):
        dr.rectangle([60, 100 + k*72, 740, 150 + k*72], fill=(34, 42, 58, 255), outline=(92, 112, 142, 255), width=3)
    save_ss(im, "acacia_laptop_ui.png")

    # 10. Historic Terry House 1929 Framed Archival Oil Print (clean sv_05_waldron_west_zoom.jpg — ZERO caution tape/signs!)
    im = Image.new("RGBA", (1200, 760), (242, 236, 222, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 1182, 742], outline=(176, 140, 48, 255), width=8)
    src_hero = os.path.join(ROOT, "audit", BID, "second_pass", "sources", "sv_05_waldron_west_zoom.jpg")
    if os.path.exists(src_hero):
        ph = Image.open(src_hero).convert("RGB")
        pw, ph_h = ph.size
        # Crop strictly above lawn yard-sign (y=8%..83%) & frame entire Tudor roof, chimney, porch arch & North turret!
        ph = ph.crop((int(pw * 0.02), int(ph_h * 0.14), int(pw * 0.98), int(ph_h * 0.84)))
        ph = ph.resize((1100, 580), Image.LANCZOS)
        ph = ImageEnhance.Color(ph).enhance(1.18)
        ph = ImageEnhance.Contrast(ph).enhance(1.10)
        im.paste(ph.convert("RGBA"), (50, 48))
    dr.rectangle([50, 48, 1150, 628], outline=(156, 122, 40, 255), width=6)
    dr.text((600, 688), "OLIVER PERKINS TERRY HOUSE  •  608 WALDRON ST.  •  EST. 1929", fill=(38, 32, 24, 255), font=fnt(29), anchor="mm")
    save_ss(im, "acacia_terry_painting.png")

    # 11. Individual White Vertical "A C A C I A" Letters Mounted Directly on Brick (TRANSPARENT background — ZERO red slab!)
    im = Image.new("RGBA", (360, 1600), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i, ch in enumerate("ACACIA"):
        cy = 145 + i * 260
        dr.text((186, cy + 6), ch, fill=(24, 14, 10, 165), font=fnt(196), anchor="mm")
        dr.text((180, cy), ch, fill=(248, 246, 240, 255), font=fnt(196), anchor="mm")
    save_ss(im, "acacia_vert_letters.png")

if __name__ == "__main__":
    make_tudor_brick()
    make_variegated_roof_tile()
    make_stucco_and_stone()
    make_acacia_branding_and_art()
    print(f"Generated {len(os.listdir(TEX_DIR))} Acacia RGBA textures in {TEX_DIR}")
