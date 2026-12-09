"""Generate crisp packed RGBA textures for Rank 181 Hull AAMB Complex."""
from __future__ import annotations
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "textures"
OUT.mkdir(parents=True, exist_ok=True)


def font(size: int, bold: bool = True, italic: bool = False):
    cands = []
    if bold and italic:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    elif bold:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    else:
        cands += ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    for c in cands:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def ctext(draw, xy, text, fnt, fill, stroke_w=0, stroke_fill=None):
    bb = draw.textbbox((0, 0), text, font=fnt, stroke_width=stroke_w)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = xy[0] - tw / 2 - bb[0]
    y = xy[1] - th / 2 - bb[1]
    draw.text((x, y), text, font=fnt, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def gen_aamb_medallion():
    """Giant South-wall oval Purdue 'All-American' Marching Band crest medallion (exact match to GSV!)."""
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Outer dark charcoal oval plaque w/ Old Gold double-crescent border (matching gsv_hull_sw_third_far_zoom.jpg!)
    d.ellipse([54, 140, W - 54, H - 108], fill=(34, 37, 42, 255), outline=(196, 166, 98, 255), width=22)
    # Bold Old Gold left-sweeping crescent swoosh
    d.arc([78, 164, W - 120, H - 132], start=110, end=255, fill=(214, 186, 114, 255), width=34)
    d.arc([120, 196, W - 160, H - 164], start=118, end=248, fill=(242, 232, 200, 255), width=12)
    # Center red-white-and-blue American shield
    sx0, sy0, sx1, sy1 = W // 2 - 225, 290, W // 2 + 225, 815
    shield = [
        (sx0, sy0), (sx1, sy0),
        (sx1, sy0 + 275),
        (W // 2 + 165, sy0 + 410),
        (W // 2, sy1),
        (W // 2 - 165, sy0 + 410),
        (sx0, sy0 + 275),
    ]
    # Clip stripes onto a temp layer
    sh_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh_mask).polygon(shield, fill=255)
    sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_layer)
    # 9 vertical red/white stripes below blue chief
    n_st = 9
    sw = (sx1 - sx0) / n_st
    for i in range(n_st):
        col = (196, 36, 44, 255) if i % 2 == 0 else (246, 246, 248, 255)
        sd.rectangle([int(sx0 + i * sw), sy0 + 135, int(sx0 + (i + 1) * sw + 2), sy1 + 10], fill=col)
    # Navy blue star chief
    sd.rectangle([sx0, sy0, sx1, sy0 + 140], fill=(22, 44, 108, 255))
    # 2 rows of crisp white 5-point stars
    for ry, cols in ((sy0 + 46, 6), (sy0 + 100, 5)):
        for k in range(cols):
            cx = sx0 + (sx1 - sx0) * (k + 0.5) / cols
            pts = []
            for j in range(10):
                ang = math.radians(-90 + j * 36)
                rr = 17 if j % 2 == 0 else 7
                pts.append((cx + rr * math.cos(ang), ry + rr * math.sin(ang)))
            sd.polygon(pts, fill=(250, 250, 252, 255))
    im.paste(sh_layer, (0, 0), sh_mask)
    d.polygon(shield, outline=(218, 192, 126, 255), width=10)
    # Bold white PURDUE arched header on top
    ctext(d, (W // 2, 212), "PURDUE", font(162, bold=True), (250, 250, 252, 255), stroke_w=8, stroke_fill=(24, 26, 30, 255))
    # Sweeping Old Gold italic 'All-American' banner across the shield
    ctext(d, (W // 2 + 12, 540), "All-American", font(168, bold=True, italic=True), (228, 200, 126, 255), stroke_w=10, stroke_fill=(22, 24, 28, 255))
    # Crisp white MARCHING BAND below oval
    ctext(d, (W // 2, 932), "MARCHING BAND", font(78, bold=True), (245, 246, 248, 255), stroke_w=5, stroke_fill=(24, 26, 30, 255))
    im.save(OUT / "hull_aamb_medallion.png")


def gen_worlds_largest_drum():
    """Purdue 'World's Largest Drum' circular drumhead texture."""
    S = 1024
    im = Image.new("RGBA", (S, S), (242, 236, 218, 255))
    d = ImageDraw.Draw(im)
    # Concentric black & Old Gold hoops
    d.ellipse([24, 24, S - 24, S - 24], fill=(244, 238, 220, 255), outline=(24, 24, 26, 255), width=26)
    d.ellipse([64, 64, S - 64, S - 64], outline=(196, 162, 82, 255), width=18)
    d.ellipse([96, 96, S - 96, S - 96], outline=(28, 28, 30, 255), width=6)
    # Bold Purdue Drum lettering (strictly inside concentric hoops!)
    ctext(d, (S // 2, 275), "PURDUE", font(112, bold=True), (20, 20, 22, 255), stroke_w=4, stroke_fill=(196, 162, 82, 255))
    ctext(d, (S // 2, 392), "ALL-AMERICAN", font(62, bold=True, italic=True), (168, 134, 52, 255))
    ctext(d, (S // 2, 474), "MARCHING BAND", font(58, bold=True), (24, 24, 28, 255))
    # Old Gold Purdue divider bar
    d.rectangle([S // 2 - 250, 536, S // 2 + 250, 550], fill=(196, 162, 82, 255))
    ctext(d, (S // 2, 636), "WORLD'S LARGEST DRUM", font(44, bold=True), (24, 24, 28, 255))
    ctext(d, (S // 2, 725), "EST. 1921 • WEST LAFAYETTE", font(34, bold=True), (110, 92, 48, 255))
    im.save(OUT / "hull_worlds_largest_drum.png")


def gen_donor_plaque():
    """Brushed bronze & black dedication plaque for Bob & Trudy Hull."""
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (24, 22, 20, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, W - 16, H - 16], outline=(204, 172, 96, 255), width=10)
    d.rectangle([34, 34, W - 34, H - 34], outline=(146, 118, 62, 255), width=4)
    ctext(d, (W // 2, 108), "PURDUE UNIVERSITY BANDS & ORCHESTRAS", font(34, bold=True), (214, 184, 108, 255))
    d.rectangle([140, 148, W - 140, 154], fill=(196, 164, 88, 255))
    ctext(d, (W // 2, 232), "BOB & TRUDY HULL", font(76, bold=True), (246, 238, 214, 255))
    ctext(d, (W // 2, 326), "\"ALL-AMERICAN\"", font(58, bold=True, italic=True), (222, 192, 116, 255))
    ctext(d, (W // 2, 408), "MARCHING BAND COMPLEX", font(56, bold=True), (246, 238, 214, 255))
    d.rectangle([210, 466, W - 210, 470], fill=(166, 138, 72, 255))
    ctext(d, (W // 2, 535), "1252 THIRD STREET • DEDICATED 2021", font(32, bold=True), (196, 174, 120, 255))
    im.save(OUT / "hull_donor_plaque.png")


def gen_trec_portal_sign():
    """Overhead directional portal sign to TREC Indoor Turf Arena."""
    W, H = 1024, 256
    im = Image.new("RGBA", (W, H), (24, 26, 30, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], outline=(204, 172, 92, 255), width=8)
    d.rectangle([10, 10, W - 10, 32], fill=(204, 172, 92, 255))
    ctext(d, (W // 2, 138), "TREC INDOOR TURF ARENA  ->", font(54, bold=True), (248, 246, 238, 255))
    im.save(OUT / "hull_trec_portal_sign.png")


def gen_drill_monitor():
    """Pyware-style Hull Field marching band drill formation UI for Director's Office monitors."""
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (22, 25, 32, 255))
    d = ImageDraw.Draw(im)
    # Top toolbar
    d.rectangle([0, 0, W, 56], fill=(34, 38, 48, 255))
    d.text((20, 14), "PURDUE AAMB DRILL DESIGNER — HULL FIELD SET #14 (PREGAME BLOCK P)", font=font(22, bold=True), fill=(224, 194, 114, 255))
    # Dark turf football field canvas
    fx0, fy0, fx1, fy1 = 44, 82, 740, 560
    d.rectangle([fx0, fy0, fx1, fy1], fill=(32, 46, 38, 255), outline=(220, 224, 228, 255), width=3)
    # Yard lines (10..50..10)
    for k in range(1, 10):
        x = int(fx0 + (fx1 - fx0) * k / 10)
        d.line([(x, fy0), (x, fy1)], fill=(195, 205, 200, 255), width=2)
    for y in (fy0 + 150, fy1 - 150):
        for x in range(fx0 + 14, fx1 - 10, 18):
            d.line([(x, y), (x + 8, y)], fill=(180, 190, 185, 255), width=2)
    # Golden marcher dots forming a crisp Block P + flanking arcs on the 50-yd line!
    cx, cy = (fx0 + fx1) // 2, (fy0 + fy1) // 2
    dots = []
    # Vertical stem of P
    for dy in range(-120, 130, 24):
        dots += [(cx - 70, cy + dy), (cx - 46, cy + dy)]
    # Top bowl of P
    for dx in range(-22, 78, 24):
        dots += [(cx + dx, cy - 120), (cx + dx, cy - 2)]
    for dy in range(-96, -10, 24):
        dots += [(cx + 74, cy + dy)]
    # Sweeping brass/percussion arcs
    for i in range(-6, 7):
        ang = math.radians(i * 11)
        dots.append((int(cx - 210 + 40 * math.cos(ang)), int(cy + 165 * math.sin(ang))))
        dots.append((int(cx + 210 - 40 * math.cos(ang)), int(cy + 165 * math.sin(ang))))
    for (px, py) in dots:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(238, 198, 76, 255), outline=(255, 255, 255, 255), width=1)
    # Right inspector sidebar
    d.rectangle([762, 82, W - 24, 560], fill=(30, 34, 42, 255), outline=(72, 78, 92, 255), width=2)
    rows = [
        ("SET INFO", (224, 194, 114, 255)),
        ("Show: Pregame Block P", (232, 236, 242, 255)),
        ("Counts: 32 @ 136 BPM", (190, 200, 212, 255)),
        ("Performers: 380 AAMB", (190, 200, 212, 255)),
        ("Drum: Center 50-Yd", (190, 200, 212, 255)),
        ("", (0, 0, 0, 0)),
        ("SECTIONS", (224, 194, 114, 255)),
        ("Brass / Sousas: 144", (140, 210, 165, 255)),
        ("Woodwinds: 112", (130, 185, 235, 255)),
        ("Drumline / Pit: 52", (238, 172, 96, 255)),
        ("Aux / Flags: 72", (235, 130, 145, 255)),
    ]
    for idx, (txt, col) in enumerate(rows):
        if txt:
            d.text((778, 102 + idx * 40), txt, font=font(18, bold=(idx in (0, 6))), fill=col)
    # Bottom status bar
    d.rectangle([44, 578, W - 24, 618], fill=(38, 42, 52, 255))
    d.rectangle([58, 590, 560, 606], fill=(212, 178, 86, 255))
    d.text((580, 586), "TIMELINE  02:14 / 06:40  [PLAYING]", font=font(18, bold=True), fill=(220, 224, 230, 255))
    im.save(OUT / "hull_drill_monitor.png")


def gen_schedule_whiteboard():
    """Dry-erase whiteboard with Band Camp & Hull Field Rehearsal Schedule."""
    W, H = 1280, 768
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 86], fill=(28, 30, 34, 255))
    ctext(d, (W // 2, 44), "HULL FIELD DAILY REHEARSAL SCHEDULE — PURDUE AAMB", font(36, bold=True), (228, 198, 112, 255))
    # Left column: Schedule
    sched = [
        ("3:30 PM", "Doors Open • Instrument & Drum Checkout"),
        ("3:45 PM", "Sectional Warm-Ups (Hull Field / TREC Turf)"),
        ("4:10 PM", "Full Ensemble Music Arc • Hail Purdue!"),
        ("4:35 PM", "Drill Sets 12–22 • Ross-Ade Pregame & Halftime"),
        ("5:20 PM", "Full Run-Through w/ World's Largest Drum & Flags"),
        ("5:45 PM", "Equipment Stowage & Uniform Check (Bay 1)"),
    ]
    d.text((48, 118), "TODAY'S REHEARSAL PLAN", font=font(30, bold=True), fill=(26, 56, 118, 255))
    d.line([(48, 158), (780, 158)], fill=(26, 56, 118, 255), width=4)
    for idx, (tm, desc) in enumerate(sched):
        y = 184 + idx * 82
        d.text((48, y), tm, font=font(26, bold=True), fill=(168, 38, 38, 255))
        d.text((196, y), desc, font=font(23, bold=False), fill=(36, 40, 48, 255))
        d.line([(48, y + 48), (780, y + 48)], fill=(210, 216, 224, 255), width=2)
    # Right column: Formation mini-sketch + Notes
    d.rectangle([820, 116, 1232, 430], fill=(236, 242, 238, 255), outline=(48, 92, 68, 255), width=4)
    ctext(d, (1026, 148), "SET #14 — BLOCK P FORMATION", font(22, bold=True), (36, 86, 58, 255))
    for k in range(1, 6):
        x = 820 + k * (412 // 6)
        d.line([(x, 174), (x, 420)], fill=(170, 192, 178, 255), width=2)
    ctext(d, (1026, 300), "P", font(170, bold=True), (192, 146, 36, 255), stroke_w=4, stroke_fill=(28, 30, 34, 255))
    d.text((826, 458), "GAME-DAY CHECKLIST:", font=font(26, bold=True), fill=(168, 38, 38, 255))
    notes = ["[x] Big Bass Drum Carriage Ready", "[x] Pit Carts & Mallets Loaded",
             "[x] Hydration Coolers Filled", "[x] TREC Rain Backup Confirmed"]
    for idx, n in enumerate(notes):
        d.text((832, 502 + idx * 48), n, font=font(22, bold=False), fill=(34, 68, 44, 255))
    im.save(OUT / "hull_schedule_whiteboard.png")


def gen_history_art():
    """Framed Purdue 'All-American' Marching Band 1886 graphic wall poster."""
    W, H = 1024, 768
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], outline=(208, 176, 94, 255), width=10)
    # Golden rays + dramatic stage arc
    for deg in range(-70, 75, 10):
        r = math.radians(deg)
        d.line([(W // 2, H - 90), (W // 2 + int(680 * math.sin(r)), H - 90 - int(680 * math.cos(r)))],
               fill=(46, 42, 32, 255), width=8)
    d.ellipse([W // 2 - 255, 118, W // 2 + 255, 628], fill=(32, 34, 38, 255), outline=(214, 182, 98, 255), width=14)
    ctext(d, (W // 2, 240), "PURDUE", font(78, bold=True), (248, 246, 238, 255))
    ctext(d, (W // 2, 342), "ALL-AMERICAN", font(40, bold=True, italic=True), (222, 190, 106, 255))
    ctext(d, (W // 2, 412), "MARCHING BAND", font(36, bold=True), (248, 246, 238, 255))
    d.rectangle([W // 2 - 120, 460, W // 2 + 120, 468], fill=(206, 174, 92, 255))
    ctext(d, (W // 2, 514), "EST. 1886", font(34, bold=True), (206, 174, 92, 255))
    ctext(d, (W // 2, 684), "HEARTBEAT OF PURDUE • HULL FIELD COMPLEX", font(28, bold=True), (226, 200, 128, 255))
    im.save(OUT / "hull_aamb_history_art.png")


def gen_safety_signs():
    # Illuminated EXIT sign
    im = Image.new("RGBA", (512, 256), (26, 26, 28, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 496, 240], fill=(20, 16, 16, 255), outline=(210, 212, 216, 255), width=8)
    ctext(d, (256, 128), "EXIT", font(138, bold=True), (245, 42, 36, 255))
    im.save(OUT / "hull_exit_sign.png")
    # AED cabinet face
    im2 = Image.new("RGBA", (512, 512), (242, 244, 246, 255))
    d2 = ImageDraw.Draw(im2)
    d2.rectangle([18, 18, 494, 494], outline=(196, 32, 32, 255), width=14)
    d2.rectangle([18, 18, 494, 150], fill=(196, 32, 32, 255))
    ctext(d2, (256, 84), "AED", font(96, bold=True), (255, 255, 255, 255))
    ctext(d2, (256, 256), "DEFIBRILLATOR", font(44, bold=True), (196, 32, 32, 255))
    d2.rectangle([180, 320, 332, 430], fill=(224, 232, 238, 255), outline=(140, 148, 156, 255), width=4)
    ctext(d2, (256, 375), "EMERGENCY", font(24, bold=True), (48, 52, 58, 255))
    im2.save(OUT / "hull_aed_sign.png")
    # Seamless vertical ribbed metal panel bump map (for authentic charcoal architectural siding!)
    rb = Image.new("RGBA", (512, 512), (128, 128, 128, 255))
    rd = ImageDraw.Draw(rb)
    # 8 architectural trapezoidal ribs across 512px (period = 64px)
    for x in range(512):
        p = (x % 64) / 64.0
        if p < 0.12:
            v = int(60 + (p / 0.12) * 165)
        elif p < 0.36:
            v = 225
        elif p < 0.48:
            v = int(225 - ((p - 0.36) / 0.12) * 165)
        elif 0.70 <= p <= 0.78:
            v = 96  # subtle flat pan stiffener bead
        else:
            v = 60
        rd.line([(x, 0), (x, 511)], fill=(v, v, v, 255))
    rb.save(OUT / "hull_metal_rib_bump.png")


if __name__ == "__main__":
    gen_aamb_medallion()
    gen_worlds_largest_drum()
    gen_donor_plaque()
    gen_trec_portal_sign()
    gen_drill_monitor()
    gen_schedule_whiteboard()
    gen_history_art()
    gen_safety_signs()
    print("HULL_TEXTURES_GENERATED:", len(list(OUT.glob("*.png"))))
