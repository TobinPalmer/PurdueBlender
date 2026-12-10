"""Generate all 12 crisp 2x-supersampled TrueType RGBA textures for Joyful Journey Adult Day Service (600 Lindberg Rd)."""
import os, math
from PIL import Image, ImageDraw, ImageFont

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
TEX_DIR = f"{ROOT}/audit/massing_joyful_journeys_abaf5c3/second_pass/textures"
os.makedirs(TEX_DIR, exist_ok=True)

def _pick(cands):
    for p in cands:
        if os.path.exists(p): return p
    return None

F_BOLD = _pick(["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"])
F_SANS = _pick(["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"])
F_REG  = _pick(["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
def fnt(p, sz): return ImageFont.truetype(p, sz) if p else ImageFont.load_default()

def save_2x(img, name):
    w, h = img.size
    out = img.resize((w // 2, h // 2), Image.LANCZOS)
    out.save(f"{TEX_DIR}/{name}")
    print(f"Saved {name} ({out.size[0]}x{out.size[1]})")

# 1. tex_jj_monument.png — SE Corner Welcome Sign (cream/sage-green matching sv_05!)
def make_monument():
    W, H = 960, 1280
    im = Image.new("RGBA", (W, H), (242, 240, 232, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W-24, H-24), outline=(66, 108, 78, 255), width=16)
    d.rectangle((48, 48, W-48, H-48), outline=(176, 134, 68, 255), width=5)
    # Warm golden sun + curving leaf emblem
    d.ellipse((W//2 - 120, 125, W//2 + 120, 365), fill=(235, 178, 62, 255))
    d.pieslice((W//2 - 160, 270, W//2 + 160, 510), 190, 350, fill=(76, 128, 86, 255))
    d.text((W//2, 540), "Joyful", fill=(54, 94, 68, 255), font=fnt(F_BOLD, 136), anchor="mm")
    d.text((W//2, 685), "Journey", fill=(54, 94, 68, 255), font=fnt(F_BOLD, 136), anchor="mm")
    d.line((180, 780, W-180, 780), fill=(176, 134, 68, 255), width=7)
    d.text((W//2, 875), "ADULT DAY SERVICE", fill=(138, 52, 48, 255), font=fnt(F_SANS, 54), anchor="mm")
    d.text((W//2, 985), "600 LINDBERG ROAD", fill=(56, 62, 58, 255), font=fnt(F_SANS, 46), anchor="mm")
    d.text((W//2, 1075), "WEST LAFAYETTE, IN", fill=(86, 92, 88, 255), font=fnt(F_REG, 40), anchor="mm")
    save_2x(im, "tex_jj_monument.png")

# 2. tex_jj_addr600.png — Twin-post "600 LINDBERG RD" address sign (sv_05!)
def make_addr600():
    W, H = 840, 460
    im = Image.new("RGBA", (W, H), (242, 238, 228, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(42, 46, 44, 255), width=14)
    d.text((W//2, 185), "600", fill=(36, 42, 38, 255), font=fnt(F_BOLD, 195), anchor="mm")
    d.text((W//2, 355), "LINDBERG ROAD", fill=(66, 98, 74, 255), font=fnt(F_SANS, 54), anchor="mm")
    save_2x(im, "tex_jj_addr600.png")

# 3. tex_jj_foyer_welcome.png — Reception Welcome Plaque
def make_foyer_welcome():
    W, H = 1520, 720
    im = Image.new("RGBA", (W, H), (248, 245, 236, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((24, 24, W-24, H-24), outline=(72, 112, 82, 255), width=14)
    d.rectangle((48, 48, W-48, H-48), outline=(185, 142, 74, 255), width=5)
    d.text((W//2, 165), "WELCOME TO", fill=(142, 56, 52, 255), font=fnt(F_SANS, 54), anchor="mm")
    d.text((W//2, 310), "JOYFUL JOURNEY", fill=(52, 92, 66, 255), font=fnt(F_BOLD, 118), anchor="mm")
    d.line((240, 405, W-240, 405), fill=(185, 142, 74, 255), width=6)
    d.text((W//2, 495), "ADULT DAY SERVICE  •  WEST LAFAYETTE", fill=(62, 68, 64, 255), font=fnt(F_SANS, 46), anchor="mm")
    d.text((W//2, 585), "600 LINDBERG ROAD  •  COMMUNITY, CARE & CREATIVITY", fill=(96, 102, 96, 255), font=fnt(F_REG, 36), anchor="mm")
    save_2x(im, "tex_jj_foyer_welcome.png")

# 4. tex_jj_schedule.png — Daily Activity Schedule Board (Games/Bingo Parlor)
def make_schedule():
    W, H = 1480, 960
    im = Image.new("RGBA", (W, H), (250, 248, 242, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W-18, H-18), outline=(72, 110, 82, 255), width=12)
    d.rectangle((36, 36, W-36, 155), fill=(62, 104, 76, 255))
    d.text((W//2, 95), "TODAY AT JOYFUL JOURNEY  •  DAILY SCHEDULE", fill=(255, 252, 245, 255), font=fnt(F_SANS, 46), anchor="mm")
    rows = [
        ("9:00 AM",  "Morning Coffee, Muffins & Newspaper Chat", (142, 56, 52)),
        ("10:15 AM", "Opening Minds through Art (OMA) Watercolors", (52, 96, 138)),
        ("11:30 AM", "Gentle Chair Yoga & Movement Circle", (62, 112, 76)),
        ("12:15 PM", "Family-Style Hot Lunch in the Dining Room", (162, 108, 38)),
        ("1:30 PM",  "Piano Sing-Along: Classic Golden Oldies", (128, 58, 108)),
        ("2:45 PM",  "Afternoon Bingo, Trivia & Card Games", (52, 96, 138)),
        ("4:00 PM",  "Garden Patio Stroll & Afternoon Tea", (62, 112, 76)),
    ]
    for i, (tm, act, col) in enumerate(rows):
        y = 225 + i * 98
        d.rounded_rectangle((70, y-32, 315, y+32), radius=12, fill=col)
        d.text((192, y), tm, fill=(255, 255, 255, 255), font=fnt(F_SANS, 34), anchor="mm")
        d.text((355, y), act, fill=(38, 42, 40, 255), font=fnt(F_REG, 36), anchor="lm")
    save_2x(im, "tex_jj_schedule.png")

# 5. tex_jj_oma_poster.png — Opening Minds through Art Studio Banner
def make_oma_poster():
    W, H = 1480, 820
    im = Image.new("RGBA", (W, H), (252, 248, 238, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W-22, H-22), outline=(196, 94, 58, 255), width=14)
    # Colorful watercolor palette circles across top
    cols = [(222, 82, 68), (238, 168, 52), (76, 162, 110), (68, 132, 198), (156, 86, 168)]
    for i, c in enumerate(cols):
        cx = 260 + i * 240
        d.ellipse((cx-58, 95, cx+58, 211), fill=c)
    d.text((W//2, 340), "OPENING MINDS THROUGH ART", fill=(46, 78, 62, 255), font=fnt(F_BOLD, 56), anchor="mm")
    d.text((W//2, 465), "EVENING OF THE ARTS  •  PARTICIPANT GALLERY", fill=(168, 64, 52, 255), font=fnt(F_SANS, 42), anchor="mm")
    d.text((W//2, 590), "WATERCOLOR  •  COLLAGE  •  ACRYLICS  •  CRAFTS", fill=(78, 84, 80, 255), font=fnt(F_REG, 40), anchor="mm")
    d.text((W//2, 695), "IN PARTNERSHIP WITH PURDUE UNIVERSITY INTERNS", fill=(62, 102, 142, 255), font=fnt(F_SANS, 36), anchor="mm")
    save_2x(im, "tex_jj_oma_poster.png")

# 6-8. Three vibrant original OMA Participant Watercolor Artworks (for Studio easels, Gallery & Hearth Lounge!)
def make_art_sunflowers():
    W, H = 900, 1100
    im = Image.new("RGBA", (W, H), (225, 238, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 740, W, H), fill=(198, 162, 118, 255))
    d.ellipse((300, 560, 600, 920), fill=(58, 108, 152, 255))
    for cx, cy, r in [(310, 320, 125), (490, 250, 140), (610, 410, 120), (380, 460, 115)]:
        d.line((cx, cy+r, 450, 620), fill=(62, 126, 68, 255), width=18)
        for k in range(12):
            a = k * math.pi / 6.0
            px, py = cx + r*0.72*math.cos(a), cy + r*0.72*math.sin(a)
            d.ellipse((px-42, py-42, px+42, py+42), fill=(242, 192, 42, 255))
        d.ellipse((cx-52, cy-52, cx+52, cy+52), fill=(108, 62, 32, 255))
    save_2x(im, "tex_jj_art_sunflowers.png")

def make_art_landscape():
    W, H = 1200, 820
    im = Image.new("RGBA", (W, H), (168, 210, 242, 255))
    d = ImageDraw.Draw(im)
    d.ellipse((880, 90, 1060, 270), fill=(252, 218, 96, 255))
    d.polygon([(0, 520), (280, 320), (620, 480), (960, 290), (W, 470), (W, H), (0, H)], fill=(86, 148, 96, 255))
    d.polygon([(0, 620), (420, 480), (840, 580), (W, 510), (W, H), (0, H)], fill=(62, 118, 72, 255))
    # Winding golden path & red barn
    d.polygon([(520, H), (640, H), (590, 520), (545, 520)], fill=(224, 196, 138, 255))
    d.rectangle((220, 440, 380, 560), fill=(176, 54, 48, 255))
    d.polygon([(205, 440), (300, 365), (395, 440)], fill=(96, 52, 42, 255))
    save_2x(im, "tex_jj_art_landscape.png")

def make_art_abstract():
    W, H = 960, 960
    im = Image.new("RGBA", (W, H), (248, 242, 228, 255))
    d = ImageDraw.Draw(im)
    for (x, y, r, c) in [
        (260, 280, 180, (226, 98, 78)), (560, 240, 160, (242, 186, 62)),
        (680, 520, 195, (72, 152, 168)), (320, 640, 200, (92, 162, 98)),
        (490, 460, 145, (168, 92, 156)),
    ]:
        d.ellipse((x-r, y-r, x+r, y+r), fill=c)
    for k in range(5):
        d.arc((120+k*40, 140+k*30, 820-k*40, 800-k*30), 20, 220, fill=(252, 248, 238, 255), width=14)
    save_2x(im, "tex_jj_art_abstract.png")

# 9. tex_jj_sheet_music.png — Upright Piano Sing-Along Sheet Music ("YOU ARE MY SUNSHINE")
def make_sheet_music():
    W, H = 960, 640
    im = Image.new("RGBA", (W, H), (252, 249, 238, 255))
    d = ImageDraw.Draw(im)
    d.line((W//2, 20, W//2, H-20), fill=(180, 175, 165, 255), width=5)
    d.text((W//4, 72), "YOU ARE MY SUNSHINE", fill=(32, 32, 36, 255), font=fnt(F_BOLD, 30), anchor="mm")
    d.text((3*W//4, 72), "SING-ALONG EDITION", fill=(32, 32, 36, 255), font=fnt(F_BOLD, 30), anchor="mm")
    for side in (45, W//2 + 45):
        for st in range(4):
            y0 = 135 + st * 120
            for ln in range(5):
                d.line((side, y0 + ln*14, side + 390, y0 + ln*14), fill=(55, 55, 60, 255), width=2)
            for nt in range(6):
                nx = side + 35 + nt * 58
                ny = y0 + ((st*3 + nt*2) % 5) * 14
                d.ellipse((nx-9, ny-7, nx+9, ny+7), fill=(25, 25, 30, 255))
                d.line((nx+8, ny, nx+8, ny-38), fill=(25, 25, 30, 255), width=3)
    save_2x(im, "tex_jj_sheet_music.png")

# 10. tex_jj_bingo.png — Crisp Colorful BINGO Card Tabletop Mat (Games Parlor)
def make_bingo():
    W, H = 760, 880
    im = Image.new("RGBA", (W, H), (252, 250, 244, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W-20, H-20), outline=(42, 88, 148, 255), width=14)
    d.rectangle((36, 36, W-36, 170), fill=(42, 88, 148, 255))
    for i, ch in enumerate("BINGO"):
        d.text((104 + i*138, 104), ch, fill=(255, 255, 255, 255), font=fnt(F_BOLD, 88), anchor="mm")
    nums = [[4,19,35,51,64],[11,24,41,58,72],[8,27,0,49,68],[14,22,38,54,75],[2,17,44,60,69]]
    for r in range(5):
        for c in range(5):
            x0, y0 = 36 + c*138, 172 + r*134
            bg = (238, 188, 62, 255) if (r == 2 and c == 2) else ((232, 240, 248, 255) if (r+c)%2 else (252, 250, 245, 255))
            d.rectangle((x0, y0, x0+136, y0+132), fill=bg, outline=(70, 95, 130, 255), width=4)
            txt = "FREE" if (r == 2 and c == 2) else str(nums[r][c])
            d.text((x0+68, y0+66), txt, fill=(28, 36, 48, 255), font=fnt(F_SANS, 44 if txt=="FREE" else 56), anchor="mm")
    save_2x(im, "tex_jj_bingo.png")

# 11. tex_jj_nurse_sign.png — 2F Care Team & Nursing Suite Wall Plaque
def make_nurse_sign():
    W, H = 1280, 620
    im = Image.new("RGBA", (W, H), (245, 248, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W-20, H-20), outline=(58, 108, 86, 255), width=14)
    d.rectangle((40, 40, W-40, 185), fill=(58, 108, 86, 255))
    d.text((W//2, 112), "CARE TEAM & NURSING SUITE", fill=(255, 255, 255, 255), font=fnt(F_SANS, 58), anchor="mm")
    d.text((W//2, 315), "EXECUTIVE DIRECTOR  •  WELLNESS NURSE", fill=(42, 54, 48, 255), font=fnt(F_SANS, 44), anchor="mm")
    d.text((W//2, 435), "FAMILY CONSULTATION & CARE PLANNING", fill=(86, 98, 90, 255), font=fnt(F_REG, 38), anchor="mm")
    d.text((W//2, 530), "JOYFUL JOURNEY ADULT DAY SERVICE  •  SUITE 200", fill=(142, 62, 54, 255), font=fnt(F_SANS, 34), anchor="mm")
    save_2x(im, "tex_jj_nurse_sign.png")

# 12. tex_jj_care_monitor.png — 2F Care Team Desktop Monitor Screen (Attendance & Care Calendar)
def make_care_monitor():
    W, H = 1280, 760
    im = Image.new("RGBA", (W, H), (242, 247, 245, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 92), fill=(54, 98, 76, 255))
    d.text((40, 46), "JOYFUL JOURNEY CARE PORTAL  •  DAILY ATTENDANCE & WELLNESS", fill=(255, 255, 255, 255), font=fnt(F_SANS, 34), anchor="lm")
    cards = [("PARTICIPANTS TODAY", "34 CHECKED IN", (58, 136, 86)), ("OMA ART STUDIO", "14 ENROLLED", (54, 112, 168)), ("DIETARY & LUNCH", "ALL VERIFIED", (188, 126, 42))]
    for i, (k, v, c) in enumerate(cards):
        x0 = 45 + i * 405
        d.rounded_rectangle((x0, 130, x0+375, 300), radius=14, fill=(255, 255, 255, 255), outline=c, width=6)
        d.text((x0+187, 182), k, fill=(72, 82, 78, 255), font=fnt(F_SANS, 26), anchor="mm")
        d.text((x0+187, 248), v, fill=c, font=fnt(F_SANS, 38), anchor="mm")
    d.rounded_rectangle((45, 340, W-45, 715), radius=14, fill=(255, 255, 255, 255), outline=(175, 190, 182, 255), width=4)
    d.text((80, 390), "WEEKLY ENRICHMENT & CARE NOTES:", fill=(46, 82, 64, 255), font=fnt(F_SANS, 32), anchor="lm")
    notes = [
        "•  Purdue Nursing Interns assisting OMA Watercolor session (10:15 AM)",
        "•  Columbian Park Zoo Therapy Visit scheduled Thursday 2:00 PM",
        "•  Evening of the Arts Participant Showcase — Friday 5:30 PM",
        "•  Blood Pressure & Medication Wellness Checks: 100% Complete",
    ]
    for i, nt in enumerate(notes):
        d.text((85, 465 + i*62), nt, fill=(45, 52, 48, 255), font=fnt(F_REG, 30), anchor="lm")
    save_2x(im, "tex_jj_care_monitor.png")

# 13. tex_jj_us_flag.png — Crisp 50-Star, 13-Stripe American Flag (EXT-R1-1)
def make_us_flag():
    W, H = 1140, 600
    im = Image.new("RGBA", (W, H), (250, 248, 244, 255))
    d = ImageDraw.Draw(im)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            d.rectangle((0, int(i * sh), W, int((i + 1) * sh)), fill=(178, 34, 52, 255))
    cw, ch = int(W * 0.40), int(sh * 7)
    d.rectangle((0, 0, cw, ch), fill=(30, 52, 108, 255))
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        cy = int((r + 1) * ch / 10.0)
        for c in range(cols):
            cx = int(((c + 0.5) if cols == 6 else (c + 1.0)) * cw / 6.0)
            pts = []
            for k in range(10):
                rad = 11 if k % 2 == 0 else 4.5
                ang = -math.pi * 0.5 + k * math.pi / 5.0
                pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
            d.polygon(pts, fill=(255, 255, 255, 255))
    save_2x(im, "tex_jj_us_flag.png")

# 14. tex_jj_art_garden.png — Unique 4th OMA Watercolor Botanical Tulip & Iris Garden (INT-R1-3)
def make_art_garden():
    W, H = 960, 760
    im = Image.new("RGBA", (W, H), (234, 245, 238, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 490, W, H), fill=(116, 166, 98, 255))
    d.ellipse((700, 50, 860, 210), fill=(250, 224, 120, 255))
    stems = [(180, 320, (218, 86, 104)), (320, 260, (148, 88, 178)), (470, 290, (238, 162, 54)),
             (620, 250, (214, 92, 134)), (760, 330, (92, 136, 206))]
    for sx, sy, col in stems:
        d.line((sx, sy + 45, sx, 640), fill=(58, 118, 62, 255), width=16)
        d.polygon([(sx, 540), (sx - 55, 450), (sx - 12, 480)], fill=(74, 142, 76, 255))
        d.polygon([(sx, 570), (sx + 58, 475), (sx + 14, 505)], fill=(74, 142, 76, 255))
        d.ellipse((sx - 52, sy - 42, sx + 52, sy + 52), fill=col)
        d.ellipse((sx - 24, sy - 58, sx + 24, sy + 18), fill=(min(255, col[0]+24), min(255, col[1]+24), min(255, col[2]+24), 255))
    save_2x(im, "tex_jj_art_garden.png")

# 15. tex_jj_art_wabash.png — Unique 5th Artwork: Golden-Hour Wabash River & Autumn Trees for 2F Suite (INT-R1-3)
def make_art_wabash():
    W, H = 960, 960
    im = Image.new("RGBA", (W, H), (242, 212, 164, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 380), fill=(238, 196, 138, 255))
    d.ellipse((360, 190, 580, 410), fill=(252, 232, 152, 255))
    d.rectangle((0, 460, W, H), fill=(76, 122, 156, 255))
    d.polygon([(0, 460), (340, 390), (620, 440), (W, 380), (W, 490), (0, 490)], fill=(86, 112, 72, 255))
    for tx, ty, tr, tc in [(140, 360, 95, (198, 92, 48)), (260, 390, 80, (224, 152, 54)),
                           (740, 350, 105, (186, 78, 46)), (850, 385, 85, (218, 142, 50))]:
        d.ellipse((tx - tr, ty - tr, tx + tr, ty + tr), fill=tc)
    for k in range(6):
        ry = 530 + k * 65
        d.line((280 + k*20, ry, 660 - k*20, ry), fill=(248, 220, 148, 255), width=12)
    save_2x(im, "tex_jj_art_wabash.png")

if __name__ == "__main__":
    make_monument()
    make_addr600()
    make_foyer_welcome()
    make_schedule()
    make_oma_poster()
    make_art_sunflowers()
    make_art_landscape()
    make_art_abstract()
    make_sheet_music()
    make_bingo()
    make_nurse_sign()
    make_care_monitor()
    make_us_flag()
    make_art_garden()
    make_art_wabash()
    print("ALL 15 JOYFUL JOURNEY TEXTURES GENERATED!")
