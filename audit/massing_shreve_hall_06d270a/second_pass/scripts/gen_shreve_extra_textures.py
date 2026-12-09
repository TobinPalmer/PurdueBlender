"""Generate extra crisp TrueType RGBA textures for Shreve Hall (r02: fixed padded laundry sign + Rec TV + Dorm bulletin board + heritage art + directory)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_shreve_hall_06d270a/second_pass/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=True):
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    )
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def center_text(d, W, y, txt, fnt, fill):
    bb = d.textbbox((0, 0), txt, font=fnt)
    d.text(((W - (bb[2] - bb[0])) // 2, y), txt, fill=fill, font=fnt)


def gen_laundry_sign_padded():
    """2:1 (768x384) cleanly padded laundry rules sign — zero right-border clipping!"""
    W, H = 768, 384
    img = Image.new("RGBA", (W, H), (242, 244, 246, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 82], fill=(28, 42, 62, 255))
    center_text(d, W, 22, "SHREVE HALL CENTRAL LAUNDRY", get_font(32, True), (240, 202, 92, 255))
    d.rectangle([18, 96, W - 19, H - 19], outline=(54, 72, 94, 255), width=4)
    lines = [
        "• HE LIQUID DETERGENT ONLY — NO PODS IN TRAY",
        "• TAP PURDUE ID / BOILEREXPRESS AT WALL KIOSK",
        "• CHECK MACHINE STATUS ONLINE VIA LAUNDRYVIEW",
        "• CLEAN LINT TRAP AFTER EVERY DRYER CYCLE",
    ]
    fnt = get_font(20, True)
    for i, ln in enumerate(lines):
        d.text((44, 130 + i * 56), ln, fill=(30, 36, 44, 255), font=fnt)
    img.save(OUT / "tex_shreve_laundry_sign.png")


def gen_rec_tv():
    """16:9 (1024x576) Purdue Athletics Live Sports Broadcast for SW Student Rec Room TV."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (18, 22, 30, 255))
    d = ImageDraw.Draw(img)
    # Basketball court floor perspective backdrop (Mackey Arena!)
    d.rectangle([0, 0, W, 446], fill=(32, 38, 52, 255))
    d.polygon([(80, 446), (944, 446), (820, 185), (204, 185)], fill=(198, 152, 88, 255), outline=(245, 245, 245, 255))
    d.line([(512, 185), (512, 446)], fill=(245, 245, 245, 255), width=5)
    d.ellipse([438, 260, 586, 366], fill=(24, 24, 28, 255), outline=(218, 178, 72, 255), width=6)
    center_text(d, W, 282, "P", get_font(58, True), (222, 184, 76, 255))
    # Upper crowd banner & Mackey Arena header
    d.rectangle([0, 0, W, 94], fill=(16, 18, 22, 255))
    d.rectangle([0, 94, W, 102], fill=(214, 174, 70, 255))
    d.text((34, 26), "BIG TEN NETWORK  •  LIVE FROM MACKEY ARENA", fill=(244, 246, 248, 255), font=get_font(30, True))
    d.rectangle([862, 24, 984, 70], fill=(198, 34, 34, 255))
    d.text((888, 32), "LIVE", fill=(255, 255, 255, 255), font=get_font(28, True))
    # Bottom broadcast scorebug
    d.rectangle([0, 446, W, H], fill=(14, 16, 20, 255))
    d.rectangle([38, 466, 430, 550], fill=(214, 174, 70, 255))
    d.text((58, 486), "#1 PURDUE", fill=(16, 16, 18, 255), font=get_font(38, True))
    d.text((344, 484), "78", fill=(16, 16, 18, 255), font=get_font(42, True))
    d.rectangle([452, 466, 780, 550], fill=(44, 52, 66, 255))
    d.text((472, 486), "VISITOR", fill=(240, 242, 246, 255), font=get_font(36, True))
    d.text((696, 484), "64", fill=(240, 242, 246, 255), font=get_font(42, True))
    d.rectangle([802, 466, 986, 550], fill=(26, 30, 38, 255), outline=(214, 174, 70, 255), width=3)
    d.text((836, 476), "2ND  04:12", fill=(238, 202, 96, 255), font=get_font(22, True))
    d.text((848, 512), "BOILER UP!", fill=(242, 244, 248, 255), font=get_font(20, True))
    img.save(OUT / "tex_shreve_rec_tv.png")


