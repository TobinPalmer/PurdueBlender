import os, math, random
from PIL import Image, ImageDraw, ImageFont

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "biochemistry_building"
TEX_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "textures")
os.makedirs(TEX_DIR, exist_ok=True)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ITAL  = "/usr/share/fonts/truetype/ubuntu/Ubuntu-BI.ttf"
if not os.path.exists(FONT_ITAL): FONT_ITAL = FONT_SERIF

def fnt(sz, kind="serif"):
    p = FONT_SANS if kind == "sans" else (FONT_ITAL if kind == "ital" else FONT_SERIF)
    return ImageFont.truetype(p, sz)

def save_ss(im, name):
    w, h = im.size
    im.resize((w // 2, h // 2), Image.LANCZOS).convert("RGBA").save(os.path.join(TEX_DIR, name))

def make_brick(name, cols, mortar, seed):
    rng = random.Random(seed)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), mortar)
    dr = ImageDraw.Draw(im)
    rows, nc = 22, 8
    rh, cw = H / rows, W / nc
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, nc + 1):
            x0, y0 = int(c * cw + off + 3), int(r * rh + 3)
            x1, y1 = int((c + 1) * cw + off - 3), int((r + 1) * rh - 3)
            bc = rng.choice(cols); j = rng.randint(-10, 10)
            col = tuple(max(0, min(255, v + j)) for v in bc) + (255,)
            dr.rectangle([x0, y0, x1, y1], fill=col)
    save_ss(im, name)

def make_limestone():
    rng = random.Random(238)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (174, 168, 152, 255))
    dr = ImageDraw.Draw(im)
    rows = 8; rh = H / rows
    for r in range(rows):
        x = -(r % 2) * 140
        while x < W:
            bw = rng.randint(240, 360)
            v = rng.randint(196, 214)
            dr.rectangle([x + 3, int(r * rh) + 3, x + bw - 3, int((r + 1) * rh) - 3], fill=(v + 4, v, v - 14, 255))
            x += bw
    save_ss(im, "bchm_limestone.png")

