"""Generate 9 crisp TrueType RGBA textures for Purdue VA2 (Veterinary Animal Isolation Building 2)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_veterinary_animal_isolation_building_2_ebb4142/second_pass/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=True):
    cands = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def center_text(d, W, y, txt, fnt, fill):
    bb = d.textbbox((0, 0), txt, font=fnt)
    d.text(((W - (bb[2] - bb[0])) // 2, y), txt, fill=fill, font=fnt)


def gen_exterior_plaque():
    """Purdue dark-bronze architectural building identification plaque."""
    W, H = 1024, 384
    img = Image.new("RGBA", (W, H), (34, 32, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, W - 13, H - 13], outline=(206, 174, 102, 255), width=6)
    d.rectangle([24, 24, W - 25, H - 25], outline=(112, 96, 62, 255), width=2)
    center_text(d, W, 48, "PURDUE UNIVERSITY  •  COLLEGE OF VETERINARY MEDICINE", get_font(27, True), (218, 184, 108, 255))
    d.line([(68, 96), (W - 68, 96)], fill=(198, 166, 94, 255), width=3)
    center_text(d, W, 120, "VETERINARY ANIMAL ISOLATION", get_font(50, True), (246, 244, 238, 255))
    center_text(d, W, 188, "BUILDING 2  (VA2)", get_font(52, True), (246, 244, 238, 255))
    center_text(d, W, 286, "400 S. UNIVERSITY STREET   •   WEST LAFAYETTE, IN", get_font(26, False), (208, 178, 114, 255))
    img.save(OUT / "tex_va2_exterior_plaque.png")


def gen_bsl2_sign():
    """Crisp amber-and-charcoal BSL-2 biosecurity entry notice."""
    W, H = 768, 512
    img = Image.new("RGBA", (W, H), (244, 244, 242, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], outline=(30, 34, 38, 255), width=8)
    d.rectangle([22, 22, W - 23, 152], fill=(218, 134, 24, 255))
    center_text(d, W, 42, "CAUTION  •  BIOHAZARD", get_font(48, True), (20, 22, 24, 255))
    center_text(d, W, 104, "BIOSAFETY LEVEL 2 (ABSL-2)", get_font(30, True), (24, 24, 24, 255))
    # Stylized geometric trefoil warning emblem on left
    cx, cy = 128, 304
    d.ellipse([cx - 64, cy - 64, cx + 64, cy + 64], fill=(228, 150, 28, 255), outline=(28, 28, 28, 255), width=5)
    for k in range(3):
        a = math.radians(90 + k * 120)
        ex, ey = cx + int(28 * math.cos(a)), cy - int(28 * math.sin(a))
        d.ellipse([ex - 24, ey - 24, ex + 24, ey + 24], outline=(24, 24, 24, 255), width=8)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(228, 150, 28, 255), outline=(24, 24, 24, 255), width=4)
    lines = [
        "AUTHORIZED PERSONNEL ONLY",
        "• GOWN, GLOVES & BOOT COVERS REQUIRED",
        "• MAINTAIN NEGATIVE ROOM PRESSURE",
        "• WASH HANDS PRIOR TO EXIT",
        "• EMERGENCY: PURDUE OEP / DIAL 911",
    ]
    for i, ln in enumerate(lines):
        fnt = get_font(28 if i == 0 else 22, bold=(i == 0))
        d.text((226, 194 + i * 56), ln, fill=(24, 28, 32, 255), font=fnt)
    img.save(OUT / "tex_va2_bsl2_sign.png")


def gen_shelter_sign():
    """Purdue OEP severe weather shelter-in-place restroom plaque."""
    W, H = 640, 384
    img = Image.new("RGBA", (W, H), (26, 62, 108, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, W - 13, H - 13], outline=(242, 244, 248, 255), width=6)
    center_text(d, W, 42, "SEVERE WEATHER", get_font(44, True), (248, 248, 250, 255))
    center_text(d, W, 104, "SHELTER AREA", get_font(48, True), (238, 198, 64, 255))
    d.line([(64, 178), (W - 64, 178)], fill=(232, 236, 242, 255), width=3)
    center_text(d, W, 206, "DESIGNATED SHELTER-IN-PLACE", get_font(28, True), (244, 246, 248, 255))
    center_text(d, W, 256, "VA2 END-OF-BUILDING RESTROOM", get_font(24, False), (220, 228, 238, 255))
    center_text(d, W, 308, "PURDUE OFFICE OF EMERGENCY PREPAREDNESS", get_font(20, False), (204, 214, 228, 255))
    img.save(OUT / "tex_va2_shelter_sign.png")


def gen_exit_sign():
    """Crisp glowing green illuminated '< EXIT >' sign."""
    W, H = 512, 192
    img = Image.new("RGBA", (W, H), (22, 26, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], fill=(18, 22, 26, 255), outline=(172, 178, 186, 255), width=6)
    center_text(d, W, 34, "EXIT", get_font(102, True), (44, 236, 112, 255))
    d.polygon([(36, 96), (76, 62), (76, 130)], fill=(44, 236, 112, 255))
    d.polygon([(W - 36, 96), (W - 76, 62), (W - 76, 130)], fill=(44, 236, 112, 255))
    img.save(OUT / "tex_va2_exit_sign.png")


def gen_whiteboard():
    """Veterinary biosecurity protocol & isolation suite schedule whiteboard."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 74], fill=(32, 54, 72, 255))
    d.text((30, 18), "VA2 ISOLATION SUITE STATUS  •  PURDUE VET MED", fill=(248, 248, 250, 255), font=get_font(34, True))
    rows = [
        ("ISO 101", "POULTRY ISOLATORS", "ABSL-2", "-0.06 in.WC", (34, 128, 68, 255)),
        ("ISO 102", "RODENT IVC RACKS", "ABSL-2", "-0.05 in.WC", (34, 128, 68, 255)),
        ("ISO 103", "SWINE ISOLATION PENS", "ABSL-2", "-0.07 in.WC", (34, 128, 68, 255)),
        ("ISO 104", "PREP / DIAGNOSTIC LAB", "CLEAN", "+0.02 in.WC", (36, 96, 152, 255)),
        ("ISO 105", "SMALL RUMINANT PENS", "ABSL-2", "-0.06 in.WC", (34, 128, 68, 255)),
        ("ISO 106", "AUTOCLAVE / CAGE WASH", "DECON", "-0.05 in.WC", (184, 108, 22, 255)),
    ]
    f_b = get_font(26, True)
    f_r = get_font(24, False)
    for i, (rm, desc, lvl, dp, col) in enumerate(rows):
        y = 100 + i * 74
        d.line([(28, y + 60), (W - 28, y + 60)], fill=(208, 214, 220, 255), width=2)
        d.text((38, y + 12), rm, fill=(28, 34, 42, 255), font=f_b)
        d.text((196, y + 14), desc, fill=(44, 50, 58, 255), font=f_r)
        d.rectangle([620, y + 8, 760, y + 48], fill=col)
        d.text((640, y + 14), lvl, fill=(250, 250, 250, 255), font=get_font(22, True))
        d.text((796, y + 14), dp, fill=(36, 48, 62, 255), font=f_b)
    img.save(OUT / "tex_va2_whiteboard.png")


