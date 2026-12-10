"""Generate 18 crisp 2x-supersampled TrueType RGBA textures for Rank 94: Honors College and Residences South (HCRS)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

OUT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_honors_college_and_residences_south_c663781/second_pass/textures"
os.makedirs(OUT, exist_ok=True)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG  = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SER  = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def fnt(p, sz): return ImageFont.truetype(p, sz)

def save_2x(im, name):
    out = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    out.save(os.path.join(OUT, name))
    print(f"Saved {name} ({out.width}x{out.height})")

# 1. Official SE Corner Monument Sign: "JOHN MARTINSON / HONORS COLLEGE / AND RESIDENCES" (sv_03, sv_07!)
def make_monument_sign():
    W, H = 1200, 720
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W-24, H-24), outline=(206, 184, 136, 255), width=12)
    d.rectangle((48, 48, W-48, 128), fill=(206, 184, 136, 255))
    d.text((W//2, 88), "PURDUE UNIVERSITY", fill=(22, 24, 28, 255), font=fnt(F_SER, 46), anchor="mm")
    d.text((W//2, 255), "JOHN MARTINSON", fill=(206, 184, 136, 255), font=fnt(F_SER, 78), anchor="mm")
    d.text((W//2, 395), "HONORS COLLEGE", fill=(246, 246, 244, 255), font=fnt(F_SER, 82), anchor="mm")
    d.text((W//2, 520), "AND RESIDENCES", fill=(246, 246, 244, 255), font=fnt(F_SER, 74), anchor="mm")
    d.line((180, 595, W-180, 595), fill=(206, 184, 136, 255), width=5)
    d.text((W//2, 642), "SOUTH TOWER  •  1101 THIRD STREET", fill=(206, 184, 136, 255), font=fnt(F_BOLD, 34), anchor="mm")
    save_2x(im, "tex_hcrs_monument.png")

# 2. North Limestone Portal Frieze: carved dark-bronze lettering on pale Indiana limestone (sv_09!)
def make_portal_frieze():
    W, H = 2000, 280
    im = Image.new("RGBA", (W, H), (218, 212, 198, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, W-14, H-14), outline=(172, 166, 152, 255), width=8)
    d.text((W//2, H//2), "JOHN MARTINSON HONORS COLLEGE  •  SOUTH", fill=(48, 42, 36, 255), font=fnt(F_SER, 64), anchor="mm")
    save_2x(im, "tex_hcrs_portal_frieze.png")

# 3. North Grand Lobby Honors Crest Wall Plaque
def make_lobby_crest():
    W, H = 1400, 680
    im = Image.new("RGBA", (W, H), (30, 32, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(206, 184, 136, 255), width=10)
    d.text((W//2, 130), "PURDUE UNIVERSITY", fill=(206, 184, 136, 255), font=fnt(F_SER, 44), anchor="mm")
    d.text((W//2, 270), "JOHN MARTINSON HONORS COLLEGE", fill=(248, 246, 240, 255), font=fnt(F_SER, 50), anchor="mm")
    d.line((180, 350, W-180, 350), fill=(206, 184, 136, 255), width=6)
    d.text((W//2, 445), "INTERDISCIPLINARY RESEARCH  •  LEADERSHIP  •  COMMUNITY", fill=(214, 218, 224, 255), font=fnt(F_BOLD, 28), anchor="mm")
    d.text((W//2, 550), "HONORS HALL  •  INNOVATION FORUM  •  STEAM LAB  •  RESIDENTIAL HOUSES", fill=(206, 184, 136, 255), font=fnt(F_REG, 24), anchor="mm")
    save_2x(im, "tex_hcrs_lobby_crest.png")

# 4. Interactive Programmable LED Grid Floor for the iconic HCRS Innovation Forum!
def make_led_floor():
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (32, 36, 42, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(94)
    step = 64
    for r in range(W // step):
        for c in range(H // step):
            x0, y0 = c * step + 4, r * step + 4
            dist = math.hypot(c - 7.5, r - 7.5)
            if abs(dist - 5.2) < 1.1:
                col = (218, 178, 72)   # Purdue Gold interactive ring!
            elif abs(dist - 2.6) < 1.0:
                col = (22, 168, 206)   # Cyan data node ring!
            elif (r + c) % 4 == 0:
                col = (64, 78, 94)
            else:
                col = (44, 48, 56)
            d.rounded_rectangle((x0, y0, x0 + step - 8, y0 + step - 8), radius=6, fill=(*col, 255), outline=(22, 26, 30, 255), width=3)
    save_2x(im, "tex_hcrs_led_floor.png")

# 5. Great Hall / Honors Hall Projection Screen
def make_great_hall_screen():
    W, H = 1400, 760
    im = Image.new("RGBA", (W, H), (24, 28, 34, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 130), fill=(206, 184, 136, 255))
    d.text((W//2, 65), "JOHN MARTINSON HONORS COLLEGE  •  HONORS HALL COLLOQUIUM", fill=(22, 24, 28, 255), font=fnt(F_SER, 29), anchor="mm")
    d.text((W//2, 275), "GLOBAL GRAND CHALLENGES SYMPOSIUM", fill=(248, 248, 246, 255), font=fnt(F_SER, 54), anchor="mm")
    d.text((W//2, 365), "INTERDISCIPLINARY RESEARCH & HONORS CAPSTONE SHOWCASE", fill=(0, 186, 218, 255), font=fnt(F_BOLD, 32), anchor="mm")
    cols = [(206, 184, 136), (0, 168, 198), (138, 192, 64), (206, 86, 62)]
    lbls = ["RESEARCH", "LEADERSHIP", "INNOVATION", "ENGAGEMENT"]
    for i, (lb, c) in enumerate(zip(lbls, cols)):
        x0 = 90 + i * 310
        d.rounded_rectangle((x0, 460, x0 + 280, 660), radius=16, fill=(38, 44, 52, 255), outline=c, width=6)
        d.text((x0 + 140, 560), lb, fill=c, font=fnt(F_BOLD, 30), anchor="mm")
    save_2x(im, "tex_hcrs_greathall_screen.png")

# 6. Innovation Forum Digital Wall Display
def make_forum_screen():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (18, 30, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 115), fill=(0, 138, 174, 255))
    d.text((W//2, 58), "INNOVATION FORUM  •  INTERACTIVE FLOOR & DESIGN LAB", fill=(255, 255, 255, 255), font=fnt(F_BOLD, 40), anchor="mm")
    # Stylized network graph visualization
    pts = [(220, 440), (420, 260), (640, 420), (880, 260), (1060, 440), (540, 580), (760, 580)]
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            if math.hypot(pts[i][0]-pts[j][0], pts[i][1]-pts[j][1]) < 340:
                d.line((pts[i], pts[j]), fill=(206, 184, 136, 180), width=5)
    for px, py in pts:
        d.ellipse((px-32, py-32, px+32, py+32), fill=(0, 178, 212, 255), outline=(255, 255, 255, 255), width=5)
    save_2x(im, "tex_hcrs_forum_screen.png")

# 7. Active Learning Seminar Whiteboard
def make_seminar_board():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(140, 148, 158, 255), width=10)
    d.rectangle((42, 42, W-42, 138), fill=(30, 36, 44, 255))
    d.text((W//2, 90), "HONR 19901  •  EVOLUTION OF IDEAS  •  SEMINAR STUDIO", fill=(206, 184, 136, 255), font=fnt(F_BOLD, 34), anchor="mm")
    # Mind map boxes
    nodes = [(260, 290, "ETHICS & POLICY", (0, 136, 168)), (640, 290, "SYSTEMS DESIGN", (184, 132, 28)), (1020, 290, "URBAN ECOLOGY", (72, 148, 56)),
             (440, 510, "FIELD RESEARCH", (168, 46, 98)), (840, 510, "PROTOTYPE LAB", (42, 96, 168))]
    d.line((260, 290, 640, 290), fill=(110, 118, 128, 255), width=6)
    d.line((640, 290, 1020, 290), fill=(110, 118, 128, 255), width=6)
    d.line((260, 290, 440, 510), fill=(110, 118, 128, 255), width=6)
    d.line((640, 290, 840, 510), fill=(110, 118, 128, 255), width=6)
    for nx, ny, lb, c in nodes:
        d.rounded_rectangle((nx-155, ny-48, nx+155, ny+48), radius=14, fill=(255, 255, 255, 255), outline=c, width=6)
        d.text((nx, ny), lb, fill=c, font=fnt(F_BOLD, 28), anchor="mm")
    save_2x(im, "tex_hcrs_seminar_board.png")

# 8. STEAM Research & Maker Lab Poster
def make_steam_board():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (26, 30, 36, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W-20, H-20), outline=(206, 184, 136, 255), width=10)
    d.text((W//2, 95), "HONORS STEAM LAB  •  SCIENCE • TECH • ARTS • RESEARCH", fill=(206, 184, 136, 255), font=fnt(F_BOLD, 34), anchor="mm")
    items = [("MICROSCOPY & BIO-IMAGING", "BENCH 01"), ("3D FABRICATION & SENSORS", "BENCH 02"),
             ("DATA VISUALIZATION SUITE", "BENCH 03"), ("STUDENT RESEARCH FELLOWS", "OPEN HOURS")]
    for i, (a, b) in enumerate(items):
        y = 200 + i * 120
        d.rounded_rectangle((68, y-42, W-68, y+42), radius=10, fill=(40, 46, 54, 255), outline=(0, 158, 188, 255), width=4)
        d.text((108, y), a, fill=(244, 246, 248, 255), font=fnt(F_BOLD, 32), anchor="lm")
        d.text((W-108, y), b, fill=(206, 184, 136, 255), font=fnt(F_BOLD, 30), anchor="rm")
    save_2x(im, "tex_hcrs_steam_board.png")

# 9. Computer Collaboratory Screen
def make_collab_screen():
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (24, 30, 38, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 68), fill=(16, 20, 26, 255))
    d.text((34, 34), "HCRS COLLABORATORY  •  HONORS DATA & COMPUTING WORKSPACE", fill=(206, 184, 136, 255), font=fnt(F_BOLD, 26), anchor="lm")
    for k in range(5):
        bh = 120 + (k * 65) % 280
        x0 = 140 + k * 210
        d.rounded_rectangle((x0, 620 - bh, x0 + 130, 620), radius=8, fill=[(0,168,198),(206,184,136),(138,192,64),(198,64,116),(86,136,212)][k])
    save_2x(im, "tex_hcrs_collab_screen.png")

# 10. Five Residential Houses Banner (Copper, Palladium, Platinum, Silver, Titanium)
def make_houses_banner():
    W, H = 1400, 640
    im = Image.new("RGBA", (W, H), (242, 238, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(44, 40, 36, 255), width=10)
    d.text((W//2, 96), "HONORS RESIDENTIAL HOUSES  •  SOUTH TOWER", fill=(32, 30, 28, 255), font=fnt(F_SER, 46), anchor="mm")
    houses = [("COPPER", (178, 92, 52)), ("PALLADIUM", (64, 116, 148)), ("PLATINUM", (94, 102, 114)), ("SILVER", (128, 136, 146)), ("TITANIUM", (52, 58, 66))]
    for i, (nm, c) in enumerate(houses):
        x0 = 70 + i * 256
        d.rounded_rectangle((x0, 180, x0 + 232, 560), radius=18, fill=(*c, 255), outline=(206, 184, 136, 255), width=6)
        d.text((x0 + 116, 330), nm[0], fill=(206, 184, 136, 255), font=fnt(F_SER, 112), anchor="mm")
        d.text((x0 + 116, 470), nm, fill=(250, 248, 244, 255), font=fnt(F_BOLD, 30), anchor="mm")
    save_2x(im, "tex_hcrs_houses_banner.png")

# 11-13. Three Unique Framed Campus & Heritage Artworks (Reading Room, Study Lounge, Residence Suites)
def make_art_belltower():
    W, H = 960, 1200
    im = Image.new("RGBA", (W, H), (244, 240, 232, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((28, 28, W-28, H-28), outline=(44, 40, 36, 255), width=12)
    d.rectangle((60, 60, W-60, 880), fill=(176, 206, 228, 255))
    d.rectangle((60, 740, W-60, 880), fill=(92, 134, 72, 255))
    # Iconic Purdue Bell Tower brick silhouette
    d.rectangle((420, 240, 540, 760), fill=(142, 58, 42, 255))
    d.rectangle((405, 220, 555, 255), fill=(216, 208, 192, 255))
    d.polygon([(410, 220), (480, 115), (550, 220)], fill=(58, 64, 72, 255))
    d.ellipse((448, 305, 512, 369), fill=(246, 244, 236, 255), outline=(42, 42, 46, 255), width=5)
    d.text((W//2, 985), "PURDUE UNIVERSITY BELL TOWER", fill=(36, 34, 32, 255), font=fnt(F_SER, 42), anchor="mm")
    d.text((W//2, 1060), "WEST LAFAYETTE, INDIANA  •  EST. 1869", fill=(116, 104, 88, 255), font=fnt(F_REG, 30), anchor="mm")
    save_2x(im, "tex_hcrs_art_belltower.png")

def make_art_architecture():
    W, H = 1200, 840
    im = Image.new("RGBA", (W, H), (28, 34, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W-24, H-24), outline=(206, 184, 136, 255), width=12)
    d.text((W//2, 110), "COLLEGIATE ARCHITECTURE  •  HONORS RESIDENCES", fill=(206, 184, 136, 255), font=fnt(F_SER, 38), anchor="mm")
    # Stylized steep gable elevation line drawing
    for ox in (260, 600, 940):
        d.polygon([(ox-120, 400), (ox, 220), (ox+120, 400)], outline=(206, 184, 136, 255), width=8)
        d.rectangle((ox-120, 400, ox+120, 660), outline=(232, 236, 240, 255), width=6)
        for wy in (440, 540):
            for wx in (ox-75, ox-15, ox+45):
                d.rectangle((wx, wy, wx+30, wy+62), outline=(0, 178, 212, 255), width=4)
    d.text((W//2, 748), "SUSTAINABLE LIVING-LEARNING COMMUNITY  •  LEED GOLD", fill=(214, 220, 226, 255), font=fnt(F_BOLD, 28), anchor="mm")
    save_2x(im, "tex_hcrs_art_arch.png")

def make_art_dorm_poster():
    W, H = 960, 1200
    im = Image.new("RGBA", (W, H), (20, 24, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((28, 28, W-28, H-28), outline=(206, 184, 136, 255), width=12)
    d.text((W//2, 195), "BOILER UP", fill=(206, 184, 136, 255), font=fnt(F_BOLD, 108), anchor="mm")
    d.text((W//2, 345), "HAMMER DOWN", fill=(246, 246, 244, 255), font=fnt(F_BOLD, 76), anchor="mm")
    d.ellipse((240, 450, 720, 930), outline=(206, 184, 136, 255), width=22)
    d.text((W//2, 690), "P", fill=(206, 184, 136, 255), font=fnt(F_SER, 310), anchor="mm")
    d.text((W//2, 1060), "JOHN MARTINSON HONORS COLLEGE", fill=(210, 214, 220, 255), font=fnt(F_BOLD, 34), anchor="mm")
    save_2x(im, "tex_hcrs_art_dorm.png")

# 14. Building Directory Sign
def make_directory():
    W, H = 960, 1200
    im = Image.new("RGBA", (W, H), (32, 36, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(206, 184, 136, 255), width=10)
    d.rectangle((44, 44, W-44, 178), fill=(206, 184, 136, 255))
    d.text((W//2, 111), "HCRS DIRECTORY", fill=(24, 26, 30, 255), font=fnt(F_SER, 58), anchor="mm")
    rows = [
        ("FLOOR 1", "Honors Hall & Great Hall"),
        ("FLOOR 1", "Innovation Forum (LED Floor)"),
        ("FLOOR 1", "STEAM Lab & Learning Studios"),
        ("FLOOR 1", "Reading Room & Living Room"),
        ("FLOOR 1", "Computer Collaboratory"),
        ("FLOORS 2-6", "Residential Pod Suites"),
        ("FLOORS 2-6", "Glazed Tower Study Lounges"),
        ("FLOORS 2-6", "House Community Kitchens"),
    ]
    for i, (fl, rm) in enumerate(rows):
        y = 250 + i * 110
        d.text((84, y), fl, fill=(206, 184, 136, 255), font=fnt(F_BOLD, 32), anchor="lm")
        d.text((340, y), rm, fill=(242, 244, 246, 255), font=fnt(F_REG, 32), anchor="lm")
        d.line((76, y+48, W-76, y+48), fill=(64, 70, 78, 255), width=3)
    save_2x(im, "tex_hcrs_directory.png")

# 15. Seamless Warm Academic Carpet Tile (charcoal-taupe geometric collegiate pattern)
def make_carpet_academic():
    W, H = 1024, 1024
    rng = random.Random(101)
    im = Image.new("RGBA", (W, H), (76, 74, 72, 255))
    d = ImageDraw.Draw(im)
    for _ in range(1100):
        x, y = rng.randrange(W), rng.randrange(H)
        w, h = rng.randrange(20, 90), rng.randrange(4, 10)
        c = rng.choice([(66, 64, 62), (86, 84, 80), (96, 90, 82), (60, 62, 66), (118, 106, 86)])
        d.rectangle((x, y, x+w, y+h), fill=(*c, 255))
    for g in range(0, W, 256):
        d.line((g, 0, g, H), fill=(58, 56, 54, 255), width=3)
        d.line((0, g, W, g), fill=(58, 56, 54, 255), width=3)
    save_2x(im, "tex_hcrs_carpet_acad.png")

# 16. Seamless Residential Pod Carpet Tile (warm slate-gold collegiate weave)
def make_carpet_res():
    W, H = 1024, 1024
    rng = random.Random(202)
    im = Image.new("RGBA", (W, H), (88, 92, 98, 255))
    d = ImageDraw.Draw(im)
    for _ in range(1000):
        x, y = rng.randrange(W), rng.randrange(H)
        w, h = rng.randrange(16, 76), rng.randrange(4, 9)
        c = rng.choice([(78, 82, 88), (98, 102, 108), (116, 112, 102), (70, 74, 82)])
        d.rectangle((x, y, x+w, y+h), fill=(*c, 255))
    save_2x(im, "tex_hcrs_carpet_res.png")

# 17. Purdue Gold & Charcoal Throw Blanket / Bedspread texture
def make_bedspread():
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (54, 58, 66, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 64):
        d.rectangle((0, y, W, y+12), fill=(196, 174, 126, 255))
    for x in range(0, W, 128):
        d.rectangle((x, 0, x+8, H), fill=(72, 76, 86, 255))
    save_2x(im, "tex_hcrs_bedspread.png")

# 18. Hanging Illuminated Corridor EXIT Sign
def make_exit_sign():
    W, H = 520, 260
    im = Image.new("RGBA", (W, H), (22, 24, 26, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, W-14, H-14), outline=(210, 42, 42, 255), width=10)
    d.text((W//2, H//2), "EXIT", fill=(255, 58, 58, 255), font=fnt(F_BOLD, 140), anchor="mm")
    save_2x(im, "tex_hcrs_exit.png")

if __name__ == "__main__":
    for fn in [
        make_monument_sign, make_portal_frieze, make_lobby_crest, make_led_floor,
        make_great_hall_screen, make_forum_screen, make_seminar_board, make_steam_board,
        make_collab_screen, make_houses_banner, make_art_belltower, make_art_architecture,
        make_art_dorm_poster, make_directory, make_carpet_academic, make_carpet_res,
        make_bedspread, make_exit_sign,
    ]:
        fn()
    print("ALL 18 HCRS TEXTURES GENERATED!")
