"""Generate 10 high-resolution 2x-supersampled TrueType RGBA textures for Harrison Street Parking Garage (PGH)."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "audit/massing_harrison_street_parking_garage_823c7d2/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def get_serif(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return get_font(size, bold=bold)


def save_2x(img, fname):
    w, h = img.size
    out = img.resize((w // 2, h // 2), Image.LANCZOS)
    out.save(os.path.join(OUT_DIR, fname), "PNG")


def make_monument_sign():
    # Official Purdue dark-charcoal/black & Old Gold monument sign at SW corner (sv_02!)
    im = Image.new("RGBA", (2048, 1280), (26, 26, 28, 255))
    dr = ImageDraw.Draw(im)
    gold = (207, 185, 145, 255)
    cream = (242, 236, 224, 255)
    dr.rectangle([36, 36, 2012, 1244], outline=gold, width=18)
    dr.rectangle([68, 68, 1980, 1212], outline=(110, 96, 72, 255), width=6)
    # Top title
    f_title = get_serif(136, bold=True)
    f_sub = get_serif(118, bold=True)
    dr.text((1024, 210), "HARRISON STREET", fill=cream, font=f_title, anchor="mm")
    dr.text((1024, 365), "GARAGE", fill=gold, font=f_sub, anchor="mm")
    dr.line([240, 465, 1808, 465], fill=gold, width=8)
    # Bold Purdue "P" Parking Badge
    dr.rounded_rectangle([844, 520, 1204, 880], radius=48, fill=(28, 72, 142, 255), outline=cream, width=14)
    dr.text((1024, 700), "P", fill=cream, font=get_font(250, bold=True), anchor="mm")
    # Footer
    dr.text((1024, 1005), "PAY PARKING  •  CLINICAL & PERMIT", fill=gold, font=get_font(68, bold=True), anchor="mm")
    dr.text((1024, 1110), "719 CLINIC DRIVE  •  PURDUE UNIVERSITY", fill=cream, font=get_font(54, bold=False), anchor="mm")
    save_2x(im, "pgh_monument_sign.png")


def make_clearance_bar():
    # Black & high-visibility white/yellow hanging clearance bar (sv_05, sv_07!)
    im = Image.new("RGBA", (2048, 384), (24, 24, 26, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 2032, 368], outline=(235, 195, 45, 255), width=16)
    dr.text((1024, 192), "CLEARANCE   8' - 2\"", fill=(248, 248, 245, 255), font=get_font(168, bold=True), anchor="mm")
    save_2x(im, "pgh_clearance_bar.png")


def make_do_not_enter():
    im = Image.new("RGBA", (2048, 384), (24, 24, 26, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, 2032, 368], outline=(195, 36, 36, 255), width=14)
    for cx in (230, 1818):
        dr.ellipse([cx - 105, 192 - 105, cx + 105, 192 + 105], fill=(205, 32, 32, 255), outline=(250, 250, 250, 255), width=10)
        dr.rectangle([cx - 72, 192 - 22, cx + 72, 192 + 22], fill=(250, 250, 250, 255))
    dr.text((1024, 192), "DO NOT ENTER", fill=(248, 248, 248, 255), font=get_font(154, bold=True), anchor="mm")
    save_2x(im, "pgh_do_not_enter.png")


def make_led_sign(text, color_rgb, fname):
    im = Image.new("RGBA", (1024, 384), (16, 16, 18, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([14, 14, 1010, 370], outline=(62, 64, 68, 255), width=12)
    dr.text((512, 192), text, fill=(*color_rgb, 255), font=get_font(205, bold=True), anchor="mm")
    save_2x(im, fname)


def make_level_directory():
    im = Image.new("RGBA", (1536, 2048), (28, 30, 34, 255))
    dr = ImageDraw.Draw(im)
    gold = (207, 185, 145, 255)
    cream = (244, 240, 232, 255)
    dr.rectangle([32, 32, 1504, 2016], outline=gold, width=16)
    dr.rectangle([64, 64, 1472, 360], fill=(42, 38, 34, 255))
    dr.text((768, 165), "HARRISON STREET GARAGE", fill=cream, font=get_serif(82, bold=True), anchor="mm")
    dr.text((768, 280), "PURDUE UNIVERSITY  •  BUILDING PGH", fill=gold, font=get_font(54, bold=True), anchor="mm")
    rows = [
        ("5",  "ROOF DECK — PERMIT & VISITOR PARKING", (76, 130, 178)),
        ("4",  "PERMIT PARKING  •  LYLES-PORTER ACCESS", (166, 128, 72)),
        ("3",  "PERMIT PARKING  •  LYLES-PORTER ACCESS", (166, 128, 72)),
        ("2",  "PERMIT & CLINICAL OVERFLOW PARKING", (166, 128, 72)),
        ("1",  "GROUND ENTRY  •  CLINICAL & EV CHARGING", (46, 132, 74)),
        ("B1", "LOWER LEVEL  •  COVERED PERMIT PARKING", (118, 122, 128)),
    ]
    y = 440
    for code, desc, badge_col in rows:
        dr.rounded_rectangle([96, y, 286, y + 170], radius=24, fill=(*badge_col, 255))
        dr.text((191, y + 85), code, fill=cream, font=get_font(94, bold=True), anchor="mm")
        dr.text((330, y + 85), desc, fill=cream, font=get_font(40, bold=True), anchor="lm")
        dr.line([96, y + 205, 1440, y + 205], fill=(64, 66, 72, 255), width=4)
        y += 235
    dr.text((768, 1895), "EAST ELEVATOR: LYLES-PORTER HALL   |   NW ELEVATOR: DRUG DISCOVERY", fill=gold, font=get_font(29, bold=True), anchor="mm")
    save_2x(im, "pgh_level_directory.png")


def make_ev_sign():
    im = Image.new("RGBA", (1024, 1280), (246, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    grn = (26, 128, 62, 255)
    dr.rectangle([24, 24, 1000, 1256], outline=grn, width=22)
    dr.rectangle([24, 24, 1000, 290], fill=grn)
    dr.text((512, 158), "EV CHARGING", fill=(255, 255, 255, 255), font=get_font(104, bold=True), anchor="mm")
    # Stylized lightning bolt inside green circle
    dr.ellipse([322, 355, 702, 735], fill=grn)
    dr.polygon([(540, 405), (415, 565), (505, 565), (465, 695), (605, 520), (515, 520)], fill=(255, 255, 255, 255))
    dr.text((512, 855), "ELECTRIC VEHICLE", fill=(24, 28, 26, 255), font=get_font(72, bold=True), anchor="mm")
    dr.text((512, 955), "PARKING ONLY", fill=(24, 28, 26, 255), font=get_font(78, bold=True), anchor="mm")
    dr.text((512, 1105), "WHILE CHARGING", fill=grn, font=get_font(64, bold=True), anchor="mm")
    save_2x(im, "pgh_ev_sign.png")


def make_clinical_sign():
    im = Image.new("RGBA", (1536, 768), (242, 238, 228, 255))
    dr = ImageDraw.Draw(im)
    blk = (26, 26, 28, 255)
    gold = (196, 168, 112, 255)
    dr.rectangle([22, 22, 1514, 746], outline=blk, width=20)
    dr.rectangle([22, 22, 1514, 230], fill=blk)
    dr.text((768, 126), "CLINICAL PATIENT PARKING", fill=gold, font=get_font(86, bold=True), anchor="mm")
    dr.text((768, 370), "LYLES-PORTER HALL CLINICS", fill=blk, font=get_font(76, bold=True), anchor="mm")
    dr.text((768, 515), "PERMIT REQUIRED  •  RESERVED LEVEL 1", fill=(65, 62, 58, 255), font=get_font(54, bold=True), anchor="mm")
    dr.text((768, 640), "PROCEED TO EAST ELEVATOR LOBBY  ->", fill=(26, 78, 148, 255), font=get_font(52, bold=True), anchor="mm")
    save_2x(im, "pgh_clinical_sign.png")


def make_exit_sign():
    # Crisp glowing emerald-green commercial EXIT sign on clean white housing
    im = Image.new("RGBA", (1024, 512), (240, 244, 242, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([18, 18, 1006, 494], outline=(42, 46, 50, 255), width=20)
    dr.rectangle([48, 48, 976, 464], fill=(16, 48, 28, 255))
    dr.text((512, 256), "EXIT", fill=(60, 255, 118, 255), font=get_font(238, bold=True), anchor="mm")
    # Crisp directional chevrons flanking EXIT with clean breathing room
    dr.polygon([(92, 256), (160, 194), (160, 226), (128, 256), (160, 286), (160, 318)], fill=(60, 255, 118, 255))
    dr.polygon([(932, 256), (864, 194), (864, 226), (896, 256), (864, 286), (864, 318)], fill=(60, 255, 118, 255))
    save_2x(im, "pgh_exit_sign.png")


def make_emergency_box():
    # Official Purdue University blue emergency call tower faceplate (EMERGENCY + stainless intercom + red push button)
    im = Image.new("RGBA", (512, 2048), (16, 62, 148, 255))
    dr = ImageDraw.Draw(im)
    white = (248, 250, 252, 255)
    # Subtle side steel edges
    dr.rectangle([8, 8, 504, 2040], outline=(10, 42, 106, 255), width=14)
    # Stacked bold white "EMERGENCY" lettering down upper shaft
    letters = "EMERGENCY"
    f_em = get_font(86, bold=True)
    y0 = 105
    for idx, ch in enumerate(letters):
        dr.text((256, y0 + idx * 82), ch, fill=white, font=f_em, anchor="mm")
    # Brushed stainless steel recessed intercom faceplate (lower-mid section)
    dr.rounded_rectangle([72, 870, 440, 1490], radius=22, fill=(198, 204, 210, 255), outline=(92, 98, 106, 255), width=10)
    # Speaker louver grille slots
    for gy in range(925, 1075, 22):
        dr.rounded_rectangle([120, gy, 392, gy + 10], radius=4, fill=(44, 48, 54, 255))
    # Bright red illuminated PUSH FOR HELP emergency button
    dr.ellipse([166, 1125, 346, 1305], fill=(215, 28, 24, 255), outline=(110, 16, 14, 255), width=12)
    dr.ellipse([186, 1145, 326, 1285], fill=(242, 48, 42, 255))
    dr.text((256, 1215), "PUSH", fill=white, font=get_font(46, bold=True), anchor="mm")
    dr.text((256, 1365), "PUSH FOR HELP", fill=(28, 32, 36, 255), font=get_font(34, bold=True), anchor="mm")
    dr.text((256, 1425), "PURDUE POLICE", fill=(18, 56, 132, 255), font=get_font(30, bold=True), anchor="mm")
    # Lower reflective white stripe + code
    dr.rectangle([40, 1610, 472, 1650], fill=white)
    dr.text((256, 1740), "911", fill=white, font=get_font(92, bold=True), anchor="mm")
    save_2x(im, "pgh_emergency_box.png")


if __name__ == "__main__":
    make_monument_sign()
    make_clearance_bar()
    make_do_not_enter()
    make_led_sign("ENTER", (42, 235, 92), "pgh_led_enter.png")
    make_led_sign("EXIT", (245, 48, 42), "pgh_led_exit.png")
    make_level_directory()
    make_ev_sign()
    make_clinical_sign()
    make_exit_sign()
    make_emergency_box()
    print(f"Generated 10 crisp RGBA textures in {OUT_DIR}!")
