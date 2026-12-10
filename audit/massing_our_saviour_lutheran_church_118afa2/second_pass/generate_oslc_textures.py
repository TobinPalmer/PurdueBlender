"""Generate 18 crisp 2x-supersampled TrueType RGBA textures for Rank 100: Our Saviour Lutheran Church (OSLC)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

OUT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_our_saviour_lutheran_church_118afa2/second_pass/textures"
os.makedirs(OUT, exist_ok=True)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG  = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SER  = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def fnt(p, sz): return ImageFont.truetype(p, sz)

def save_2x(im, name):
    out = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    out.save(os.path.join(OUT, name))
    print(f"Saved {name} ({out.width}x{out.height})")

# 1. Iconic South Triangular Stained-Glass Cross Window (matches oslc_photo_2020_0405_110e3.png & sv_01 1:1!)
def make_stained_glass():
    W, H = 1024, 1280
    # Warm sunlit leaded sky-tinted cathedral glass field w/ glowing blue/green/ruby/gold central cross!
    im = Image.new("RGBA", (W, H), (218, 232, 240, 255))
    d = ImageDraw.Draw(im)
    # Subtle glass panes glow
    for y in range(0, H, 128):
        col = (204 + (y//128)%2*12, 222 + (y//128)%2*10, 234, 255)
        d.rectangle((0, y, W, y+128), fill=col)
    # Radiating white architectural mullions from peak (W/2, 40)
    cx = W // 2
    # Central stained-glass cross (matching real photo: deep cobalt-royal blue upper+mid vertical, emerald green bottom, ruby-red & gold & dark-green inner circular medallions!)
    cw = 96
    bar_y0, bar_y1 = 440, 560
    # Circle behind cross intersection (4 liturgical color quadrants!)
    r_c = 190
    d.pieslice((cx-r_c, 500-r_c, cx+r_c, 500+r_c), 180, 270, fill=(198, 42, 62, 255))   # Upper-left Ruby Red
    d.pieslice((cx-r_c, 500-r_c, cx+r_c, 500+r_c), 270, 360, fill=(32, 56, 138, 255))   # Upper-right Deep Indigo
    d.pieslice((cx-r_c, 500-r_c, cx+r_c, 500+r_c),  90, 180, fill=(224, 186, 48, 255))  # Lower-left Warm Gold
    d.pieslice((cx-r_c, 500-r_c, cx+r_c, 500+r_c),   0,  90, fill=(36, 132, 74, 255))   # Lower-right Forest Green
    # Cross vertical shaft: Royal Blue top & middle, Emerald Green lower third!
    d.rectangle((cx - cw//2, 160, cx + cw//2, 960), fill=(36, 78, 178, 255))
    d.rectangle((cx - cw//2, 960, cx + cw//2, H), fill=(48, 152, 72, 255))
    # Cross horizontal bar: Royal Blue!
    d.rectangle((cx - 210, bar_y0, cx + 210, bar_y1), fill=(36, 78, 178, 255))
    # Crisp white mullions radiating from peak + horizontal transoms
    for bx in (80, 220, 360, 464, 560, 664, 804, 944):
        d.line([(cx, 30), (bx, H)], fill=(246, 246, 244, 255), width=14)
    for hy in (320, 440, 560, 740, 960, 1140):
        d.line([(0, hy), (W, hy)], fill=(246, 246, 244, 255), width=12)
    d.ellipse((cx-r_c, 500-r_c, cx+r_c, 500+r_c), outline=(246, 246, 244, 255), width=14)
    save_2x(im, "tex_oslc_stained_glass.png")

# 2. SE Corner Church Monument Sign (sv_03!)
def make_monument_sign():
    W, H = 1200, 720
    im = Image.new("RGBA", (W, H), (242, 240, 234, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W-24, H-24), outline=(44, 96, 102, 255), width=14)
    d.rectangle((48, 48, W-48, 225), fill=(44, 96, 102, 255))
    d.text((W//2, 112), "OUR SAVIOUR", fill=(248, 248, 246, 255), font=fnt(F_SER, 64), anchor="mm")
    d.text((W//2, 182), "LUTHERAN CHURCH  •  ELCA", fill=(224, 206, 152, 255), font=fnt(F_BOLD, 34), anchor="mm")
    d.text((W//2, 330), "SUNDAY WORSHIP  9:00 & 11:30 AM", fill=(32, 38, 42, 255), font=fnt(F_BOLD, 42), anchor="mm")
    d.text((W//2, 425), "PURDUE LUTHERAN MINISTRY", fill=(44, 96, 102, 255), font=fnt(F_SER, 40), anchor="mm")
    d.line((180, 495, W-180, 495), fill=(44, 96, 102, 255), width=5)
    d.text((W//2, 565), "300 W. FOWLER AVE  •  ALL ARE WELCOME", fill=(48, 52, 56, 255), font=fnt(F_BOLD, 34), anchor="mm")
    save_2x(im, "tex_oslc_monument.png")

# 3. South Buff-Brick Wall Lettering Plaque ("OUR SAVIOUR LUTHERAN", oslc_photo_2020_0405_110e3.png!)
def make_wall_sign():
    W, H = 1400, 240
    im = Image.new("RGBA", (W, H), (186, 158, 122, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W-10, H-10), outline=(146, 120, 88, 255), width=6)
    d.text((W//2, H//2), "OUR SAVIOUR LUTHERAN", fill=(42, 36, 32, 255), font=fnt(F_SER, 68), anchor="mm")
    save_2x(im, "tex_oslc_wall_sign.png")

# 4. 4 Vertical Hanging Banners inside SW Narthex Window ("Invite / Equip / Encourage / Inspire", oslc_photo_2020_0920_02.jpg!)
def make_sw_banners():
    W, H = 1024, 1280
    im = Image.new("RGBA", (W, H), (22, 28, 34, 0))
    d = ImageDraw.Draw(im)
    specs = [
        (36,  230, (168, 34, 62),  "Invite"),
        (280, 474, (196, 168, 42), "Equip"),
        (524, 718, (46, 62, 138),  "Encourage"),
        (768, 962, (42, 118, 76),  "Inspire"),
    ]
    for x0, x1, col, word in specs:
        d.rectangle((x0, 24, x1, H-40), fill=(*col, 248), outline=(235, 232, 224, 255), width=6)
        # Render vertical rotated crisp white text matching real photo!
        txt_im = Image.new("RGBA", (H - 120, x1 - x0), (0, 0, 0, 0))
        td = ImageDraw.Draw(txt_im)
        td.text(((H - 120)//2, (x1 - x0)//2), word, fill=(248, 248, 246, 255), font=fnt(F_BOLD, 92), anchor="mm")
        rot = txt_im.rotate(-90, expand=True)
        im.paste(rot, (x0, 60), rot)
    save_2x(im, "tex_oslc_banners_sw.png")

# 5. Chancel Sunlit Mountain Banner ("IN YOUR PRESENCE THERE IS FULLNESS OF JOY", oslc_photo_2023_0716_105.jpg!)
def make_chancel_banner():
    W, H = 640, 1280
    im = Image.new("RGBA", (W, H), (88, 164, 186, 255))
    d = ImageDraw.Draw(im)
    # Sky gradient & radiant golden sun
    for y in range(H):
        t = y / H
        c = (int(78*(1-t)+48*t), int(156*(1-t)+114*t), int(182*(1-t)+118*t), 255)
        d.line((0, y, W, y), fill=c)
    d.ellipse((180, 90, 460, 370), fill=(244, 198, 64, 255))
    d.ellipse((230, 140, 410, 320), fill=(252, 232, 118, 255))
    # Layered misty green mountain silhouettes
    d.polygon([(0, 740), (190, 560), (420, 660), (W, 540), (W, H), (0, H)], fill=(78, 134, 112, 255))
    d.polygon([(0, 920), (260, 760), (500, 860), (W, 790), (W, H), (0, H)], fill=(52, 102, 86, 255))
    d.polygon([(0, 1080), (220, 980), (480, 1060), (W, 990), (W, H), (0, H)], fill=(38, 78, 68, 255))
    lines = ["IN YOUR", "PRESENCE", "THERE IS", "FULLNESS", "OF JOY"]
    for i, ln in enumerate(lines):
        d.text((W//2, 690 + i * 74), ln, fill=(246, 248, 244, 255), font=fnt(F_SER, 46), anchor="mm")
    save_2x(im, "tex_oslc_chancel_banner.png")

# 6. Chancel "ALLELUIA" White-on-Cedar Header Plaque (oslc_photo_2020_0420_115e.jpg!)
def make_alleluia():
    W, H = 960, 220
    im = Image.new("RGBA", (W, H), (144, 104, 68, 255))
    d = ImageDraw.Draw(im)
    d.text((W//2, H//2), "A L L E L U I A", fill=(252, 252, 250, 255), font=fnt(F_SER, 78), anchor="mm")
    save_2x(im, "tex_oslc_alleluia.png")

# 7. Sanctuary Mounted Livestream TV Screen (oslc_photo_2023_0716_105.jpg!)
def make_livestream():
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (28, 42, 64, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 92), fill=(44, 96, 102, 255))
    d.text((W//2, 46), "OUR SAVIOUR LUTHERAN  •  SUNDAY WORSHIP", fill=(250, 250, 248, 255), font=fnt(F_BOLD, 30), anchor="mm")
    # Hymn verse display
    d.text((W//2, 210), "A MIGHTY FORTRESS IS OUR GOD", fill=(242, 216, 134, 255), font=fnt(F_SER, 38), anchor="mm")
    d.text((W//2, 310), "A sword and shield victorious;", fill=(242, 246, 248, 255), font=fnt(F_REG, 34), anchor="mm")
    d.text((W//2, 370), "He breaks the cruel oppressor's rod", fill=(242, 246, 248, 255), font=fnt(F_REG, 34), anchor="mm")
    d.text((W//2, 430), "And wins salvation glorious.", fill=(242, 246, 248, 255), font=fnt(F_REG, 34), anchor="mm")
    d.text((W//2, 520), "ELW #504  •  WELCOME TO WORSHIP", fill=(168, 206, 214, 255), font=fnt(F_BOLD, 24), anchor="mm")
    save_2x(im, "tex_oslc_livestream.png")

# 8. East Sanctuary Wall Stained-Glass / Mosaic Art Frame (oslc_photo_2023_0716_105.jpg right wall!)
def make_mosaic_art():
    W, H = 960, 640
    im = Image.new("RGBA", (W, H), (30, 32, 36, 255))
    d = ImageDraw.Draw(im)
    rng = random.Random(100)
    cols = [(186, 46, 56), (42, 92, 168), (222, 178, 52), (46, 138, 86), (168, 72, 132), (228, 124, 44)]
    for r in range(8):
        for c in range(12):
            x0, y0 = 24 + c * 76, 24 + r * 74
            col = cols[rng.randint(0, len(cols)-1)]
            d.rectangle((x0, y0, x0+68, y0+66), fill=(*col, 255), outline=(22, 24, 28, 255), width=4)
    # Gold cross motif in center
    d.rectangle((W//2 - 22, 80, W//2 + 22, H - 80), fill=(242, 212, 118, 255))
    d.rectangle((W//2 - 140, H//2 - 55, W//2 + 140, H//2 - 11), fill=(242, 212, 118, 255))
    save_2x(im, "tex_oslc_mosaic_art.png")

# 9. Narthex Welcome & Ministry Schedule Board
def make_welcome_board():
    W, H = 1024, 720
    im = Image.new("RGBA", (W, H), (246, 244, 238, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(44, 96, 102, 255), width=10)
    d.rectangle((42, 42, W-42, 160), fill=(44, 96, 102, 255))
    d.text((W//2, 101), "WELCOME TO OUR SAVIOUR LUTHERAN", fill=(252, 252, 250, 255), font=fnt(F_SER, 36), anchor="mm")
    rows = [
        ("9:00 AM",  "Traditional Liturgical Worship"),
        ("10:15 AM", "Fellowship Coffee & Faith Forum"),
        ("11:30 AM", "Purdue Campus & Community Service"),
        ("WED 6 PM", "Purdue Lutheran Ministry (PLM) Dinner"),
        ("ALL WEEK", "Choir Rehearsal & Community Pantry"),
    ]
    for i, (t, lbl) in enumerate(rows):
        y = 225 + i * 92
        d.text((90, y), t, fill=(44, 96, 102, 255), font=fnt(F_BOLD, 30), anchor="lm")
        d.text((310, y), lbl, fill=(38, 42, 46, 255), font=fnt(F_REG, 30), anchor="lm")
        d.line((80, y+42, W-80, y+42), fill=(208, 206, 198, 255), width=3)
    save_2x(im, "tex_oslc_welcome_board.png")

# 10. Fellowship Hall Community & PLM Board
def make_fellowship_board():
    W, H = 1120, 680
    im = Image.new("RGBA", (W, H), (34, 48, 54, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(218, 194, 132, 255), width=10)
    d.text((W//2, 110), "FELLOWSHIP HALL  •  COMMUNITY LIFE", fill=(218, 194, 132, 255), font=fnt(F_SER, 40), anchor="mm")
    d.line((140, 170, W-140, 170), fill=(218, 194, 132, 255), width=4)
    pillars = [("INVITE", (178, 52, 72)), ("EQUIP", (204, 168, 52)), ("ENCOURAGE", (64, 92, 178)), ("INSPIRE", (58, 146, 94))]
    for i, (lb, c) in enumerate(pillars):
        x0 = 75 + i * 245
        d.rounded_rectangle((x0, 230, x0+220, 480), radius=14, fill=(*c, 255), outline=(244, 242, 236, 255), width=5)
        d.text((x0+110, 355), lb, fill=(252, 252, 250, 255), font=fnt(F_BOLD, 30), anchor="mm")
    d.text((W//2, 575), "OUR SAVIOUR LUTHERAN CHURCH  •  EST. 1966  •  WEST LAFAYETTE", fill=(214, 224, 226, 255), font=fnt(F_BOLD, 24), anchor="mm")
    save_2x(im, "tex_oslc_fellowship_board.png")

# 11. Pastor's Study Framed Art
def make_office_art():
    W, H = 800, 1000
    im = Image.new("RGBA", (W, H), (244, 240, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((36, 36, W-36, H-36), outline=(44, 96, 102, 255), width=14)
    # Luther Rose emblem stylized!
    cx, cy = W//2, 430
    d.ellipse((cx-210, cy-210, cx+210, cy+210), fill=(46, 96, 164, 255), outline=(212, 178, 72, 255), width=14)
    d.ellipse((cx-145, cy-145, cx+145, cy+145), fill=(248, 248, 246, 255))
    d.ellipse((cx-82, cy-82, cx+82, cy+82), fill=(182, 42, 54, 255))
    d.rectangle((cx-14, cy-64, cx+14, cy+64), fill=(24, 24, 28, 255))
    d.rectangle((cx-48, cy-24, cx+48, cy+4), fill=(24, 24, 28, 255))
    d.text((W//2, 740), "GRACE ALONE  •  FAITH ALONE", fill=(36, 42, 46, 255), font=fnt(F_SER, 34), anchor="mm")
    d.text((W//2, 825), "OUR SAVIOUR LUTHERAN CHURCH", fill=(44, 96, 102, 255), font=fnt(F_BOLD, 30), anchor="mm")
    save_2x(im, "tex_oslc_office_diploma.png")

# 12. Illuminated Red EXIT Sign
def make_exit():
    W, H = 520, 260
    im = Image.new("RGBA", (W, H), (24, 24, 26, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(240, 48, 42, 255), width=10)
    d.text((W//2, H//2), "EXIT", fill=(255, 58, 48, 255), font=fnt(F_BOLD, 120), anchor="mm")
    save_2x(im, "tex_oslc_exit.png")

# 13. Carved Oak Biblical Relief Plaque (West sanctuary wall, oslc_photo_2023_0716_105.jpg!)
def make_stations_relief():
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (146, 98, 54, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W-24, H-24), outline=(92, 56, 26, 255), width=18)
    d.rectangle((56, 56, W-56, H-56), fill=(172, 118, 66, 255), outline=(112, 70, 34, 255), width=8)
    # Stylized carved sunburst & cross relief
    cx, cy = W//2, H//2
    for k in range(12):
        a = k * math.pi / 6.0
        d.line((cx, cy, cx + 150*math.cos(a), cy + 150*math.sin(a)), fill=(198, 146, 86, 255), width=10)
    d.ellipse((cx-64, cy-64, cx+64, cy+64), fill=(154, 102, 54, 255), outline=(98, 60, 28, 255), width=8)
    d.rectangle((cx-14, cy-90, cx+14, cy+90), fill=(212, 162, 98, 255))
    d.rectangle((cx-62, cy-36, cx+62, cy-8), fill=(212, 162, 98, 255))
    save_2x(im, "tex_oslc_stations_relief.png")

# 14. Seamless Dusty Teal-Blue Vertical Board-and-Batten Gable Siding (signature OSLC material!)
def make_teal_siding():
    W, H = 1024, 1024
    rng = random.Random(102)
    im = Image.new("RGBA", (W, H), (54, 102, 104, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 64):
        dv = rng.randint(-6, 6)
        d.rectangle((x, 0, x+54, H), fill=(54+dv, 102+dv, 104+dv, 255))
        d.rectangle((x+54, 0, x+64, H), fill=(36, 72, 74, 255))  # Raised vertical batten shadow groove!
    save_2x(im, "tex_oslc_teal_siding.png")

# 15. Seamless Warm Chestnut-Brown Architectural Shingle Roof (sv_01..06!)
def make_shingle_roof():
    W, H = 1024, 1024
    rng = random.Random(103)
    im = Image.new("RGBA", (W, H), (104, 78, 60, 255))
    d = ImageDraw.Draw(im)
    rh = 48
    for r in range(H // rh + 1):
        y0 = r * rh
        off = (r % 2) * 56
        for c in range(-1, W // 112 + 2):
            x0 = c * 112 + off
            dv = rng.randint(-12, 12)
            col = (max(0, min(255, 106+dv)), max(0, min(255, 80+dv)), max(0, min(255, 62+dv)), 255)
            d.rectangle((x0, y0, x0+110, y0+rh-3), fill=col)
            d.line((x0, y0+rh-3, x0+112, y0+rh-3), fill=(62, 46, 36, 255), width=3)
    save_2x(im, "tex_oslc_shingle_roof.png")

# 16. Seamless Warm Golden-Buff Mid-Century Running-Bond Brick (sv_01..06!)
def make_buff_brick():
    W, H = 1024, 1024
    rng = random.Random(104)
    im = Image.new("RGBA", (W, H), (192, 178, 152, 255))  # Mortar
    d = ImageDraw.Draw(im)
    bh, bw = 32, 96
    for r in range(H // bh + 1):
        y0 = r * bh
        off = (r % 2) * (bw // 2)
        for c in range(-1, W // bw + 2):
            x0 = c * bw + off
            dv = rng.randint(-18, 18)
            dr = rng.randint(-8, 10)
            col = (max(0,min(255,192+dv+dr)), max(0,min(255,160+dv)), max(0,min(255,120+dv-dr//2)), 255)
            d.rectangle((x0+3, y0+3, x0+bw-3, y0+bh-3), fill=col)
    save_2x(im, "tex_oslc_buff_brick.png")

# 17. Seamless Warm Cream/Tan Sanctuary Terrazzo Floor Tile (oslc_photo_2020_0420_115e.jpg!)
def make_terrazzo():
    W, H = 1024, 1024
    rng = random.Random(105)
    im = Image.new("RGBA", (W, H), (218, 206, 186, 255))
    d = ImageDraw.Draw(im)
    for _ in range(1800):
        x, y = rng.randint(0, W-1), rng.randint(0, H-1)
        s = rng.randint(3, 11)
        c = rng.choice([(188,172,148), (156,138,114), (234,226,210), (132,126,118), (196,178,150)])
        d.ellipse((x, y, x+s, y+s), fill=(*c, 255))
    for g in range(0, W, 256):
        d.line((g, 0, g, H), fill=(182, 170, 152, 255), width=3)
        d.line((0, g, W, g), fill=(182, 170, 152, 255), width=3)
    save_2x(im, "tex_oslc_terrazzo.png")

# 18. Seamless Warm Honey-Oak Tongue-and-Groove Cathedral Ceiling Plank Deck (oslc_photo_2020_0420_115e.jpg!)
def make_wood_deck():
    W, H = 1024, 1024
    rng = random.Random(106)
    im = Image.new("RGBA", (W, H), (168, 128, 82, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 48):
        dv = rng.randint(-12, 12)
        d.rectangle((0, y, W, y+45), fill=(168+dv, 128+dv, 82+dv//2, 255))
        d.line((0, y+46, W, y+46), fill=(104, 74, 42, 255), width=3)
    save_2x(im, "tex_oslc_wood_deck.png")

if __name__ == "__main__":
    make_stained_glass(); make_monument_sign(); make_wall_sign(); make_sw_banners()
    make_chancel_banner(); make_alleluia(); make_livestream(); make_mosaic_art()
    make_welcome_board(); make_fellowship_board(); make_office_art(); make_exit()
    make_stations_relief(); make_teal_siding(); make_shingle_roof(); make_buff_brick()
    make_terrazzo(); make_wood_deck()
    print("ALL 18 OSLC TEXTURES GENERATED!")
