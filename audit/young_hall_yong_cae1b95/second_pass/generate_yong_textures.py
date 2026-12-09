"""Generate crisp high-resolution RGBA architectural textures for Ernest C. Young Hall (YONG).
All generated PNGs are packed directly inside modular/buildings/massing_young_hall_yong_cae1b95.blend.
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join("audit", "massing_young_hall_yong_cae1b95", "second_pass", "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/mnt/c/Windows/Fonts/arialbd.ttf" if bold else "/mnt/c/Windows/Fonts/arial.ttf",
        "/mnt/c/Windows/Fonts/segoeuib.ttf" if bold else "/mnt/c/Windows/Fonts/segoeui.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def load_serif(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/mnt/c/Windows/Fonts/georgiab.ttf" if bold else "/mnt/c/Windows/Fonts/georgia.ttf",
        "/mnt/c/Windows/Fonts/timesbd.ttf" if bold else "/mnt/c/Windows/Fonts/times.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return load_font(size, bold=bold)


def draw_centered(draw, text, cx, y, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)


# 1. Exterior brushed-silver 'YOUNG HALL' lettering on transparent alpha (matches purdue_young_hall_facade_reference.jpg!)
W, H = 1600, 320
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(im)
f_ext = load_font(168, bold=True)
# Subtle drop shadow for depth on red stack-bond brick
draw_centered(dr, "YOUNG HALL", W // 2 + 5, 72, f_ext, (22, 16, 14, 150))
draw_centered(dr, "YOUNG HALL", W // 2, 66, f_ext, (226, 229, 234, 255))
im.save(os.path.join(OUT_DIR, "YONG_ExtSign_Tex.png"))

# 2. Main Lobby Architectural Feature Wall Plaque (Black Slate + Purdue Old Gold)
W, H = 1600, 640
im = Image.new("RGBA", (W, H), (24, 25, 28, 255))
dr = ImageDraw.Draw(im)
gold = (207, 185, 145, 255)
gold_hi = (228, 208, 165, 255)
cream = (242, 240, 234, 255)
# Double architectural border
dr.rectangle([24, 24, W - 24, H - 24], outline=gold, width=6)
dr.rectangle([42, 42, W - 42, H - 42], outline=(95, 86, 68, 255), width=2)
draw_centered(dr, "PURDUE UNIVERSITY", W // 2, 92, load_font(54, bold=True), gold)
dr.line([360, 178, W - 360, 178], fill=gold, width=4)
draw_centered(dr, "ERNEST C. YOUNG HALL", W // 2, 220, load_serif(102, bold=True), cream)
draw_centered(dr, "155 S. GRANT STREET  •  WEST LAFAYETTE, INDIANA", W // 2, 375, load_font(42, bold=False), gold_hi)
dr.line([480, 462, W - 480, 462], fill=(115, 102, 78, 255), width=3)
draw_centered(dr, "THE GRADUATE SCHOOL  •  STUDENT SERVICES  •  ACADEMIC ADVISING", W // 2, 500, load_font(34, bold=True), (200, 200, 196, 255))
im.save(os.path.join(OUT_DIR, "YONG_LobbySign_Tex.png"))

# 3. Illuminated Lobby & Elevator Directory (Floors 1-10)
W, H = 1024, 1440
im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([22, 22, W - 22, H - 22], outline=gold, width=6)
dr.rectangle([38, 38, W - 38, 175], fill=(38, 36, 32, 255))
draw_centered(dr, "BUILDING DIRECTORY", W // 2, 62, load_font(52, bold=True), gold_hi)
draw_centered(dr, "ERNEST C. YOUNG HALL (YONG)", W // 2, 128, load_font(28, bold=False), cream)
rows = [
    ("10", "Executive Conference Center & Administrative Suites"),
    ("09", "Graduate Program Administration & Seminar Rooms"),
    ("08", "Vice Provost for Graduate Students (OGSPS) & OIGP"),
    ("07", "University Undergraduate Academic Advising Admin"),
    ("06", "Exploratory Studies & HHS Student Services Advising"),
    ("05", "Study Abroad & International Students & Scholars (ISS)"),
    ("04", "Ethics & Compliance (VPEC) • Civil Rights • Title IX"),
    ("03", "Student Success & Academic Support Suites"),
    ("02", "Pre-Professional Advising Center & Lounge"),
    ("01", "Main Lobby • Disability Resource Ctr (105) • Grad School"),
]
f_num = load_font(42, bold=True)
f_txt = load_font(26, bold=False)
y0 = 215
step = 114
for i, (fl, label) in enumerate(rows):
    y = y0 + i * step
    if i % 2 == 0:
        dr.rectangle([48, y - 10, W - 48, y + step - 20], fill=(30, 33, 38, 255))
    dr.rectangle([62, y + 6, 152, y + 76], fill=gold)
    draw_centered(dr, fl, 107, y + 18, f_num, (20, 20, 22, 255))
    dr.text((178, y + 25), label, font=f_txt, fill=cream)
dr.line([60, H - 68, W - 60, H - 68], fill=gold, width=3)
draw_centered(dr, "RESTROOMS & STAIRWELLS LOCATED NORTH & SOUTH CORES", W // 2, H - 54, load_font(22, bold=True), gold)
im.save(os.path.join(OUT_DIR, "YONG_Directory_Tex.png"))

# 4. Mid-Century Modern Purdue Architectural Artwork (for Conference Rooms & Suites)
W, H = 1280, 800
im = Image.new("RGBA", (W, H), (236, 232, 224, 255))
dr = ImageDraw.Draw(im)
# Clean modern geometric architectural composition echoing Young Hall's seafoam, limestone, brick & Purdue gold!
dr.rectangle([50, 50, W - 50, H - 50], fill=(244, 241, 235, 255), outline=(185, 178, 165, 255), width=4)
# Stylized seafoam curtain-wall grid bars + Purdue gold & brick accents
dr.rectangle([110, 120, 560, 680], fill=(176, 208, 202, 255))
for gx in range(110, 561, 90):
    dr.line([gx, 120, gx, 680], fill=(238, 238, 236, 255), width=6)
for gy in range(120, 681, 80):
    dr.line([110, gy, 560, gy], fill=(238, 238, 236, 255), width=5)
# Dark tinted window rectangles
for gx in (200, 380):
    for gy in (200, 360, 520):
        dr.rectangle([gx + 6, gy + 6, gx + 84, gy + 74], fill=(42, 54, 62, 255))
# Warm Indiana limestone vertical tower block + gold sun disc + stack-bond terracotta accent
dr.rectangle([610, 120, 830, 680], fill=(214, 203, 182, 255))
dr.ellipse([890, 160, 1140, 410], fill=(207, 185, 145, 255))
dr.rectangle([890, 470, 1170, 680], fill=(138, 66, 48, 255))
for by in range(470, 681, 30):
    dr.line([890, by, 1170, by], fill=(220, 212, 200, 255), width=3)
for bx in range(890, 1171, 70):
    dr.line([bx, 470, bx, 680], fill=(220, 212, 200, 255), width=3)
im.save(os.path.join(OUT_DIR, "YONG_CampusArt_Tex.png"))

print("Generated 4 crisp RGBA textures in", OUT_DIR)
