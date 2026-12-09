"""Generate 14 crisp 2x-supersampled TrueType RGBA textures for Rank 211:
Circle Pines Cooperative (massing_house_301841609_c6c9ac4, 1000 David Ross Rd, Est. 1939)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

BID = "massing_house_301841609_c6c9ac4"
TEX_DIR = f"/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/{BID}/second_pass/textures"
os.makedirs(TEX_DIR, exist_ok=True)


def _font(size, bold=False, serif=False):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"]
        if (serif and bold) else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"]
        if serif else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _save2x(img_2x, name):
    w, h = img_2x.size
    out = img_2x.resize((w // 2, h // 2), Image.LANCZOS).convert("RGBA")
    p = os.path.join(TEX_DIR, name)
    out.save(p, "PNG")
    print(f"  TEX {name}: {out.size}")


def _draw_pine_emblem(dr, cx, cy, r, ring_col, tree_col):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ring_col, width=max(4, r // 10))
    for k, (dy, hw, hh) in enumerate([(-0.55, 0.30, 0.36), (-0.22, 0.44, 0.40), (0.14, 0.56, 0.42)]):
        top = (cx, cy + (dy - hh * 0.65) * r)
        bl = (cx - hw * r, cy + (dy + hh * 0.45) * r)
        br = (cx + hw * r, cy + (dy + hh * 0.45) * r)
        dr.polygon([top, bl, br], fill=tree_col)
    dr.rectangle([cx - 0.10 * r, cy + 0.32 * r, cx + 0.10 * r, cy + 0.68 * r], fill=(95, 62, 36, 255))


# 1. Engraved Indiana Limestone Monument Sign (Twin Brick Piers at 1000 David Ross Rd)
im = Image.new("RGBA", (1536, 1024), (212, 206, 194, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([40, 40, 1496, 984], outline=(138, 132, 120, 255), width=10)
dr.rectangle([68, 68, 1468, 956], outline=(168, 162, 150, 255), width=4)
_draw_pine_emblem(dr, 768, 225, 110, (34, 68, 138, 255), (32, 84, 52, 255))
dr.text((768, 430), "CIRCLE PINES", font=_font(132, bold=True, serif=True), fill=(46, 44, 42, 255), anchor="mm")
dr.text((768, 595), "COOPERATIVE", font=_font(104, bold=True, serif=True), fill=(34, 68, 138, 255), anchor="mm")
dr.line([(260, 695), (1276, 695)], fill=(120, 114, 104, 255), width=6)
dr.text((768, 795), "1000 DAVID ROSS ROAD  •  EST. 1939", font=_font(56, bold=True), fill=(68, 64, 58, 255), anchor="mm")
_save2x(im, "cp_monument_sign.png")

# 2. American Flag (Front Lawn Flagpole)
im = Image.new("RGBA", (1520, 800), (242, 240, 236, 255))
dr = ImageDraw.Draw(im)
sh = 800 / 13.0
for s in range(13):
    if s % 2 == 0:
        dr.rectangle([0, int(s * sh), 1520, int((s + 1) * sh)], fill=(176, 30, 42, 255))
cw, ch = int(1520 * 0.40), int(7 * sh)
dr.rectangle([0, 0, cw, ch], fill=(22, 46, 102, 255))
for r in range(9):
    cols = 6 if r % 2 == 0 else 5
    for c in range(cols):
        sx = int((c + (0.5 if r % 2 == 0 else 1.0)) * (cw / 6.0))
        sy = int((r + 0.5) * (ch / 9.0))
        dr.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(246, 246, 244, 255))
_save2x(im, "cp_american_flag.png")

# 3. Foyer Walnut & Brass Heritage Plaque
im = Image.new("RGBA", (1600, 1000), (62, 38, 24, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([38, 38, 1562, 962], outline=(204, 170, 92, 255), width=12)
dr.rectangle([64, 64, 1536, 936], outline=(165, 132, 68, 255), width=4)
_draw_pine_emblem(dr, 800, 230, 110, (214, 180, 102, 255), (48, 128, 76, 255))
dr.text((800, 420), "CIRCLE PINES COOPERATIVE", font=_font(82, bold=True, serif=True), fill=(238, 218, 162, 255), anchor="mm")
dr.text((800, 525), "PURDUE UNIVERSITY  •  FOUNDED 1939", font=_font(48, bold=True), fill=(214, 188, 128, 255), anchor="mm")
dr.line([(280, 600), (1320, 600)], fill=(198, 164, 88, 255), width=5)
dr.text((800, 700), "\"BROTHERHOOD THROUGH COOPERATION\"", font=_font(52, serif=True), fill=(245, 236, 212, 255), anchor="mm")
dr.text((800, 810), "1000 DAVID ROSS ROAD  •  WEST LAFAYETTE, INDIANA", font=_font(38), fill=(208, 188, 146, 255), anchor="mm")
_save2x(im, "cp_heritage_plaque.png")

# 4. House Composite Photo Board
im = Image.new("RGBA", (1536, 1152), (242, 238, 228, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([36, 36, 1500, 1116], outline=(34, 64, 128, 255), width=12)
dr.rectangle([60, 60, 1476, 210], fill=(28, 56, 114, 255))
dr.text((768, 118), "CIRCLE PINES COOPERATIVE", font=_font(58, bold=True, serif=True), fill=(245, 238, 218, 255), anchor="mm")
dr.text((768, 178), "PURDUE UNIVERSITY  •  2025–2026 ACTIVE MEMBERS", font=_font(32, bold=True), fill=(202, 216, 240, 255), anchor="mm")
tones = [(56, 82, 124), (72, 96, 82), (96, 68, 58), (64, 72, 92)]
for r in range(4):
    for c in range(8):
        x0 = 128 + c * 164
        y0 = 264 + r * 204
        dr.rectangle([x0, y0, x0 + 124, y0 + 150], fill=(228, 226, 220, 255), outline=(140, 134, 124, 255), width=3)
        tc = tones[(r * 3 + c) % 4]
        dr.ellipse([x0 + 36, y0 + 20, x0 + 88, y0 + 76], fill=(214, 182, 154, 255))
        dr.pieslice([x0 + 14, y0 + 78, x0 + 110, y0 + 178], 180, 360, fill=(*tc, 255))
        dr.line([(x0 + 18, y0 + 168), (x0 + 106, y0 + 168)], fill=(90, 90, 90, 255), width=4)
_save2x(im, "cp_composite_board.png")

# 5. Dining Hall Cooperative Banner
im = Image.new("RGBA", (1800, 900), (26, 56, 118, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([34, 34, 1766, 866], outline=(220, 186, 98, 255), width=12)
dr.rectangle([58, 58, 1742, 842], outline=(54, 132, 78, 255), width=6)
_draw_pine_emblem(dr, 300, 450, 175, (230, 198, 112, 255), (62, 154, 88, 255))
dr.text((1080, 300), "CIRCLE PINES", font=_font(132, bold=True, serif=True), fill=(248, 244, 232, 255), anchor="mm")
dr.text((1080, 465), "PURDUE COOPERATIVE COUNCIL", font=_font(62, bold=True), fill=(230, 198, 112, 255), anchor="mm")
dr.line([(600, 555), (1560, 555)], fill=(230, 198, 112, 255), width=6)
dr.text((1080, 665), "EST. 1939  •  1000 DAVID ROSS ROAD", font=_font(52, bold=True), fill=(212, 224, 245, 255), anchor="mm")
_save2x(im, "cp_dining_banner.png")

# 6. Kitchen & Lounge Chore & Meal Duty Board
im = Image.new("RGBA", (1600, 960), (244, 246, 248, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([0, 0, 1600, 150], fill=(28, 64, 128, 255))
dr.text((800, 76), "CIRCLE PINES  •  HOUSE DUTIES & MEAL SCHEDULE", font=_font(52, bold=True), fill=(248, 248, 250, 255), anchor="mm")
rows = [
    ("MON", "6:00 PM — Roast Chicken & Rice", "Crew A: Kitchen"),
    ("TUE", "6:00 PM — Pasta Bake & Salad", "Crew B: Dining"),
    ("WED", "6:00 PM — Taco Bar Night", "Crew C: Bath/Study"),
    ("THU", "7:30 PM — House Meeting", "Crew D: Grounds"),
    ("FRI", "5:30 PM — Courtyard Cookout", "All: Cleanup"),
]
for i, (day, meal, crew) in enumerate(rows):
    y = 215 + i * 140
    dr.line([(60, y + 102), (1540, y + 102)], fill=(208, 214, 222, 255), width=3)
    dr.rectangle([60, y - 10, 200, y + 72], fill=(40, 108, 66, 255))
    dr.text((130, y + 32), day, font=_font(42, bold=True), fill=(250, 250, 250, 255), anchor="mm")
    dr.text((235, y + 32), meal, font=_font(36, bold=True), fill=(36, 42, 52, 255), anchor="lm")
    dr.text((1080, y + 32), crew, font=_font(34, bold=True), fill=(34, 72, 134, 255), anchor="lm")
_save2x(im, "cp_chore_board.png")

# 7. Academic Study Commons Whiteboard
im = Image.new("RGBA", (1600, 960), (246, 247, 249, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([0, 0, 1600, 140], fill=(32, 86, 54, 255))
dr.text((800, 70), "CIRCLE PINES ACADEMIC STUDY COMMONS", font=_font(54, bold=True), fill=(250, 250, 250, 255), anchor="mm")
lines = [
    "QUIET HOURS: SUN–THU 8:00 PM – 8:00 AM",
    "MON 7:00 PM  —  MA 261 Multivariable Calculus Group",
    "TUE 7:30 PM  —  ME 200 Thermodynamics & Statics",
    "WED 8:00 PM  —  CS 159 / ECE 20001 Lab Prep",
    "THU 7:00 PM  —  CHM 115 & PHYS 172 Review",
]
for i, ln in enumerate(lines):
    y = 235 + i * 138
    col = (164, 34, 38, 255) if i == 0 else (38, 44, 54, 255)
    dr.text((84, y), ln, font=_font(42, bold=(i == 0)), fill=col, anchor="lm")
    dr.line([(84, y + 66), (1516, y + 66)], fill=(212, 218, 224, 255), width=3)
_save2x(im, "cp_study_whiteboard.png")

# 8. Open Laptop Brightspace UI
im = Image.new("RGBA", (1024, 640), (244, 246, 250, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([0, 0, 1024, 96], fill=(28, 32, 38, 255))
dr.rectangle([0, 96, 1024, 112], fill=(206, 184, 136, 255))
dr.text((40, 48), "PURDUE BRIGHTSPACE  •  ENGINEERING LAB", font=_font(34, bold=True), fill=(244, 236, 210, 255), anchor="lm")
dr.rectangle([40, 150, 560, 580], fill=(255, 255, 255, 255), outline=(205, 210, 218, 255), width=4)
for k in range(7):
    dr.rectangle([72, 190 + k * 50, 510 - (k % 3) * 65, 214 + k * 50], fill=(92, 102, 118, 255))
dr.rectangle([600, 150, 984, 580], fill=(255, 255, 255, 255), outline=(205, 210, 218, 255), width=4)
bars = [190, 265, 320, 245, 360]
for i, bh in enumerate(bars):
    bx = 640 + i * 64
    dr.rectangle([bx, 540 - bh, bx + 44, 540], fill=((36, 78, 148, 255) if i % 2 == 0 else (48, 128, 76, 255)))
_save2x(im, "cp_laptop_ui.png")

# 9. Lounge Smart TV Display
im = Image.new("RGBA", (1600, 900), (18, 24, 34, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([36, 36, 1564, 170], fill=(26, 56, 114, 255))
dr.text((800, 103), "CIRCLE PINES COOPERATIVE  •  1000 DAVID ROSS RD", font=_font(48, bold=True), fill=(248, 244, 230, 255), anchor="mm")
dr.rectangle([60, 210, 760, 840], fill=(28, 38, 52, 255), outline=(206, 184, 136, 255), width=6)
dr.text((410, 290), "PURDUE INTRAMURALS", font=_font(44, bold=True), fill=(224, 196, 126, 255), anchor="mm")
dr.text((410, 440), "FLAG FOOTBALL • THU 6 PM", font=_font(36, bold=True), fill=(235, 240, 248, 255), anchor="mm")
dr.text((410, 540), "CO-OP BASKETBALL • SAT 2 PM", font=_font(36, bold=True), fill=(235, 240, 248, 255), anchor="mm")
dr.text((410, 640), "GRAND PRIX KART WORKDAY", font=_font(36, bold=True), fill=(120, 210, 148, 255), anchor="mm")
dr.rectangle([820, 210, 1540, 840], fill=(28, 52, 38, 255), outline=(104, 178, 126, 255), width=6)
_draw_pine_emblem(dr, 1180, 470, 180, (230, 198, 112, 255), (72, 168, 98, 255))
dr.text((1180, 735), "EST. 1939  •  BOILER UP!", font=_font(44, bold=True), fill=(244, 236, 206, 255), anchor="mm")
_save2x(im, "cp_tv_screen.png")

# 10. Framed Purdue Bell Tower Architectural Print
im = Image.new("RGBA", (1024, 1280), (242, 238, 228, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([50, 50, 974, 1230], outline=(168, 144, 96, 255), width=8)
dr.rectangle([90, 90, 934, 980], fill=(214, 228, 242, 255))
dr.rectangle([90, 820, 934, 980], fill=(78, 122, 68, 255))
# Stylized Purdue Bell Tower silhouette
dr.rectangle([430, 310, 594, 860], fill=(142, 58, 42, 255))
dr.rectangle([416, 290, 608, 330], fill=(218, 210, 194, 255))
dr.rectangle([456, 360, 568, 460], fill=(236, 232, 220, 255))
dr.polygon([(512, 150), (416, 290), (608, 290)], fill=(64, 68, 72, 255))
dr.text((512, 1070), "PURDUE UNIVERSITY", font=_font(54, bold=True, serif=True), fill=(46, 42, 38, 255), anchor="mm")
dr.text((512, 1148), "CIRCLE PINES  •  WEST LAFAYETTE", font=_font(36, bold=True), fill=(36, 70, 132, 255), anchor="mm")
_save2x(im, "cp_purdue_art.png")

# 11. Suite Wall Art Pennant Print
im = Image.new("RGBA", (1024, 1024), (244, 240, 232, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([46, 46, 978, 978], outline=(34, 68, 134, 255), width=10)
_draw_pine_emblem(dr, 512, 390, 210, (34, 68, 134, 255), (42, 114, 68, 255))
dr.text((512, 710), "CIRCLE PINES", font=_font(82, bold=True, serif=True), fill=(32, 58, 116, 255), anchor="mm")
dr.text((512, 825), "PURDUE COOPERATIVE  •  EST. 1939", font=_font(38, bold=True), fill=(52, 104, 68, 255), anchor="mm")
_save2x(im, "cp_pennant_art.png")

# 12. Woven Mid-Century Geometric Living Room Rug
im = Image.new("RGBA", (1280, 1024), (228, 222, 206, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([38, 38, 1242, 986], outline=(30, 62, 118, 255), width=36)
dr.rectangle([94, 94, 1186, 930], outline=(42, 104, 68, 255), width=14)
dr.rectangle([136, 136, 1144, 888], fill=(236, 231, 218, 255), outline=(186, 152, 82, 255), width=8)
for k in range(3):
    rx, ry = 360 - k * 90, 260 - k * 65
    col = [(30, 62, 118, 255), (42, 104, 68, 255), (186, 152, 82, 255)][k]
    dr.polygon([(640, 512 - ry), (640 + rx, 512), (640, 512 + ry), (640 - rx, 512)], outline=col, width=16)
_save2x(im, "cp_lounge_rug.png")

# 13. Green EXIT Sign
im = Image.new("RGBA", (640, 256), (235, 238, 240, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([18, 18, 622, 238], fill=(18, 146, 68, 255), outline=(220, 224, 228, 255), width=10)
dr.text((320, 128), "EXIT", font=_font(148, bold=True), fill=(252, 255, 252, 255), anchor="mm")
_save2x(im, "cp_exit_sign.png")

# 14. Suite Door Plaque
im = Image.new("RGBA", (512, 320), (198, 166, 92, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([18, 18, 494, 302], fill=(28, 48, 86, 255), outline=(228, 198, 122, 255), width=10)
dr.text((256, 112), "CIRCLE PINES", font=_font(38, bold=True), fill=(228, 198, 122, 255), anchor="mm")
dr.text((256, 212), "SUITE 204", font=_font(72, bold=True), fill=(248, 246, 240, 255), anchor="mm")
_save2x(im, "cp_room_plaque.png")

# 15. Unique 2F Clerestory Lounge 'House Meetings & Events' Board (distinct from Kitchen Chore Board!)
im = Image.new("RGBA", (1600, 960), (245, 244, 240, 255))
dr = ImageDraw.Draw(im)
dr.rectangle([0, 0, 1600, 150], fill=(32, 86, 54, 255))
dr.text((800, 76), "CIRCLE PINES  •  HOUSE MEETINGS & EVENTS", font=_font(52, bold=True), fill=(248, 246, 238, 255), anchor="mm")
evts = [
    ("SUN 8:00 PM", "Weekly Chapter House Meeting", "1F Living Room"),
    ("TUE 6:30 PM", "Purdue Cooperative Council Delegates", "Stewart Center"),
    ("THU 7:00 PM", "Grand Prix Kart Chassis Workshop", "Garage Bay"),
    ("FRI 5:30 PM", "Sister House Cookout & Volleyball", "East Courtyard"),
    ("SAT 1:00 PM", "Alumni Tailgate & Ross-Ade March", "1000 David Ross"),
]
for i, (tm, title, loc) in enumerate(evts):
    y = 215 + i * 140
    dr.line([(60, y + 102), (1540, y + 102)], fill=(208, 212, 218, 255), width=3)
    dr.rectangle([60, y - 10, 340, y + 72], fill=(28, 62, 124, 255))
    dr.text((200, y + 32), tm, font=_font(34, bold=True), fill=(250, 250, 250, 255), anchor="mm")
    dr.text((375, y + 32), title, font=_font(36, bold=True), fill=(36, 42, 52, 255), anchor="lm")
    dr.text((1170, y + 32), loc, font=_font(34, bold=True), fill=(36, 92, 58, 255), anchor="lm")
_save2x(im, "cp_meetings_board.png")

# 16. Two-Page Printed 'HAIL PURDUE!' Piano Sheet Music
im = Image.new("RGBA", (1024, 720), (248, 244, 234, 255))
dr = ImageDraw.Draw(im)
dr.line([(512, 24), (512, 696)], fill=(180, 174, 162, 255), width=6)
for page_x in (256, 768):
    dr.text((page_x, 66), "HAIL PURDUE!", font=_font(36, bold=True, serif=True), fill=(32, 30, 28, 255), anchor="mm")
    for st in range(4):
        sy = 140 + st * 140
        for ln in range(5):
            dr.line([(page_x - 200, sy + ln * 14), (page_x + 200, sy + ln * 14)], fill=(64, 62, 58, 255), width=2)
        for nk in range(7):
            nx = page_x - 165 + nk * 54
            ny = sy + ((nk * 3 + st * 2) % 5) * 14
            dr.ellipse([nx - 8, ny - 6, nx + 8, ny + 6], fill=(28, 26, 24, 255))
            dr.line([(nx + 7, ny), (nx + 7, ny - 36)], fill=(28, 26, 24, 255), width=3)
_save2x(im, "cp_sheet_music.png")

print("ALL 16 CIRCLE PINES TEXTURES GENERATED SUCCESSFULLY!")
