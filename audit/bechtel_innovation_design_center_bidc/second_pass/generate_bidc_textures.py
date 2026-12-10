"""Generate 16 crisp 2x-supersampled TrueType RGBA textures for Rank 84: Bechtel Innovation Design Center (BIDC)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

OUT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/bechtel_innovation_design_center_bidc/second_pass/textures"
os.makedirs(OUT, exist_ok=True)

F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG  = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SER  = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def fnt(p, sz): return ImageFont.truetype(p, sz)

def save_2x(im, name):
    out = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    out.save(os.path.join(OUT, name))
    print(f"Saved {name} ({out.width}x{out.height})")

# 1. Transparent-alpha brushed-silver canopy letters: "BECHTEL INNOVATION DESIGN CENTER" (sv_01, sv_02!)
def make_canopy_sign():
    W, H = 2800, 260
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    txt = "BECHTEL  INNOVATION  DESIGN  CENTER"
    d.text((W//2 + 3, H//2 + 4), txt, fill=(20, 24, 28, 180), font=fnt(F_REG, 108), anchor="mm")
    d.text((W//2, H//2), txt, fill=(232, 236, 240, 255), font=fnt(F_REG, 108), anchor="mm")
    save_2x(im, "tex_bidc_canopy_sign.png")

# 2. SW Vestibule glass graphic: "THIS IS A BOILER MAKER SPACE" (sv_02!)
def make_vestibule_vinyl():
    W, H = 640, 960
    im = Image.new("RGBA", (W, H), (26, 30, 34, 242))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(206, 184, 136, 255), width=8)
    d.text((W//2, 165), "THIS IS A", fill=(206, 184, 136, 255), font=fnt(F_SANS, 62), anchor="mm")
    d.text((W//2, 325), "BOILER", fill=(246, 248, 250, 255), font=fnt(F_SANS, 128), anchor="mm")
    d.text((W//2, 485), "MAKER", fill=(246, 248, 250, 255), font=fnt(F_SANS, 128), anchor="mm")
    d.text((W//2, 645), "SPACE", fill=(0, 168, 198, 255), font=fnt(F_SANS, 128), anchor="mm")
    d.line((100, 745, W-100, 745), fill=(206, 184, 136, 255), width=6)
    d.text((W//2, 825), "PURDUE UNIVERSITY • BIDC", fill=(215, 220, 225, 255), font=fnt(F_SANS, 34), anchor="mm")
    save_2x(im, "tex_bidc_vestibule_vinyl.png")

# 3. Seamless signature speckled charcoal geometric makerspace carpet (shive_n17/20/22/29!)
def make_carpet():
    W, H = 1024, 1024
    rng = random.Random(84)
    im = Image.new("RGBA", (W, H), (62, 66, 72, 255))
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rng.randrange(W), rng.randrange(H)
        w, h = rng.randrange(14, 70), rng.randrange(3, 9)
        c = rng.choice([(54, 58, 64), (72, 76, 82), (48, 52, 58), (82, 86, 92)])
        d.rectangle((x, y, x+w, y+h), fill=(*c, 255))
    # Subtle colorful geometric accent threads (magenta, lime, turquoise, orange — exact shive_n20/29!)
    acc = [(196, 42, 114), (138, 186, 52), (34, 168, 192), (218, 122, 42), (168, 174, 182)]
    for _ in range(160):
        x0, y0 = rng.randrange(W), rng.randrange(H)
        ang = rng.choice([0, 30, 60, 90, 120, 150]) * math.pi / 180.0
        ln = rng.randrange(28, 110)
        c = rng.choice(acc)
        d.line((x0, y0, int(x0 + ln*math.cos(ang)), int(y0 + ln*math.sin(ang))), fill=(*c, 195), width=3)
    save_2x(im, "tex_bidc_carpet.png")

# 4. HAAS / Gene Haas Manufacturing Lab badge & wall header (shive_n33!)
def make_haas_logo():
    W, H = 1280, 460
    im = Image.new("RGBA", (W, H), (242, 244, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(196, 30, 42, 255), width=12)
    d.rectangle((48, 48, 340, 240), fill=(196, 30, 42, 255))
    d.text((194, 144), "HAAS", fill=(255, 255, 255, 255), font=fnt(F_SANS, 82), anchor="mm")
    d.text((800, 118), "GENE HAAS", fill=(24, 28, 34, 255), font=fnt(F_SANS, 74), anchor="mm")
    d.text((800, 206), "MANUFACTURING LAB", fill=(48, 56, 66, 255), font=fnt(F_SANS, 52), anchor="mm")
    d.rectangle((48, 280, W-48, 412), fill=(26, 32, 38, 255))
    d.text((W//2, 346), "CNC MILLING  •  LATHES  •  WATERJET  •  WOOD & COMPOSITES  •  ROOM 103",
           fill=(230, 236, 240, 255), font=fnt(F_SANS, 23), anchor="mm")
    save_2x(im, "tex_bidc_haas_logo.png")

# 5. Haas CNC Control Simulator front panel & screen (shive_n20!)
def make_haas_sim():
    W, H = 640, 860
    im = Image.new("RGBA", (W, H), (206, 210, 214, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W-20, H-20), outline=(92, 98, 106, 255), width=8)
    d.rectangle((56, 56, W-56, 400), fill=(24, 72, 134, 255), outline=(42, 46, 52, 255), width=10)
    d.text((W//2, 108), "HAAS NGC SIMULATOR", fill=(255, 255, 255, 255), font=fnt(F_SANS, 34), anchor="mm")
    for k, ln in enumerate(["X  +12.4500 in", "Y   -4.8250 in", "Z   +2.1000 in", "SPINDLE: 4500 RPM", "FEED: 32.0 IPM"]):
        d.text((92, 165 + k*42), ln, fill=(178, 236, 255, 255), font=fnt(F_SANS, 28), anchor="lm")
    # Red E-stop button + jog dial + keypad grid
    d.ellipse((78, 448, 178, 548), fill=(214, 34, 34, 255), outline=(238, 204, 38, 255), width=10)
    d.ellipse((86, 588, 176, 678), fill=(52, 56, 62, 255), outline=(145, 150, 158, 255), width=8)
    for r in range(6):
        for c in range(5):
            kx, ky = 225 + c*74, 445 + r*60
            col = (48, 146, 68) if (r==0 and c==0) else ((198, 42, 42) if (r==0 and c==1) else (76, 82, 90))
            d.rounded_rectangle((kx, ky, kx+60, ky+46), radius=6, fill=(*col, 255))
    save_2x(im, "tex_bidc_haas_sim.png")

# 6. Fusion 360 / CAD 3D Modeling Workstation Display (shive_n20, shive_n22!)
def make_cad_screen():
    W, H = 1280, 760
    im = Image.new("RGBA", (W, H), (30, 36, 44, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 68), fill=(18, 22, 28, 255))
    d.text((34, 34), "BECHTEL DESIGN STUDIO  •  CAD / CAM ASSEMBLY WORKSPACE", fill=(206, 184, 136, 255), font=fnt(F_SANS, 28), anchor="lm")
    d.rectangle((22, 86, 270, H-24), fill=(40, 46, 54, 255))
    for i, it in enumerate(["+ Chassis Frame", "+ Gearbox Mount", "+ CNC Toolpath", "+ Stress FEA", "+ 3D Print Mesh", "+ BOM Schedule"]):
        d.text((42, 135 + i*58), it, fill=(210, 220, 230, 255), font=fnt(F_REG, 24), anchor="lm")
    # Isometric wireframe + shaded robotic arm / gearbox prototype in viewport!
    d.rectangle((290, 86, W-24, H-24), fill=(46, 54, 66, 255), outline=(72, 84, 98, 255), width=4)
    for gx in range(340, W-40, 80):
        d.line((gx, 110, gx, H-40), fill=(58, 68, 82, 255), width=2)
    for gy in range(130, H-40, 70):
        d.line((310, gy, W-40, gy), fill=(58, 68, 82, 255), width=2)
    cx, cy = 770, 420
    d.ellipse((cx-190, cy-190, cx+190, cy+190), outline=(0, 188, 222, 255), width=12)
    d.ellipse((cx-115, cy-115, cx+115, cy+115), fill=(206, 184, 136, 220), outline=(255, 255, 255, 255), width=6)
    d.ellipse((cx-46, cy-46, cx+46, cy+46), fill=(46, 54, 66, 255), outline=(0, 188, 222, 255), width=6)
    for k in range(8):
        a = k * math.pi / 4.0
        d.line((cx + 115*math.cos(a), cy + 115*math.sin(a), cx + 215*math.cos(a), cy + 215*math.sin(a)), fill=(0, 188, 222, 255), width=14)
    save_2x(im, "tex_bidc_cad_screen.png")

# 7. Shop Safety & PPE Check-In Digital Board behind Room 103A Desk (shive_n33!)
def make_safety_board():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (14, 48, 66, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 115), fill=(0, 146, 178, 255))
    d.text((W//2, 58), "BIDC OPERATIONS  •  SHOP SAFETY & CHECK-IN", fill=(255, 255, 255, 255), font=fnt(F_SANS, 44), anchor="mm")
    rules = [
        ("SAFETY GLASSES", "ANSI Z87.1 required across all 103 Manufacturing zones", (238, 186, 46)),
        ("CLOSED-TOE SHOES", "Mandatory for CNC, Woodshop, Hot Work & Assembly", (132, 198, 72)),
        ("BADGE & TRAINING", "Scan Purdue ID at desk for machine unlock authorization", (0, 186, 218)),
        ("PEER MENTORS ON DUTY", "Ask teal-vest TA mentors for setup & toolpath checks", (218, 74, 138)),
    ]
    for i, (hd, bd, col) in enumerate(rules):
        y0 = 152 + i * 134
        d.rounded_rectangle((46, y0, W-46, y0+108), radius=14, fill=(22, 66, 88, 255), outline=col, width=6)
        d.text((84, y0+36), hd, fill=col, font=fnt(F_SANS, 34), anchor="lm")
        d.text((84, y0+78), bd, fill=(236, 242, 246, 255), font=fnt(F_REG, 28), anchor="lm")
    save_2x(im, "tex_bidc_safety_board.png")

# 8. Room 229 3D Printing & Rapid Prototyping Live Queue Board
def make_3dprint_board():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (24, 28, 34, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 110), fill=(196, 46, 116, 255))
    d.text((W//2, 55), "ROOM 229  •  3D PRINTING & RAPID PROTOTYPING", fill=(255, 255, 255, 255), font=fnt(F_SANS, 42), anchor="mm")
    rows = [
        ("BAMBU X1E #01-06", "PLA / PETG / CF-NYLON", "PRINTING  78%", (118, 206, 78)),
        ("STRATASYS F370", "ABS-M30 ENGINEERING", "PRINTING  44%", (0, 188, 224)),
        ("FORMLABS SLA #01-03", "TOUGH 2000 RESIN", "CURING    92%", (242, 186, 52)),
        ("EPILOG LASER #01-02", "ACRYLIC & BIRCH PLY", "AVAILABLE", (134, 214, 168)),
    ]
    for i, (m, mat, st, c) in enumerate(rows):
        y0 = 148 + i * 134
        d.rounded_rectangle((46, y0, W-46, y0+106), radius=12, fill=(38, 44, 52, 255), outline=(76, 84, 96, 255), width=4)
        d.text((80, y0+53), m, fill=(246, 248, 250, 255), font=fnt(F_SANS, 34), anchor="lm")
        d.text((545, y0+53), mat, fill=(185, 195, 205, 255), font=fnt(F_REG, 30), anchor="lm")
        d.text((W-82, y0+53), st, fill=c, font=fnt(F_SANS, 32), anchor="rm")
    save_2x(im, "tex_bidc_3dprint_board.png")

# 9. Room 103B Hot Work & Welding Bay Safety Sign
def make_hotwork_sign():
    W, H = 1040, 480
    im = Image.new("RGBA", (W, H), (242, 202, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(22, 22, 24, 255), width=16)
    d.rectangle((42, 42, W-42, 172), fill=(22, 22, 24, 255))
    d.text((W//2, 107), "CAUTION  •  ROOM 103B HOT WORK", fill=(248, 210, 48, 255), font=fnt(F_SANS, 46), anchor="mm")
    d.text((W//2, 268), "MIG / TIG WELDING  •  PLASMA CUTTING", fill=(22, 22, 24, 255), font=fnt(F_SANS, 40), anchor="mm")
    d.text((W//2, 368), "WELDING HELMET, GLOVES & FUME EXTRACTOR REQUIRED", fill=(42, 42, 46, 255), font=fnt(F_SANS, 29), anchor="mm")
    save_2x(im, "tex_bidc_hotwork_sign.png")

# 10. Room 221 Boiler Maker Cafe Menu Board
def make_cafe_menu():
    W, H = 1040, 620
    im = Image.new("RGBA", (W, H), (34, 38, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(206, 184, 136, 255), width=10)
    d.text((W//2, 92), "ROOM 221  •  DESIGN STUDIO CAFE", fill=(206, 184, 136, 255), font=fnt(F_SANS, 46), anchor="mm")
    d.line((80, 146, W-80, 146), fill=(0, 168, 198, 255), width=6)
    items = [("BOILERMAKER ESPRESSO", "FRESH BREWED"), ("COLD BREW & MATCHA LATTE", "ON TAP"),
             ("FRESH FRUIT, MUFFINS & SNACKS", "DAILY"), ("REUSABLE MUGS ENCOURAGED", "SUSTAINABLE")]
    for i, (a, b) in enumerate(items):
        y = 225 + i * 94
        d.text((88, y), a, fill=(244, 246, 248, 255), font=fnt(F_SANS, 32), anchor="lm")
        d.text((W-88, y), b, fill=(138, 206, 84, 255), font=fnt(F_SANS, 30), anchor="rm")
    save_2x(im, "tex_bidc_cafe_menu.png")

# 11. Room 122 Conference Presentation Display
def make_conf_screen():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 125), fill=(26, 30, 36, 255))
    d.text((54, 62), "PURDUE UNIVERSITY  •  SENIOR CAPSTONE DESIGN REVIEW", fill=(206, 184, 136, 255), font=fnt(F_SANS, 36), anchor="lm")
    d.text((640, 228), "BECHTEL INNOVATION DESIGN CENTER", fill=(26, 34, 42, 255), font=fnt(F_SANS, 54), anchor="mm")
    d.text((640, 305), "PROTOTYPE VALIDATION  •  DFM & CNC SCHEDULE  •  ROOM 122", fill=(0, 136, 168, 255), font=fnt(F_SANS, 30), anchor="mm")
    bars = [("CAD FREEZE", 0.96, (0, 158, 188)), ("CNC PARTS", 0.82, (132, 182, 56)), ("3D PRINTS", 0.90, (196, 46, 116)), ("TEST RIG", 0.74, (218, 148, 42))]
    for i, (lbl, frac, col) in enumerate(bars):
        y = 405 + i * 70
        d.text((90, y), lbl, fill=(44, 50, 58, 255), font=fnt(F_SANS, 28), anchor="lm")
        d.rounded_rectangle((340, y-22, 1180, y+22), radius=10, fill=(224, 228, 234, 255))
        d.rounded_rectangle((340, y-22, int(340 + 840*frac), y+22), radius=10, fill=col)
    save_2x(im, "tex_bidc_conf_screen.png")

# 12. Room 222 Operations & Peer Mentor Office Plaque
def make_ops_sign():
    W, H = 1120, 520
    im = Image.new("RGBA", (W, H), (246, 248, 249, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W-20, H-20), outline=(26, 34, 42, 255), width=12)
    d.rectangle((40, 40, W-40, 168), fill=(0, 136, 166, 255))
    d.text((W//2, 104), "ROOM 222  •  OPERATIONS OFFICE", fill=(255, 255, 255, 255), font=fnt(F_SANS, 48), anchor="mm")
    d.text((W//2, 278), "PROJECT SPONSORSHIP  •  STAFF & MENTORS", fill=(32, 38, 44, 255), font=fnt(F_SANS, 38), anchor="mm")
    d.text((W//2, 392), "BECHTEL INNOVATION DESIGN CENTER  •  1090 W. THIRD ST", fill=(116, 124, 132, 255), font=fnt(F_REG, 30), anchor="mm")
    save_2x(im, "tex_bidc_ops_sign.png")

# 13-15. Three 100% UNIQUE Makerspace & Engineering Showcase Posters
def make_poster1():
    W, H = 960, 1200
    im = Image.new("RGBA", (W, H), (24, 30, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((28, 28, W-28, H-28), outline=(206, 184, 136, 255), width=12)
    d.text((W//2, 145), "DESIGN • PROTOTYPE • BUILD", fill=(206, 184, 136, 255), font=fnt(F_SANS, 48), anchor="mm")
    # Stylized geometric gear + blueprint arcs
    cx, cy = W//2, 570
    for r, col in [(260, (0, 166, 198)), (195, (196, 46, 116)), (125, (138, 192, 56))]:
        d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=col, width=22)
    d.polygon([(cx-90, cy+45), (cx, cy-110), (cx+90, cy+45)], fill=(206, 184, 136, 255))
    d.text((W//2, 985), "BECHTEL INNOVATION DESIGN CENTER", fill=(246, 248, 250, 255), font=fnt(F_SANS, 38), anchor="mm")
    d.text((W//2, 1060), "PURDUE UNIVERSITY  •  EST. 2017", fill=(162, 174, 186, 255), font=fnt(F_REG, 32), anchor="mm")
    save_2x(im, "tex_bidc_gallery_poster1.png")

def make_poster2():
    W, H = 1200, 840
    im = Image.new("RGBA", (W, H), (242, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(0, 138, 172, 255), width=14)
    d.rectangle((44, 44, W-44, 168), fill=(0, 138, 172, 255))
    d.text((W//2, 106), "BOILERMAKER ROBOTICS & AERO PROTOTYPING", fill=(255, 255, 255, 255), font=fnt(F_SANS, 42), anchor="mm")
    # Stylized autonomous quadcopter wireframe
    cx, cy = W//2, 460
    d.line((cx-240, cy-120, cx+240, cy+120), fill=(36, 42, 50, 255), width=18)
    d.line((cx-240, cy+120, cx+240, cy-120), fill=(36, 42, 50, 255), width=18)
    for rx, ry in [(cx-240, cy-120), (cx+240, cy-120), (cx-240, cy+120), (cx+240, cy+120)]:
        d.ellipse((rx-88, ry-88, rx+88, ry+88), outline=(196, 46, 116, 255), width=10)
        d.ellipse((rx-22, ry-22, rx+22, ry+22), fill=(206, 184, 136, 255))
    d.rounded_rectangle((cx-82, cy-52, cx+82, cy+52), radius=18, fill=(28, 34, 42, 255), outline=(206, 184, 136, 255), width=6)
    d.text((W//2, 745), "AUTONOMOUS UAVS  •  CARBON COMPOSITES  •  CNC AVIONICS", fill=(54, 62, 70, 255), font=fnt(F_SANS, 30), anchor="mm")
    save_2x(im, "tex_bidc_gallery_poster2.png")

def make_poster3():
    W, H = 1200, 840
    im = Image.new("RGBA", (W, H), (28, 32, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(206, 184, 136, 255), width=14)
    d.text((W//2, 108), "PURDUE ELECTRIC FORMULA & SOLAR RACING", fill=(206, 184, 136, 255), font=fnt(F_SANS, 44), anchor="mm")
    # Sleek gold-and-black Formula SAE racecar silhouette
    d.polygon([(170, 520), (260, 420), (540, 360), (880, 390), (1030, 470), (1030, 540), (170, 540)], fill=(206, 184, 136, 255))
    d.polygon([(470, 370), (620, 300), (740, 370)], fill=(0, 166, 198, 255))
    for wx in (310, 890):
        d.ellipse((wx-84, 465, wx+84, 633), fill=(18, 20, 24, 255), outline=(228, 232, 236, 255), width=14)
        d.ellipse((wx-36, 513, wx+36, 585), fill=(206, 184, 136, 255))
    d.text((W//2, 742), "ROOM 137 MULTIPURPOSE HIGH-BAY  •  STUDENT VEHICLE FABRICATION", fill=(224, 228, 234, 255), font=fnt(F_SANS, 28), anchor="mm")
    save_2x(im, "tex_bidc_gallery_poster3.png")

# 16. SE Emergency Blue-Light Pole Vertical Text (sv_06!)
def make_emergency():
    W, H = 220, 960
    im = Image.new("RGBA", (W, H), (20, 22, 26, 255))
    d = ImageDraw.Draw(im)
    for i, ch in enumerate("EMERGENCY"):
        d.text((W//2, 95 + i*94), ch, fill=(248, 250, 252, 255), font=fnt(F_SANS, 82), anchor="mm")
    save_2x(im, "tex_bidc_emergency.png")

if __name__ == "__main__":
    make_canopy_sign()
    make_vestibule_vinyl()
    make_carpet()
    make_haas_logo()
    make_haas_sim()
    make_cad_screen()
    make_safety_board()
    make_3dprint_board()
    make_hotwork_sign()
    make_cafe_menu()
    make_conf_screen()
    make_ops_sign()
    make_poster1()
    make_poster2()
    make_poster3()
    make_emergency()
    print("ALL 16 BIDC TEXTURES GENERATED!")
