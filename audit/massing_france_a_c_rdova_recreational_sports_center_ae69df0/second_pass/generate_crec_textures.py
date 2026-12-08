"""Generate 10 self-contained packed RGBA signage, mural & graphics PNGs for CoRec (CREC)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_france_a_c_rdova_recreational_sports_center_ae69df0/second_pass/textures")
OUT.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    except Exception:
        return ImageFont.load_default()


def draw_centered(dr, box, text, fnt, fill):
    x0, y0, x1, y1 = box
    bb = dr.textbbox((0, 0), text, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dr.text((x0 + (x1 - x0 - tw) / 2 - bb[0], y0 + (y1 - y0 - th) / 2 - bb[1]), text, font=fnt, fill=fill)


# 1. East Entrance Silver Canopy Lettering — exact 16:1 aspect matching 12.80m x 0.80m fascia, bold high-contrast charcoal!
im = Image.new("RGBA", (2560, 160), (186, 190, 195, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([0, 0, 2560, 8], fill=(142, 146, 152, 255))
dr.rectangle([0, 152, 2560, 160], fill=(128, 132, 138, 255))
draw_centered(dr, (48, 14, 2512, 146), "FRANCE A. CÓRDOVA RECREATIONAL SPORTS CENTER", font(78, True), (16, 18, 22, 255))
im.save(OUT / "crec_canopy_sign_east.png")

# 2. West Roundabout Entrance Dark Canopy Lettering — exact 16:1 aspect matching 10.80m x 0.68m fascia!
im = Image.new("RGBA", (2560, 160), (26, 30, 36, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([0, 0, 2560, 10], fill=(182, 186, 192, 255))
dr.rectangle([0, 150, 2560, 160], fill=(182, 186, 192, 255))
draw_centered(dr, (48, 14, 2512, 146), "FRANCE A. CÓRDOVA RECREATIONAL SPORTS CENTER", font(78, True), (244, 246, 248, 255))
im.save(OUT / "crec_canopy_sign_west.png")

# 3. SE Brick Wall Iconic Purdue "PERSISTENTLY PURSUING GIANT LEAPS" Architectural Banner Mural (sv_04 — refined modern athletic graphic!)
im = Image.new("RGBA", (1024, 840), (24, 28, 34, 255))
dr = ImageDraw.Draw(im)
# Dynamic multi-tone faceted slate & Purdue Old Gold geometric architectural pinnacle graphic on left half
dr.polygon([(0, 0), (540, 0), (340, 840), (0, 840)], fill=(38, 46, 58, 255))
dr.polygon([(0, 840), (145, 220), (365, 520), (495, 160), (545, 840)], fill=(52, 62, 76, 255))
dr.polygon([(0, 840), (145, 220), (255, 370), (165, 840)], fill=(70, 82, 98, 255))
dr.polygon([(275, 840), (495, 160), (520, 840)], fill=(62, 74, 88, 255))
# Crisp Purdue Old Gold dynamic upward ascent beams & diagonal accent bands
dr.polygon([(55, 840), (475, 115), (508, 115), (118, 840)], fill=(207, 185, 145, 255))
dr.polygon([(145, 840), (495, 240), (512, 240), (178, 840)], fill=(168, 142, 96, 255))
# Subtle gold geometric Purdue "P" emblem badge at top-left
dr.rectangle([48, 48, 178, 178], fill=(20, 22, 26, 255), outline=(207, 185, 145, 255), width=6)
draw_centered(dr, (54, 52, 172, 172), "P", font(92, True), (207, 185, 145, 255))
# Gold horizontal framing rules & bold Purdue Giant Leaps typography on right half
dr.rectangle([545, 165, 960, 173], fill=(207, 185, 145, 255))
dr.text((548, 200), "PERSISTENTLY", font=font(46, True), fill=(228, 232, 238, 255))
dr.text((548, 260), "PURSUING", font=font(46, True), fill=(228, 232, 238, 255))
dr.text((542, 336), "GIANT", font=font(118, True), fill=(250, 250, 252, 255))
dr.text((542, 466), "LEAPS", font=font(118, True), fill=(207, 185, 145, 255))
dr.rectangle([545, 616, 960, 626], fill=(207, 185, 145, 255))
dr.text((548, 650), "PURDUE UNIVERSITY", font=font(34, True), fill=(207, 185, 145, 255))
dr.text((548, 700), "RECREATION & WELLNESS", font=font(24, True), fill=(176, 182, 192, 255))
im.save(OUT / "crec_giant_leaps_mural.png")

# 4. Atrium Welcome Reception Plaque
im = Image.new("RGBA", (1536, 384), (24, 24, 26, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([18, 18, 1518, 366], outline=(207, 185, 145, 255), width=8)
dr.rectangle([34, 34, 1502, 350], outline=(160, 136, 92, 255), width=3)
draw_centered(dr, (64, 58, 1472, 224), "PURDUE RECREATION & WELLNESS", font(66, True), (245, 242, 235, 255))
draw_centered(dr, (64, 228, 1472, 326), "FRANCE A. CÓRDOVA RECREATIONAL SPORTS CENTER  •  COREC", font(34, True), (207, 185, 145, 255))
im.save(OUT / "crec_atrium_welcome.png")

# 5. Boiler Bistro / Freshens Menu Board (generous 48px margins)
im = Image.new("RGBA", (1280, 720), (26, 30, 36, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([48, 36, 1232, 130], fill=(207, 185, 145, 255))
draw_centered(dr, (56, 40, 1224, 126), "BOILER BISTRO  •  FRESHENS SMOOTHIES & FUEL", font(40, True), (20, 22, 26, 255))
cols = [
    ("PROTEIN SMOOTHIES", (68, 155), (195, 145, 58, 255), ["• Boilermaker Berry Blast   $6.50", "• Mango Pineapple Refresher $6.25", "• Chocolate Peanut Butter   $6.95", "• Matcha Green Power        $6.75"]),
    ("FRESH WRAPS & BOWLS", (664, 155), (65, 148, 118, 255), ["• Southwest Chicken Rice    $8.95", "• Mediterranean Quinoa Bowl $8.50", "• Turkey Avocado Flatbread  $8.25", "• Greek Yogurt Parfait      $5.50"]),
]
for title, (x0, y0), hcol, items in cols:
    dr.rectangle([x0, y0, x0 + 548, y0 + 62], fill=hcol)
    draw_centered(dr, (x0 + 8, y0 + 4, x0 + 540, y0 + 58), title, font(30, True), (255, 255, 255, 255))
    dr.rectangle([x0, y0 + 62, x0 + 548, y0 + 490], fill=(36, 42, 50, 255), outline=(85, 92, 102, 255), width=2)
    for idx, line in enumerate(items):
        dr.text((x0 + 24, y0 + 96 + idx * 88), line, font=font(27, False), fill=(238, 240, 244, 255))
im.save(OUT / "crec_bistro_menu.png")

# 6. Climbing Pinnacle Sign
im = Image.new("RGBA", (1280, 384), (32, 36, 42, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([16, 16, 1264, 368], outline=(207, 185, 145, 255), width=8)
draw_centered(dr, (48, 48, 1232, 210), "THE PINNACLE", font(88, True), (207, 185, 145, 255))
draw_centered(dr, (48, 224, 1232, 330), "55-FOOT CLIMBING WALL  •  BOULDERING  •  OUTDOOR ADVENTURES", font(30, True), (240, 242, 246, 255))
im.save(OUT / "crec_climb_sign.png")

# 7. Multi-Level CoRec Facility Directory (48px side margins)
im = Image.new("RGBA", (1024, 1024), (245, 242, 236, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([48, 48, 976, 178], fill=(24, 26, 30, 255))
draw_centered(dr, (64, 56, 960, 170), "COREC FACILITY DIRECTORY", font(52, True), (207, 185, 145, 255))
levels = [
    ("LEVEL 1 — MAIN CONCOURSE", ["• East & West Entrances • Member Services", "• Gold & Black Gyms (4 Hardwood Courts)", "• Feature Gym • Multi-Activity Court (MAC)", "• 55-ft Climbing Pinnacle & Bouldering Wall", "• Boiler Bistro • Locker Rooms & Aquatics Link"]),
    ("LEVEL 2 — FITNESS & WELLNESS", ["• SE Cardio & Strength Decks (Jischke View)", "• Wellness Suite & Demonstration Kitchen", "• Group-X Fitness Studios • Administration"]),
    ("LEVEL 3 — TRACK & UPPER GYM", ["• Elevated Atrium Jogging Track (9.5 laps/mi)", "• Upper Gymnasium (3 Courts) • Upper Track"]),
]
cy = 212
for lhdr, bullets in levels:
    dr.rectangle([56, cy, 968, cy + 56], fill=(207, 185, 145, 255))
    dr.text((78, cy + 10), lhdr, font=font(30, True), fill=(24, 24, 26, 255))
    cy += 72
    for b in bullets:
        dr.text((84, cy), b, font=font(27, False), fill=(36, 38, 44, 255))
        cy += 42
    cy += 22
im.save(OUT / "crec_directory.png")

# 8. Center-Court Purdue Boilermaker "P" Hardwood Decal
im = Image.new("RGBA", (512, 512), (186, 134, 72, 255))
dr = ImageDraw.Draw(im)
dr.ellipse([24, 24, 488, 488], fill=(28, 28, 30, 255), outline=(207, 185, 145, 255), width=18)
dr.ellipse([54, 54, 458, 458], fill=(186, 134, 72, 255), outline=(207, 185, 145, 255), width=10)
draw_centered(dr, (80, 72, 432, 432), "P", font(310, True), (24, 24, 26, 255))
im.save(OUT / "crec_court_logo.png")

# 9. Recreation Live TV Display
im = Image.new("RGBA", (1280, 720), (18, 22, 28, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([48, 44, 1232, 136], fill=(207, 185, 145, 255))
draw_centered(dr, (60, 50, 1220, 130), "PURDUE RECWELL  •  TODAY AT THE COREC", font(40, True), (20, 22, 26, 255))
dr.rectangle([64, 172, 620, 650], fill=(32, 42, 54, 255), outline=(207, 185, 145, 255), width=4)
draw_centered(dr, (80, 196, 604, 270), "INTRAMURAL FINALS", font(36, True), (207, 185, 145, 255))
draw_centered(dr, (80, 290, 604, 410), "FEATURE GYM  •  7:00 PM", font(34, True), (255, 255, 255, 255))
draw_centered(dr, (80, 430, 604, 520), "GOLD COURTS  5v5 BASKETBALL", font(28, False), (210, 218, 226, 255))
draw_centered(dr, (80, 535, 604, 610), "PINNACLE OPEN CLIMB  2–10 PM", font(28, False), (210, 218, 226, 255))
dr.rectangle([660, 172, 1216, 650], fill=(28, 36, 46, 255), outline=(140, 148, 160, 255), width=4)
draw_centered(dr, (676, 196, 1200, 270), "GROUP-X SCHEDULE", font(36, True), (207, 185, 145, 255))
for i, ln in enumerate(["• 12:15 PM  Power Cycle Studio", "•  4:30 PM  HIIT Conditioning", "•  5:30 PM  Vinyasa Flow Yoga", "•  6:30 PM  Core & Mobility"]):
    dr.text((700, 305 + i * 76), ln, font=font(28, False), fill=(235, 238, 242, 255))
im.save(OUT / "crec_tv_sports.png")

# 10. Wellness Suite Accent Wall Graphic
im = Image.new("RGBA", (1280, 640), (34, 44, 56, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([28, 28, 1252, 612], outline=(207, 185, 145, 255), width=8)
draw_centered(dr, (64, 120, 1216, 330), "MOVE  •  NOURISH  •  THRIVE", font(66, True), (245, 242, 236, 255))
draw_centered(dr, (64, 340, 1216, 460), "PURDUE RECREATION & WELLNESS  •  LEED GOLD", font(36, True), (207, 185, 145, 255))
im.save(OUT / "crec_wellness_art.png")

print("GENERATED 10 CoRec RGBA TEXTURES IN:", OUT)
