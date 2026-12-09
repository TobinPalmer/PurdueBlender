"""Generate 10 crisp TrueType RGBA textures for Purdue Eleanor B. Shreve Residence Hall (SHRV, Rank 169)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_shreve_hall_06d270a/second_pass/textures")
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


def gen_ext_plaque():
    W, H = 1024, 384
    img = Image.new("RGBA", (W, H), (34, 30, 26, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, W - 13, H - 13], outline=(208, 174, 98, 255), width=6)
    d.rectangle([24, 24, W - 25, H - 25], outline=(116, 98, 60, 255), width=2)
    center_text(d, W, 44, "PURDUE UNIVERSITY  •  UNIVERSITY RESIDENCES", get_font(28, True), (220, 186, 108, 255))
    d.line([(68, 92), (W - 68, 92)], fill=(202, 168, 92, 255), width=3)
    center_text(d, W, 118, "ELEANOR B. SHREVE", get_font(58, True), (248, 246, 240, 255))
    center_text(d, W, 192, "RESIDENCE HALL", get_font(48, True), (248, 246, 240, 255))
    center_text(d, W, 286, "1275 THIRD STREET   •   EST. 1970", get_font(28, False), (212, 182, 114, 255))
    img.save(OUT / "tex_shreve_plaque_ext.png")


def gen_lobby_heritage():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (44, 30, 20, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([18, 18, W - 19, H - 19], outline=(206, 172, 94, 255), width=6)
    d.rectangle([32, 32, W - 33, H - 33], outline=(128, 102, 56, 255), width=2)
    center_text(d, W, 56, "PURDUE UNIVERSITY RESIDENCES", get_font(30, True), (218, 184, 104, 255))
    center_text(d, W, 116, "SHREVE HALL", get_font(86, True), (248, 244, 234, 255))
    d.line([(120, 224), (W - 120, 224)], fill=(206, 172, 94, 255), width=4)
    center_text(d, W, 254, "DEDICATED IN HONOR OF ELEANOR BURNS SHREVE", get_font(28, True), (236, 224, 198, 255))
    center_text(d, W, 308, "EDUCATOR  •  AUTHOR  •  COMMUNITY LEADER", get_font(24, False), (212, 192, 152, 255))
    center_text(d, W, 376, "OPENED 1970   •   1275 THIRD STREET   •   WEST LAFAYETTE, IN", get_font(22, False), (196, 174, 134, 255))
    img.save(OUT / "tex_shreve_lobby_wall.png")


def gen_ursc_sign():
    W, H = 1024, 448
    img = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 92], fill=(206, 168, 72, 255))
    center_text(d, W, 24, "UNIVERSITY RESIDENCES SUPPORT CENTER (URSC)", get_font(34, True), (20, 20, 22, 255))
    d.rectangle([16, 108, W - 17, H - 17], outline=(206, 168, 72, 255), width=4)
    center_text(d, W, 136, "SHREVE HALL ACADEMIC STUDY COMMONS", get_font(34, True), (246, 246, 248, 255))
    rows = [
        ("1F NORTH HALL", "Purdue IT PC & Mac Computer Lab  •  Collaborative Tables"),
        ("1F CHECKOUT", "Study Supplies  •  HDMI Adapters  •  Exam Proctoring"),
        ("2F OVERLOOK", "Private Group Study Rooms  •  HDMI TV Study Booths"),
        ("2F CLASSROOMS", "Academic Meeting Rooms A & B  •  Quiet Study Mezzanine"),
    ]
    for i, (k, v) in enumerate(rows):
        y = 200 + i * 54
        d.rectangle([42, y, 272, y + 40], fill=(48, 52, 60, 255), outline=(206, 168, 72, 255), width=2)
        d.text((56, y + 8), k, fill=(238, 202, 104, 255), font=get_font(22, True))
        d.text((294, y + 8), v, fill=(230, 234, 238, 255), font=get_font(22, False))
    img.save(OUT / "tex_shreve_ursc_sign.png")


def gen_front_desk():
    W, H = 768, 256
    img = Image.new("RGBA", (W, H), (26, 26, 28, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], outline=(206, 168, 72, 255), width=6)
    center_text(d, W, 38, "SHREVE HALL FRONT DESK", get_font(44, True), (248, 246, 240, 255))
    d.line([(64, 106), (W - 64, 106)], fill=(206, 168, 72, 255), width=3)
    center_text(d, W, 128, "24-HOUR SERVICE  •  MAIL & PACKAGES", get_font(28, True), (222, 190, 106, 255))
    center_text(d, W, 182, "PURDUE UNIVERSITY RESIDENCES  •  (765) 494-2569", get_font(22, False), (206, 210, 216, 255))
    img.save(OUT / "tex_shreve_front_desk.png")


def gen_it_screen():
    W, H = 640, 400
    img = Image.new("RGBA", (W, H), (18, 28, 42, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 48], fill=(28, 42, 62, 255))
    d.text((18, 12), "PURDUE IT LABS  •  SHREVE URSC WORKSTATION", fill=(232, 198, 96, 255), font=get_font(20, True))
    d.rectangle([20, 68, 390, 356], fill=(244, 246, 248, 255), outline=(96, 128, 164, 255), width=3)
    d.rectangle([20, 68, 390, 104], fill=(42, 74, 114, 255))
    d.text((32, 76), "ME 200 Thermodynamics Lab Report", fill=(248, 248, 250, 255), font=get_font(17, True))
    for i in range(7):
        y = 122 + i * 30
        w = 320 if i % 3 != 2 else 230
        d.rectangle([38, y, 38 + w, y + 12], fill=(162, 170, 182, 255))
    d.rectangle([410, 68, 620, 224], fill=(24, 38, 56, 255), outline=(88, 186, 148, 255), width=3)
    d.text((424, 80), "MATLAB Plot", fill=(108, 228, 178, 255), font=get_font(18, True))
    pts = [(426 + i * 16, 196 - int(54 * math.sin(i * 0.55) + 34)) for i in range(12)]
    d.line(pts, fill=(96, 220, 248, 255), width=4)
    d.rectangle([410, 242, 620, 356], fill=(24, 38, 56, 255), outline=(218, 182, 78, 255), width=3)
    d.text((424, 256), "Brightspace Due:", fill=(232, 198, 96, 255), font=get_font(17, True))
    d.text((424, 288), "• Problem Set 8", fill=(224, 230, 236, 255), font=get_font(16, False))
    d.text((424, 316), "• CAD Assembly", fill=(224, 230, 236, 255), font=get_font(16, False))
    d.rectangle([0, 368, W, H], fill=(14, 20, 28, 255))
    img.save(OUT / "tex_shreve_it_screen.png")


def gen_tv_study():
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (242, 245, 248, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 86], fill=(24, 28, 34, 255))
    d.rectangle([0, 86, W, 96], fill=(206, 168, 72, 255))
    d.text((34, 22), "PURDUE ENGINEERING  •  TEAM DESIGN REVIEW", fill=(248, 246, 240, 255), font=get_font(34, True))
    # Left chart box
    d.rectangle([40, 128, 520, 520], fill=(252, 252, 254, 255), outline=(180, 188, 198, 255), width=3)
    d.text((62, 146), "Structural Load vs. Deflection", fill=(32, 42, 56, 255), font=get_font(26, True))
    d.line([(86, 470), (484, 470)], fill=(44, 48, 54, 255), width=4)
    d.line([(86, 204), (86, 470)], fill=(44, 48, 54, 255), width=4)
    pts1 = [(96 + i * 36, 456 - int(22 * i + 2 * i * i)) for i in range(11)]
    pts2 = [(96 + i * 36, 456 - int(15 * i + 1.4 * i * i)) for i in range(11)]
    d.line(pts1, fill=(36, 112, 188, 255), width=6)
    d.line(pts2, fill=(202, 134, 34, 255), width=6)
    # Right summary bullets
    d.rectangle([552, 128, 984, 520], fill=(28, 34, 44, 255))
    d.text((580, 152), "URSC HDMI COLLABORATION", fill=(224, 188, 92, 255), font=get_font(24, True))
    bullets = [
        "• Prototype Mass: 4.82 kg",
        "• Safety Factor: 2.65x",
        "• Thermal Margin: +18.4 C",
        "• Wind Tunnel Test: Fri 2 PM",
        "• Final Report: Next Tuesday",
    ]
    for i, b in enumerate(bullets):
        d.text((580, 212 + i * 54), b, fill=(236, 240, 244, 255), font=get_font(24, False))
    img.save(OUT / "tex_shreve_tv_study.png")


def gen_whiteboard():
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (246, 248, 248, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 68], fill=(38, 44, 52, 255))
    d.text((28, 16), "SHREVE URSC STUDY BOARD  •  MA 265 / PHYS 172", fill=(238, 206, 108, 255), font=get_font(30, True))
    # Hand-drawn style math/diagrams
    d.text((48, 102), "Eigenvalues: det(A - λI) = 0", fill=(28, 72, 148, 255), font=get_font(32, True))
    d.text((48, 158), "λ₁ = 4,  λ₂ = -2   =>   v₁ = [2, 1]ᵀ", fill=(36, 44, 54, 255), font=get_font(28, False))
    d.line([(44, 218), (540, 218)], fill=(196, 204, 212, 255), width=2)
    d.text((48, 242), "Free-Body Diagram & Momentum:", fill=(168, 42, 38, 255), font=get_font(28, True))
    d.rectangle([82, 314, 224, 412], outline=(34, 42, 52, 255), width=5)
    d.line([(153, 412), (153, 502)], fill=(168, 42, 38, 255), width=5)
    d.line([(224, 363), (344, 363)], fill=(32, 128, 76, 255), width=5)
    d.text((262, 326), "F = ma", fill=(32, 128, 76, 255), font=get_font(28, True))
    d.text((170, 464), "mg", fill=(168, 42, 38, 255), font=get_font(26, True))
    # Right side weekly schedule
    d.rectangle([580, 96, 984, 536], outline=(168, 176, 186, 255), width=3)
    d.text((606, 114), "FLOOR STUDY GROUP", fill=(32, 42, 56, 255), font=get_font(26, True))
    for i, ln in enumerate(["MON 7 PM — Calc III Review", "TUE 8 PM — CS 159 C Lab", "WED 6 PM — Chem 115 Quiz", "THU 7 PM — Statics HW 9", "SUN 3 PM — Shreve Club Mtg"]):
        d.text((606, 174 + i * 64), ln, fill=(44, 52, 64, 255), font=get_font(23, False))
    img.save(OUT / "tex_shreve_whiteboard.png")


def gen_exit_sign():
    W, H = 512, 192
    img = Image.new("RGBA", (W, H), (22, 26, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], fill=(18, 22, 26, 255), outline=(172, 178, 186, 255), width=6)
    center_text(d, W, 34, "EXIT", get_font(102, True), (44, 236, 112, 255))
    d.polygon([(36, 96), (76, 62), (76, 130)], fill=(44, 236, 112, 255))
    d.polygon([(W - 36, 96), (W - 76, 62), (W - 76, 130)], fill=(44, 236, 112, 255))
    img.save(OUT / "tex_shreve_exit.png")


def gen_boiler_poster():
    W, H = 512, 640
    img = Image.new("RGBA", (W, H), (18, 18, 20, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, W - 17, H - 17], outline=(206, 168, 72, 255), width=8)
    center_text(d, W, 52, "PURDUE", get_font(72, True), (206, 168, 72, 255))
    center_text(d, W, 138, "BOILERMAKERS", get_font(42, True), (246, 244, 238, 255))
    # Stylized geometric Bell Tower silhouette in gold
    cx = W // 2
    d.polygon([(cx - 42, 460), (cx + 42, 460), (cx + 30, 240), (cx - 30, 240)], fill=(206, 168, 72, 255))
    d.polygon([(cx - 36, 240), (cx + 36, 240), (cx, 192)], fill=(232, 198, 102, 255))
    d.ellipse([cx - 16, 262, cx + 16, 294], fill=(22, 22, 26, 255), outline=(248, 244, 232, 255), width=4)
    d.rectangle([cx - 64, 460, cx + 64, 492], fill=(168, 136, 56, 255))
    center_text(d, W, 526, "BOILER UP!  •  EST. 1869", get_font(28, True), (232, 198, 102, 255))
    img.save(OUT / "tex_shreve_boiler_poster.png")


def gen_laundry_sign():
    W, H = 768, 384
    img = Image.new("RGBA", (W, H), (242, 244, 246, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 84], fill=(32, 46, 66, 255))
    center_text(d, W, 22, "SHREVE HALL CENTRAL LAUNDRY", get_font(34, True), (242, 206, 98, 255))
    d.rectangle([16, 98, W - 17, H - 17], outline=(54, 72, 94, 255), width=4)
    lines = [
        "• HE LIQUID DETERGENT ONLY — NO PODS IN DISPENSER",
        "• TAP PURDUE ID / BOILEREXPRESS AT KIOSK",
        "• CHECK MACHINE STATUS ONLINE VIA LAUNDRYVIEW",
        "• CLEAN LINT TRAP AFTER EVERY DRYER CYCLE",
    ]
    for i, ln in enumerate(lines):
        d.text((42, 132 + i * 56), ln, fill=(32, 38, 46, 255), font=get_font(23, True))
    img.save(OUT / "tex_shreve_laundry_sign.png")


if __name__ == "__main__":
    gen_ext_plaque()
    gen_lobby_heritage()
    gen_ursc_sign()
    gen_front_desk()
    gen_it_screen()
    gen_tv_study()
    gen_whiteboard()
    gen_exit_sign()
    gen_boiler_poster()
    gen_laundry_sign()
    print("Generated 10 Shreve Hall textures in", OUT)