def gen_bas_monitor():
    """BAS HVAC & Negative-Pressure Room Monitoring Console Screen."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (16, 24, 34, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 62], fill=(24, 44, 66, 255))
    d.text((24, 16), "VA2 INTERSTITIAL HVAC & HEPA BAS  •  ALL SUITES NOMINAL", fill=(108, 232, 164, 255), font=get_font(28, True))
    # 6 green/cyan status cards
    cards = [
        ("AHU-1 SUPPLY", "70.2 °F", "46% RH", (54, 196, 134, 255)),
        ("AHU-2 EXHAUST", "12.4 ACH", "HEPA OK", (54, 196, 134, 255)),
        ("ISO 101-103 dP", "-0.06 WC", "LOCKED", (64, 178, 238, 255)),
        ("ISO 105-106 dP", "-0.05 WC", "LOCKED", (64, 178, 238, 255)),
        ("BIBO FILTER A", "0.84 in.", "NORMAL", (232, 186, 56, 255)),
        ("BIBO FILTER B", "0.79 in.", "NORMAL", (232, 186, 56, 255)),
    ]
    for i, (t, v1, v2, col) in enumerate(cards):
        cx = 28 + (i % 3) * 328
        cy = 88 + (i // 3) * 224
        d.rectangle([cx, cy, cx + 306, cy + 200], fill=(24, 36, 50, 255), outline=col, width=4)
        d.text((cx + 18, cy + 18), t, fill=(196, 210, 224, 255), font=get_font(24, True))
        d.text((cx + 18, cy + 72), v1, fill=col, font=get_font(44, True))
        d.text((cx + 18, cy + 144), v2, fill=(224, 232, 240, 255), font=get_font(24, False))
    img.save(OUT / "tex_va2_bas_monitor.png")


def gen_autoclave_panel():
    """Brushed stainless steam autoclave control & cycle status screen."""
    W, H = 512, 512
    img = Image.new("RGBA", (W, H), (54, 60, 66, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, W - 17, H - 17], outline=(168, 174, 180, 255), width=6)
    d.rectangle([42, 42, W - 43, 210], fill=(16, 36, 48, 255), outline=(120, 168, 196, 255), width=4)
    center_text(d, W, 64, "AUTOCLAVE STERILIZER", get_font(26, True), (154, 220, 248, 255))
    center_text(d, W, 114, "121.4 °C  •  15.2 PSI", get_font(34, True), (82, 238, 146, 255))
    center_text(d, W, 162, "CYCLE: BIO-WASTE COMPLETE", get_font(20, True), (232, 238, 242, 255))
    # Two circular analog pressure gauges
    for gx, lbl in [(148, "CHAMBER"), (364, "JACKET")]:
        d.ellipse([gx - 68, 256, gx + 68, 392], fill=(242, 244, 242, 255), outline=(28, 30, 34, 255), width=6)
        d.line([(gx, 324), (gx + 34, 286)], fill=(192, 34, 34, 255), width=5)
        d.ellipse([gx - 8, 316, gx + 8, 332], fill=(28, 30, 34, 255))
        bb = d.textbbox((0, 0), lbl, font=get_font(22, True))
        d.text((gx - (bb[2] - bb[0]) // 2, 412), lbl, fill=(232, 236, 240, 255), font=get_font(22, True))
    img.save(OUT / "tex_va2_autoclave_panel.png")


def gen_hepa_gauge():
    """BIBO HEPA housing & Magnehelic pressure gauge plaque."""
    W, H = 640, 320
    img = Image.new("RGBA", (W, H), (36, 40, 44, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], outline=(228, 178, 42, 255), width=6)
    center_text(d, W, 32, "BIBO HEPA CONTAINMENT BANK", get_font(32, True), (236, 188, 52, 255))
    center_text(d, W, 88, "BAG-IN / BAG-OUT EXHAUST FILTRATION", get_font(22, False), (234, 238, 242, 255))
    for i, gx in enumerate([160, 320, 480]):
        d.ellipse([gx - 52, 148, gx + 52, 252], fill=(240, 242, 244, 255), outline=(140, 146, 152, 255), width=5)
        d.line([(gx, 200), (gx + 22 - i * 8, 168)], fill=(28, 32, 38, 255), width=4)
        d.ellipse([gx - 6, 194, gx + 6, 206], fill=(28, 32, 38, 255))
    center_text(d, W, 268, "MAGNEHELIC DIFFERENTIAL PRESSURE  •  0.00–2.00 IN. WC", get_font(18, True), (200, 208, 214, 255))
    img.save(OUT / "tex_va2_hepa_gauge.png")


def gen_suite_plaque():
    """Corridor isolation room door plaque."""
    W, H = 512, 256
    img = Image.new("RGBA", (W, H), (34, 38, 44, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=(212, 176, 86, 255), width=6)
    center_text(d, W, 38, "ISOLATION SUITE", get_font(44, True), (246, 246, 248, 255))
    d.rectangle([48, 114, W - 48, 166], fill=(216, 134, 24, 255))
    center_text(d, W, 124, "ABSL-2 CONTAINMENT", get_font(28, True), (20, 22, 24, 255))
    center_text(d, W, 192, "CHECK NEGATIVE PRESSURE GAUGE", get_font(22, False), (222, 226, 232, 255))
    img.save(OUT / "tex_va2_suite_plaque.png")


def gen_scale_lcd():
    """Digital livestock floor weigh-scale LCD indicator faceplate ('0.0 KG / TARE')."""
    W, H = 512, 320
    img = Image.new("RGBA", (W, H), (36, 40, 46, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], outline=(146, 154, 164, 255), width=6)
    # Header label
    center_text(d, W, 22, "DIGITAL PLATFORM SCALE  •  MAX 500 KG", get_font(19, True), (208, 216, 226, 255))
    # Backlit emerald-green LCD readout box
    d.rectangle([28, 56, W - 28, 206], fill=(20, 62, 46, 255), outline=(124, 168, 148, 255), width=5)
    d.text((46, 68), "GROSS", fill=(134, 228, 174, 255), font=get_font(20, True))
    d.text((150, 68), "ZERO", fill=(134, 228, 174, 255), font=get_font(20, True))
    d.text((242, 68), "TARE", fill=(238, 214, 92, 255), font=get_font(20, True))
    d.text((346, 68), "STABLE", fill=(134, 228, 174, 255), font=get_font(20, True))
    center_text(d, W, 102, "0.0 KG", get_font(78, True), (126, 255, 172, 255))
    # Tactile membrane keypad row below LCD
    keys = [("ZERO", (42, 104, 152, 255)), ("TARE", (42, 128, 86, 255)), ("HOLD", (166, 112, 28, 255)), ("PRINT", (68, 76, 86, 255))]
    for i, (lbl, col) in enumerate(keys):
        kx0 = 32 + i * 116
        d.rectangle([kx0, 226, kx0 + 100, 286], fill=col, outline=(196, 204, 212, 255), width=3)
        bb = d.textbbox((0, 0), lbl, font=get_font(22, True))
        d.text((kx0 + (100 - (bb[2] - bb[0])) // 2, 244), lbl, fill=(246, 248, 250, 255), font=get_font(22, True))
    img.save(OUT / "tex_va2_scale_lcd.png")


def gen_bio_decal():
    """High-contrast biohazard waste hamper warning decal."""
    W, H = 384, 384
    img = Image.new("RGBA", (W, H), (222, 146, 24, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], outline=(24, 24, 26, 255), width=8)
    center_text(d, W, 26, "BIOHAZARD", get_font(44, True), (20, 22, 24, 255))
    # Stylized geometric trefoil emblem
    cx, cy = W // 2, 188
    d.ellipse([cx - 82, cy - 82, cx + 82, cy + 82], fill=(232, 162, 34, 255), outline=(22, 22, 24, 255), width=6)
    for k in range(3):
        a = math.radians(90 + k * 120)
        ex, ey = cx + int(36 * math.cos(a)), cy - int(36 * math.sin(a))
        d.ellipse([ex - 30, ey - 30, ex + 30, ey + 30], outline=(20, 20, 22, 255), width=10)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(232, 162, 34, 255), outline=(20, 20, 22, 255), width=5)
    d.rectangle([28, 294, W - 28, 352], fill=(24, 26, 28, 255))
    center_text(d, W, 308, "INFECTIOUS WASTE", get_font(28, True), (242, 206, 72, 255))
    img.save(OUT / "tex_va2_bio_decal.png")


def gen_steam_gauge():
    """Circular stainless-bezeled autoclave steam pressure/temperature dial gauge."""
    W, H = 384, 384
    img = Image.new("RGBA", (W, H), (44, 48, 52, 255))
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2
    # Outer metallic bezel & crisp white face
    d.ellipse([8, 8, W - 9, H - 9], fill=(74, 78, 84, 255), outline=(26, 28, 32, 255), width=8)
    d.ellipse([26, 26, W - 27, H - 27], fill=(244, 245, 242, 255), outline=(36, 40, 44, 255), width=6)
    # Red high-pressure warning arc (upper-right quadrant)
    d.arc([48, 48, W - 49, H - 49], start=-55, end=35, fill=(198, 36, 32, 255), width=12)
    # Graduation tick marks
    for i in range(13):
        ang = math.radians(225 - i * 22.5)
        r0 = 114 if (i % 2 == 0) else 126
        r1 = 148
        x0, y0 = cx + int(r0 * math.cos(ang)), cy - int(r0 * math.sin(ang))
        x1, y1 = cx + int(r1 * math.cos(ang)), cy - int(r1 * math.sin(ang))
        d.line([(x0, y0), (x1, y1)], fill=(26, 28, 32, 255), width=(6 if i % 2 == 0 else 3))
    center_text(d, W, 114, "STEAM", get_font(26, True), (34, 40, 48, 255))
    center_text(d, W, 248, "PSI / °C", get_font(26, True), (34, 40, 48, 255))
    # Indicator needle pointing cleanly to ~15 PSI operating mark
    n_ang = math.radians(62)
    nx, ny = cx + int(118 * math.cos(n_ang)), cy - int(118 * math.sin(n_ang))
    bx, by = cx - int(32 * math.cos(n_ang)), cy + int(32 * math.sin(n_ang))
    d.line([(bx, by), (nx, ny)], fill=(196, 28, 28, 255), width=9)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(32, 34, 38, 255), outline=(140, 146, 152, 255), width=4)
    img.save(OUT / "tex_va2_steam_gauge.png")


if __name__ == "__main__":
    gen_exterior_plaque()
    gen_bsl2_sign()
    gen_shelter_sign()
    gen_exit_sign()
    gen_whiteboard()
    gen_bas_monitor()
    gen_autoclave_panel()
    gen_hepa_gauge()
    gen_suite_plaque()
    gen_scale_lcd()
    gen_bio_decal()
    gen_steam_gauge()
    print("Generated 12 VA2 textures in", OUT)