def make_clay_tile():
    rng = random.Random(1938)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (68, 26, 20, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 12
    rh, cw = H / rows, W / cols
    for r in range(rows):
        for c in range(cols):
            j = rng.randint(-9, 9)
            x0, y0 = int(c * cw + 2), int(r * rh + 2)
            x1, y1 = int((c + 1) * cw - 2), int((r + 1) * rh - 2)
            dr.rectangle([x0, y0, x1, y1], fill=(106 + j, 40 + j // 2, 30 + j // 2, 255))
            dr.line([(x0, y1 - 3), (x1, y1 - 3)], fill=(52, 20, 14, 255), width=4)
    save_ss(im, "bchm_clay_tile.png")

def make_verdigris():
    rng = random.Random(1952)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (94, 142, 124, 255))
    dr = ImageDraw.Draw(im)
    for c in range(16):
        x0 = c * 64
        j = rng.randint(-8, 8)
        dr.rectangle([x0 + 4, 0, x0 + 60, H], fill=(96 + j, 146 + j, 126 + j, 255))
        dr.rectangle([x0, 0, x0 + 4, H], fill=(64, 102, 88, 255))
    save_ss(im, "bchm_verdigris.png")

def make_glass_block():
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (168, 174, 172, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            x0, y0 = c * 128 + 6, r * 128 + 6
            dr.rectangle([x0, y0, x0 + 116, y0 + 116], fill=(198, 214, 212, 255), outline=(146, 162, 160, 255), width=6)
            dr.rectangle([x0 + 18, y0 + 18, x0 + 98, y0 + 98], fill=(216, 228, 226, 255))
    save_ss(im, "bchm_glass_block.png")

def make_floors_and_tile():
    # Terrazzo lobby floor
    rng = random.Random(1937)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (222, 218, 206, 255))
    dr = ImageDraw.Draw(im)
    for _ in range(900):
        px, py = rng.randint(0, W - 12), rng.randint(0, H - 12)
        sz = rng.randint(4, 11)
        col = rng.choice([(168, 162, 148, 255), (126, 118, 106, 255), (192, 172, 134, 255), (240, 238, 232, 255)])
        dr.ellipse([px, py, px + sz, py + sz], fill=col)
    for k in range(0, W, 256):
        dr.line([(k, 0), (k, H)], fill=(176, 148, 86, 255), width=4)
        dr.line([(0, k), (W, k)], fill=(176, 148, 86, 255), width=4)
    save_ss(im, "bchm_terrazzo.png")

    # Seamless lab & restroom ceramic floor tile with crisp grout lines
    im = Image.new("RGBA", (W, H), (168, 172, 176, 255))
    dr = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            j = ((r * 5 + c * 11) % 7) - 3
            dr.rectangle([c * 128 + 4, r * 128 + 4, (c + 1) * 128 - 4, (r + 1) * 128 - 4], fill=(214 + j, 218 + j, 220 + j, 255))
    save_ss(im, "bchm_lab_floor.png")

    # Warm oak plank
    im = Image.new("RGBA", (W, H), (54, 40, 28, 255))
    dr = ImageDraw.Draw(im)
    for r in range(12):
        x = -rng.randint(0, 240); y0, y1 = int(r * H / 12), int((r + 1) * H / 12)
        while x < W:
            pw = rng.randint(280, 440); dv = rng.randint(-12, 12)
            dr.rectangle([x + 2, y0 + 2, x + pw - 2, y1 - 2], fill=(162 + dv, 122 + dv, 80 + dv, 255))
            x += pw
    save_ss(im, "bchm_oak_plank.png")

    # White subway tile
    im = Image.new("RGBA", (W, H), (186, 188, 188, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8; rh, cw = H / rows, W / cols
    for r in range(rows):
        off = (r % 2) * (cw * 0.5)
        for c in range(-1, cols + 1):
            dr.rectangle([int(c*cw+off+3), int(r*rh+3), int((c+1)*cw+off-3), int((r+1)*rh-3)], fill=(242, 243, 240, 255))
    save_ss(im, "bchm_subway_tile.png")

def make_signage_and_art():
    # 1. Historic South Portico Engraved Limestone Frieze (exact 14:1 aspect matching 8.2m x 0.56m panel!)
    im = Image.new("RGBA", (2800, 200), (206, 198, 178, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, 2790, 190], outline=(154, 146, 128, 255), width=8)
    dr.text((1400, 100), "AGRICULTURAL  CHEMISTRY", fill=(64, 60, 52, 255), font=fnt(98), anchor="mm")
    save_ss(im, "bchm_sign_south.png")

    # 2. East S. University Limestone Entablature (exact 14:1 aspect!)
    im = Image.new("RGBA", (2800, 200), (206, 198, 178, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([10, 10, 2790, 190], outline=(154, 146, 128, 255), width=8)
    dr.text((1400, 100), "BIOCHEMISTRY  BUILDING", fill=(64, 60, 52, 255), font=fnt(98), anchor="mm")
    save_ss(im, "bchm_sign_east.png")

    # 3. Carved Art Deco / Classical Limestone Spandrel Relief Panel (sv_02_zoom & sv_05_zoom!)
    im = Image.new("RGBA", (600, 480), (204, 196, 176, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 582, 462], outline=(146, 138, 120, 255), width=12)
    dr.rectangle([42, 42, 558, 438], outline=(168, 160, 142, 255), width=6)
    # Stylized wheat sheaf & classical chemistry flask medallion relief
    dr.ellipse([190, 90, 410, 390], outline=(138, 130, 112, 255), width=10)
    dr.polygon([(300, 125), (245, 345), (355, 345)], fill=(184, 176, 156, 255), outline=(126, 118, 102, 255), width=8)
    for k in range(-3, 4):
        dr.line([(300 + k*34, 60), (300 + k*34, 420)], fill=(162, 154, 136, 255), width=4)
    save_ss(im, "bchm_spandrel_relief.png")

    # 4. Bronze & Gold Lobby Heritage Plaque
    im = Image.new("RGBA", (1400, 760), (34, 30, 26, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, 1376, 736], outline=(212, 174, 72, 255), width=14)
    dr.rectangle([50, 50, 1350, 710], outline=(172, 138, 56, 255), width=4)
    dr.text((700, 155), "PURDUE UNIVERSITY", fill=(224, 186, 78, 255), font=fnt(78), anchor="mm")
    dr.text((700, 265), "DEPARTMENT OF BIOCHEMISTRY", fill=(244, 240, 228, 255), font=fnt(64, "sans"), anchor="mm")
    dr.line([(160, 340), (1240, 340)], fill=(212, 174, 72, 255), width=5)
    dr.text((700, 435), "175 S. UNIVERSITY STREET • ESTABLISHED 1937", fill=(222, 184, 78, 255), font=fnt(40, "sans"), anchor="mm")
    dr.text((700, 540), "ORIGINALLY AGRICULTURAL CHEMISTRY BUILDING", fill=(214, 210, 198, 255), font=fnt(36, "sans"), anchor="mm")
    dr.text((700, 625), "COLLEGE OF AGRICULTURE • LIFE SCIENCES RESEARCH", fill=(196, 192, 180, 255), font=fnt(32, "sans"), anchor="mm")
    save_ss(im, "bchm_lobby_plaque.png")

    # 5. Lecture Auditorium Projection Screen (Enzyme Kinetics & Protein Folding!)
    im = Image.new("RGBA", (1600, 900), (18, 24, 34, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 1600, 128], fill=(20, 20, 24, 255))
    dr.line([(0, 128), (1600, 128)], fill=(214, 176, 68, 255), width=6)
    dr.text((64, 64), "BCHM 561  |  ENZYME KINETICS & STRUCTURAL BIOCHEMISTRY", fill=(228, 190, 74, 255), font=fnt(42, "sans"), anchor="lm")
    # Michaelis-Menten curve plot (left)
    dr.rectangle([80, 190, 780, 790], fill=(26, 34, 48, 255), outline=(120, 138, 168, 255), width=4)
    dr.line([(160, 720), (720, 720)], fill=(220, 224, 232, 255), width=5)
    dr.line([(160, 720), (160, 250)], fill=(220, 224, 232, 255), width=5)
    dr.line([(160, 320), (720, 320)], fill=(214, 176, 68, 255), width=3)
    pts = [(160 + i * 28, int(720 - 380 * (i / (i + 3.5)))) for i in range(21)]
    dr.line(pts, fill=(84, 196, 242, 255), width=9)
    dr.text((440, 225), "Michaelis-Menten Saturation  v = Vmax[S]/(Km+[S])", fill=(238, 242, 248, 255), font=fnt(24, "sans"), anchor="mm")
    # Stylized Double Helix & Active Site (right)
    dr.rectangle([840, 190, 1520, 790], fill=(26, 34, 48, 255), outline=(120, 138, 168, 255), width=4)
    for k in range(24):
        y = 260 + k * 20
        x1 = int(1180 + 160 * math.sin(k * 0.45)); x2 = int(1180 - 160 * math.sin(k * 0.45))
        dr.line([(x1, y), (x2, y)], fill=(196, 166, 72, 255), width=4)
        dr.ellipse([x1-10, y-10, x1+10, y+10], fill=(74, 176, 238, 255))
        dr.ellipse([x2-10, y-10, x2+10, y+10], fill=(224, 96, 84, 255))
    dr.text((1180, 225), "DNA / RNA Helix & Allosteric Binding Domain", fill=(238, 242, 248, 255), font=fnt(24, "sans"), anchor="mm")
    save_ss(im, "bchm_lecture_screen.png")

    # 6. Wet Lab Research Whiteboard
    im = Image.new("RGBA", (1400, 760), (246, 248, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 1386, 746], outline=(156, 164, 172, 255), width=12)
    dr.text((80, 88), "BCHM 218 MOLECULAR BIOCHEMISTRY LAB", fill=(24, 58, 122, 255), font=fnt(44, "sans"))
    dr.line([(76, 154), (1320, 154)], fill=(208, 168, 48, 255), width=5)
    for idx, line in enumerate([
        "1. Protein Expression: E. coli BL21(DE3) IPTG Induction @ 37°C",
        "2. Ni-NTA Affinity Chromatography: 250 mM Imidazole Elution",
        "3. SDS-PAGE Gel Verification: 42 kDa Target Band",
        "4. Store Purified Aliquots in 4°C Cold Room / -80°C Freezer",
        "SAFETY: Lab Coats, Goggles & Nitrile Gloves Required at All Benches",
    ]):
        col = (176, 36, 36, 255) if idx == 4 else (32, 38, 48, 255)
        dr.text((84, 210 + idx * 96), line, fill=col, font=fnt(34, "sans"))
    save_ss(im, "bchm_lab_whiteboard.png")

    # 7. Laboratory Safety & NFPA Poster
    im = Image.new("RGBA", (800, 1000), (248, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 800, 170], fill=(184, 34, 34, 255))
    dr.text((400, 85), "LABORATORY SAFETY", fill=(252, 252, 250, 255), font=fnt(64, "sans"), anchor="mm")
    # NFPA 704 Diamond
    cx, cy, s = 400, 440, 125
    dr.polygon([(cx, cy-2*s), (cx+s, cy-s), (cx, cy), (cx-s, cy-s)], fill=(214, 38, 38, 255), outline=(20,20,20,255), width=5)
    dr.polygon([(cx-s, cy-s), (cx, cy), (cx-s, cy+s), (cx-2*s, cy)], fill=(34, 96, 206, 255), outline=(20,20,20,255), width=5)
    dr.polygon([(cx+s, cy-s), (cx+2*s, cy), (cx+s, cy+s), (cx, cy)], fill=(238, 204, 42, 255), outline=(20,20,20,255), width=5)
    dr.polygon([(cx, cy), (cx+s, cy+s), (cx, cy+2*s), (cx-s, cy+s)], fill=(246, 246, 246, 255), outline=(20,20,20,255), width=5)
    dr.text((cx, cy-s), "2", fill=(255,255,255,255), font=fnt(76, "sans"), anchor="mm")
    dr.text((cx-s, cy), "2", fill=(255,255,255,255), font=fnt(76, "sans"), anchor="mm")
    dr.text((cx+s, cy), "1", fill=(20,20,20,255), font=fnt(76, "sans"), anchor="mm")
    dr.text((400, 770), "EYE PROTECTION & LAB COAT", fill=(28, 32, 40, 255), font=fnt(40, "sans"), anchor="mm")
    dr.text((400, 845), "PURDUE REM • BCHM SAFETY", fill=(168, 128, 28, 255), font=fnt(36, "sans"), anchor="mm")
    save_ss(im, "bchm_safety_poster.png")

    # 8. Mass-Spec / Chromatography Live Telemetry Screen
    im = Image.new("RGBA", (1200, 720), (14, 22, 32, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 1200, 82], fill=(22, 48, 86, 255))
    dr.text((36, 41), "ORBITRAP LC-MS/MS PROTEOMICS SPECTRUM  |  BCHM CORE", fill=(232, 194, 72, 255), font=fnt(30, "sans"), anchor="lm")
    dr.line([(90, 620), (1140, 620)], fill=(180, 194, 212, 255), width=4)
    dr.line([(90, 620), (90, 130)], fill=(180, 194, 212, 255), width=4)
    peaks = [(180, 140), (260, 290), (340, 440), (430, 180), (540, 465), (620, 230), (740, 390), (860, 270), (980, 190)]
    for px, ph in peaks:
        dr.rectangle([px - 5, 620 - ph, px + 5, 620], fill=(72, 214, 168, 255))
    save_ss(im, "bchm_ms_screen.png")

    # 9. Purdue Ag Mall & Bell Tower Framed Print + Faculty Composite + Laptop UI + 4°C Cold Room Sign
    im = Image.new("RGBA", (1024, 760), (242, 238, 230, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, 982, 610], fill=(154, 192, 226, 255))
    dr.rectangle([42, 440, 982, 610], fill=(82, 126, 62, 255))
    dr.rectangle([466, 138, 558, 520], fill=(156, 70, 48, 255))
    dr.polygon([(452, 138), (572, 138), (512, 72)], fill=(198, 186, 160, 255))
    dr.ellipse([488, 196, 536, 244], fill=(242, 238, 230, 255), outline=(44, 42, 40, 255), width=4)
    dr.text((512, 686), "PURDUE UNIVERSITY • AGRICULTURAL MALL", fill=(34, 34, 38, 255), font=fnt(38, "sans"), anchor="mm")
    save_ss(im, "bchm_purdue_art.png")

    im = Image.new("RGBA", (1400, 900), (22, 30, 44, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 1380, 880], outline=(216, 178, 62, 255), width=12)
    dr.text((700, 88), "PURDUE BIOCHEMISTRY • FACULTY & GRADUATE SCHOLARS", fill=(228, 190, 72, 255), font=fnt(30, "sans"), anchor="mm")
    for r in range(3):
        for c in range(8):
            x0, y0 = 110 + c * 150, 170 + r * 220
            dr.rectangle([x0, y0, x0 + 114, y0 + 150], fill=(42, 54, 78, 255), outline=(216, 178, 62, 255), width=3)
            dr.ellipse([x0 + 36, y0 + 22, x0 + 78, y0 + 68], fill=(220, 188, 164, 255))
            dr.polygon([(x0+18, y0+148), (x0+36, y0+80), (x0+78, y0+80), (x0+96, y0+148)], fill=(26, 32, 44, 255))
    save_ss(im, "bchm_composite.png")

    im = Image.new("RGBA", (800, 500), (20, 26, 38, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 800, 62], fill=(28, 42, 72, 255))
    dr.text((24, 31), "PyMOL 3.0  |  ALPHA-HELIX KINASE STRUCTURE", fill=(232, 194, 72, 255), font=fnt(24, "sans"), anchor="lm")
    for k in range(16):
        cx = 160 + k * 32; cy = int(280 + 90 * math.sin(k * 0.7))
        dr.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(64, 186, 232, 255) if k % 2 == 0 else (232, 168, 56, 255))
    save_ss(im, "bchm_laptop_ui.png")

    im = Image.new("RGBA", (800, 360), (24, 62, 128, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 786, 346], outline=(244, 246, 248, 255), width=10)
    dr.text((400, 125), "4°C COLD ROOM", fill=(250, 250, 252, 255), font=fnt(78, "sans"), anchor="mm")
    dr.text((400, 248), "BIOLOGICAL SAMPLES • KEEP DOOR CLOSED", fill=(232, 198, 72, 255), font=fnt(30, "sans"), anchor="mm")
    save_ss(im, "bchm_coldroom_sign.png")

if __name__ == "__main__":
    make_brick("bchm_brick_red.png", [(108, 44, 32), (96, 38, 28), (118, 50, 36), (86, 34, 24)], (142, 136, 126, 255), 1938)
    make_brick("bchm_brick_1981.png", [(118, 52, 36), (110, 46, 32), (126, 58, 40)], (128, 122, 114, 255), 1981)
    make_limestone()
    make_clay_tile()
    make_verdigris()
    make_glass_block()
    make_floors_and_tile()
    make_signage_and_art()
    print(f"Generated {len(os.listdir(TEX_DIR))} BCHM RGBA textures in {TEX_DIR}")