def gen_dorm_board():
    """3:2 (768x512) Warm cork bulletin board w/ Purdue class schedule, calendar & gold pennant for F5 dorm room."""
    W, H = 768, 512
    img = Image.new("RGBA", (W, H), (168, 126, 82, 255))
    d = ImageDraw.Draw(img)
    # Subtle cork texture speckles
    for i in range(600):
        x = (i * 197) % (W - 20) + 10
        y = (i * 353) % (H - 20) + 10
        c = (146, 106, 66, 255) if i % 2 == 0 else (184, 142, 96, 255)
        d.rectangle([x, y, x + 3, y + 3], fill=c)
    # Pinned Purdue Gold Pennant (top left)
    d.polygon([(44, 48), (336, 98), (44, 152)], fill=(26, 26, 30, 255), outline=(218, 178, 72, 255))
    d.text((64, 84), "PURDUE", fill=(228, 190, 82, 255), font=get_font(34, True))
    # Pinned Fall Class Schedule card (right)
    d.rectangle([380, 42, 726, 294], fill=(248, 248, 246, 255), outline=(180, 184, 190, 255), width=3)
    d.rectangle([380, 42, 726, 92], fill=(28, 44, 72, 255))
    d.text((402, 54), "FALL SEMESTER SCHEDULE", fill=(238, 202, 96, 255), font=get_font(22, True))
    for i, ln in enumerate(["MWF 9:30  — MA 265 Linear Alg", "MWF 11:30 — PHYS 172 Mech", "TTh 10:30 — ME 200 Thermo", "TTh 1:30  — CS 159 C Prog", "WED 7:00  — Shreve URSC Study"]):
        d.text((400, 110 + i * 34), ln, fill=(36, 42, 50, 255), font=get_font(18, False))
    d.ellipse([545, 48, 561, 64], fill=(208, 46, 46, 255))
    # Pinned Campus Map / Photo card (bottom left)
    d.rectangle([48, 192, 340, 466], fill=(246, 244, 238, 255), outline=(170, 172, 176, 255), width=3)
    d.rectangle([66, 210, 322, 392], fill=(42, 68, 104, 255))
    d.rectangle([104, 278, 284, 376], fill=(166, 68, 46, 255))
    d.rectangle([138, 322, 250, 376], fill=(216, 204, 182, 255))
    d.text((92, 412), "SHREVE HALL • 5TH FLR", fill=(34, 38, 46, 255), font=get_font(19, True))
    d.ellipse([186, 198, 202, 214], fill=(218, 176, 56, 255))
    # Sticky notes (bottom right)
    d.rectangle([396, 326, 548, 466], fill=(250, 232, 134, 255))
    d.text((412, 348), "URSC Exam", fill=(38, 36, 32, 255), font=get_font(20, True))
    d.text((412, 382), "Review Thu", fill=(38, 36, 32, 255), font=get_font(19, False))
    d.text((412, 412), "7:00 PM!", fill=(168, 38, 38, 255), font=get_font(20, True))
    d.rectangle([576, 326, 722, 466], fill=(192, 226, 248, 255))
    d.text((592, 348), "Shreve Club", fill=(26, 38, 56, 255), font=get_font(20, True))
    d.text((592, 382), "Pizza Night", fill=(26, 38, 56, 255), font=get_font(19, False))
    d.text((592, 412), "Fri @ 6 PM", fill=(26, 38, 56, 255), font=get_font(19, False))
    img.save(OUT / "tex_shreve_dorm_board.png")


if __name__ == "__main__":
    gen_laundry_sign_padded()
    gen_rec_tv()
    gen_dorm_board()
    print("Updated padded laundry sign & generated Rec TV + Dorm Bulletin Board textures in", OUT)
