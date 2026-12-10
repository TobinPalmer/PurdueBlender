#!/usr/bin/env python3
"""Generate 16 crisp 2x-supersampled TrueType RGBA textures for The Pete Dye Clubhouse (R217)."""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_the_pete_dye_clubhouse_a3a9641/second_pass/textures")
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

GOLD = (212, 168, 52, 255)
GOLD_BRIGHT = (232, 188, 66, 255)
BRONZE = (42, 38, 34, 255)
LIMESTONE = (218, 212, 198, 255)
WHITE = (248, 246, 240, 255)
NAVY = (26, 48, 72, 255)
TEAL = (24, 96, 114, 255)
WALNUT = (44, 34, 26, 255)


def fnt(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def save_2x(img: Image.Image, name: str):
    w, h = img.size
    out = img.resize((w // 2, h // 2), Image.Resampling.LANCZOS)
    out.save(TEX_DIR / name, "PNG")
    print(f"  TEX {name}: {out.size}")


def gen_monument_and_entry():
    # 1. Curved Indiana Limestone Monument Sign ('BOILERHOUSE PRIME | P | THE PETE DYE CLUBHOUSE')
    W, H = 2048, 384
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Left dark bronze Boilerhouse Prime plaque
    dr.rectangle((36, 46, 470, 338), fill=(32, 30, 28, 255), outline=GOLD, width=6)
    dr.text((74, 98), "BOILERHOUSE", font=fnt(FONT_SERIF, 44), fill=GOLD_BRIGHT)
    dr.text((156, 172), "PRIME", font=fnt(FONT_SERIF, 54), fill=WHITE)
    dr.text((92, 258), "STEAKHOUSE • RAW BAR", font=fnt(FONT_REG, 22), fill=GOLD)
    # Center bold Purdue Motion-P emblem on limestone
    dr.polygon([(525, 92), (710, 92), (685, 215), (595, 215), (580, 290), (505, 290)], fill=(38, 36, 34, 255), outline=GOLD, width=8)
    dr.polygon([(588, 134), (648, 134), (636, 178), (578, 178)], fill=LIMESTONE)
    # Right dark bronze architectural lettering: 'THE PETE DYE CLUBHOUSE'
    dr.text((760, 146), "THE PETE DYE CLUBHOUSE", font=fnt(FONT_BOLD, 82), fill=(36, 34, 32, 255))
    save_2x(im, "tex_pdc_monument_sign.png")

    # 2. '1295' Entry Door Transom Numerals (transparent alpha)
    im2 = Image.new("RGBA", (512, 192), (0, 0, 0, 0))
    dr2 = ImageDraw.Draw(im2)
    f = fnt(FONT_BOLD, 112)
    bb = dr2.textbbox((0, 0), "1295", font=f)
    dr2.text(((512 - (bb[2] - bb[0])) // 2, (192 - (bb[3] - bb[1])) // 2 - 10), "1295", font=f, fill=WHITE)
    save_2x(im2, "tex_pdc_entry_1295.png")

    # 3. Boilerhouse Prime Interior Brass Signage (transparent alpha)
    im3 = Image.new("RGBA", (1024, 256), (0, 0, 0, 0))
    dr3 = ImageDraw.Draw(im3)
    f1 = fnt(FONT_SERIF, 76)
    bb1 = dr3.textbbox((0, 0), "BOILERHOUSE PRIME", font=f1)
    dr3.text(((1024 - (bb1[2] - bb1[0])) // 2, 42), "BOILERHOUSE PRIME", font=f1, fill=GOLD_BRIGHT)
    f2 = fnt(FONT_REG, 34)
    bb2 = dr3.textbbox((0, 0), "THE PETE DYE CLUBHOUSE • EST. 2025", font=f2)
    dr3.text(((1024 - (bb2[2] - bb2[0])) // 2, 152), "THE PETE DYE CLUBHOUSE • EST. 2025", font=f2, fill=WHITE)
    save_2x(im3, "tex_pdc_bhp_sign.png")


def gen_flags():
    # 4. US Flag (13 crisp stripes + navy canton w/ 50 white star dots)
    W, H = 960, 520
    im = Image.new("RGBA", (W, H), WHITE)
    dr = ImageDraw.Draw(im)
    sh = H / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle((0, int(i * sh), W, int((i + 1) * sh)), fill=(178, 32, 44, 255))
    cw, ch = int(W * 0.40), int(sh * 7)
    dr.rectangle((0, 0, cw, ch), fill=(26, 44, 92, 255))
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        for c in range(cols):
            sx = int((c + (0.5 if r % 2 == 0 else 1.0)) * (cw / 6.0))
            sy = int((r + 0.5) * (ch / 9.0))
            dr.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), fill=WHITE)
    save_2x(im, "tex_pdc_flag_us.png")

    # 5. Purdue Black-and-Gold Motion-P Flag
    im2 = Image.new("RGBA", (960, 520), (22, 22, 24, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((16, 16, W - 16, H - 16), outline=GOLD, width=10)
    dr2.polygon([(310, 95), (675, 95), (630, 315), (445, 315), (415, 430), (265, 430)], fill=GOLD_BRIGHT, outline=WHITE, width=10)
    dr2.polygon([(425, 165), (560, 165), (538, 245), (408, 245)], fill=(22, 22, 24, 255))
    save_2x(im2, "tex_pdc_flag_purdue.png")

    # 6. PGA of America White Flag
    im3 = Image.new("RGBA", (960, 520), (246, 246, 244, 255))
    dr3 = ImageDraw.Draw(im3)
    dr3.rectangle((18, 18, W - 18, H - 18), outline=NAVY, width=10)
    f_pga = fnt(FONT_SERIF, 168)
    bb = dr3.textbbox((0, 0), "PGA", font=f_pga)
    dr3.text(((W - (bb[2] - bb[0])) // 2, 118), "PGA", font=f_pga, fill=NAVY)
    f_sub = fnt(FONT_BOLD, 44)
    bb2 = dr3.textbbox((0, 0), "OF AMERICA • 1916", font=f_sub)
    dr3.text(((W - (bb2[2] - bb2[0])) // 2, 336), "OF AMERICA • 1916", font=f_sub, fill=NAVY)
    save_2x(im3, "tex_pdc_flag_pga.png")


def gen_interior_art_and_carpet():
    # 7. Iconic Pete & Alice Dye Portrait in Two-Story Wine Wall (ces_web_06.jpg!)
    W, H = 960, 640
    im = Image.new("RGBA", (W, H), (146, 192, 228, 255))
    dr = ImageDraw.Draw(im)
    # Soft rolling golf course landscape backdrop
    for y in range(280, H):
        g = int(120 + (y - 280) * 0.16)
        dr.line((0, y, W, y), fill=(96, min(195, g), 76, 255))
    dr.ellipse((620, 120, 920, 340), fill=(68, 112, 62, 255))
    dr.ellipse((520, 165, 760, 330), fill=(82, 128, 70, 255))
    # Alice Dye (left, warm cream sweater & silver hair)
    dr.ellipse((245, 340, 445, 660), fill=(238, 234, 222, 255))
    dr.ellipse((282, 175, 412, 320), fill=(224, 186, 158, 255))
    dr.arc((272, 162, 422, 290), 175, 365, fill=(226, 224, 218, 255), width=26)
    # Pete Dye (right, navy polo & signature white golf cap!)
    dr.ellipse((430, 320, 650, 660), fill=(36, 68, 108, 255))
    dr.ellipse((468, 162, 604, 314), fill=(218, 176, 146, 255))
    dr.chord((462, 118, 610, 228), 180, 360, fill=WHITE)
    dr.rectangle((454, 174, 618, 198), fill=(228, 228, 224, 255))
    # Subtle brass museum plaque caption strip at bottom
    dr.rectangle((0, H - 56, W, H), fill=(34, 28, 22, 220))
    f = fnt(FONT_SERIF, 28)
    t = "PETE & ALICE DYE  •  PURDUE GOLF ARCHITECTS"
    bb = dr.textbbox((0, 0), t, font=f)
    dr.text(((W - (bb[2] - bb[0])) // 2, H - 44), t, font=f, fill=GOLD_BRIGHT)
    save_2x(im, "tex_pdc_pete_alice_portrait.png")

    # 8. Giant Black-Framed Golf Scorecard Collage Mosaic (ktgy_bhp_09.jpg behind Host Stand!)
    W, H = 960, 1152
    im2 = Image.new("RGBA", (W, H), (22, 22, 24, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((90, 90, W - 90, H - 90), fill=(232, 226, 212, 255))
    rng = random.Random(42)
    cols_sc = [(240, 236, 226, 255), (226, 232, 228, 255), (238, 230, 214, 255), (228, 224, 216, 255)]
    for k in range(52):
        x0 = rng.randint(102, W - 260)
        y0 = rng.randint(102, H - 240)
        cw, ch = rng.randint(120, 190), rng.randint(90, 150)
        dr2.rectangle((x0, y0, x0 + cw, y0 + ch), fill=cols_sc[k % 4], outline=(62, 58, 52, 255), width=3)
        for r in range(1, 5):
            yy = y0 + int(ch * r / 5)
            dr2.line((x0 + 6, yy, x0 + cw - 6, yy), fill=(115, 110, 102, 255), width=2)
        for c in range(1, 6):
            xx = x0 + int(cw * c / 6)
            dr2.line((xx, y0 + 6, xx, y0 + ch - 6), fill=(135, 130, 122, 255), width=1)
    save_2x(im2, "tex_pdc_scorecard_art.png")

    # 9. Iconic Purdue Gold, Blue & Charcoal Plaid Dining Carpet (ktgy_bhp_02.jpg!)
    S = 1024
    im3 = Image.new("RGBA", (S, S), (168, 118, 30, 255))
    dr3 = ImageDraw.Draw(im3)
    # Warm ochre/gold squares crossed by bold cream, slate-blue & charcoal tartan bands
    for off in (0, 512):
        dr3.rectangle((off, 0, off + 130, S), fill=(42, 46, 52, 255))
        dr3.rectangle((0, off, S, off + 130), fill=(42, 46, 52, 255))
        dr3.rectangle((off + 146, 0, off + 216, S), fill=(46, 110, 148, 255))
        dr3.rectangle((0, off + 146, S, off + 216), fill=(46, 110, 148, 255))
        dr3.rectangle((off + 128, 0, off + 146, S), fill=(228, 224, 212, 255))
        dr3.rectangle((0, off + 128, S, off + 146), fill=(228, 224, 212, 255))
        dr3.rectangle((off + 216, 0, off + 232, S), fill=(228, 224, 212, 255))
        dr3.rectangle((0, off + 216, S, off + 232), fill=(228, 224, 212, 255))
        # Subtle gold overcheck
        dr3.rectangle((off + 356, 0, off + 372, S), fill=(208, 162, 54, 255))
        dr3.rectangle((0, off + 356, S, off + 372), fill=(208, 162, 54, 255))
    save_2x(im3, "tex_pdc_plaid_carpet.png")

    # 10. Backlit Vintage Purdue Pennant Memorabilia Cubby (bhp_web_03.jpg!)
    W, H = 640, 800
    im4 = Image.new("RGBA", (W, H), (168, 108, 32, 255))
    dr4 = ImageDraw.Draw(im4)
    dr4.rectangle((18, 18, W - 18, H - 18), outline=(42, 28, 16, 255), width=22)
    dr4.polygon([(140, 85), (500, 85), (320, 725)], fill=(30, 26, 22, 255), outline=GOLD, width=8)
    for idx, ch in enumerate("PURDUE"):
        dr4.text((286, 200 + idx * 64), ch, font=fnt(FONT_BOLD, 56), fill=GOLD_BRIGHT)
    save_2x(im4, "tex_pdc_cubby_pennant.png")

    # 11. Backlit Brass-Mesh Private Whiskey Lockers Grid (bhp_web_02.jpg!)
    W, H = 1024, 768
    im5 = Image.new("RGBA", (W, H), (26, 24, 22, 255))
    dr5 = ImageDraw.Draw(im5)
    cols, rows = 6, 3
    cw, rh = (W - 60) // cols, (H - 60) // rows
    for c in range(cols):
        for r in range(rows):
            x0, y0 = 30 + c * cw + 10, 30 + r * rh + 10
            x1, y1 = x0 + cw - 20, y0 + rh - 20
            dr5.rectangle((x0, y0, x1, y1), fill=(215, 164, 88, 255), outline=(48, 42, 36, 255), width=6)
            # Whiskey bottle silhouette inside each glowing locker
            bx = (x0 + x1) // 2
            dr5.rectangle((bx - 24, y0 + 78, bx + 24, y1 - 14), fill=(116, 56, 18, 255))
            dr5.rectangle((bx - 10, y0 + 38, bx + 10, y0 + 82), fill=(88, 42, 14, 255))
            dr5.rectangle((bx - 20, y0 + 105, bx + 20, y0 + 148), fill=(238, 230, 212, 255))
            # Fine dark brass mesh grid over locker door
            for gx in range(x0 + 12, x1, 14):
                dr5.line((gx, y0, gx, y1), fill=(44, 38, 32, 210), width=2)
            for gy in range(y0 + 12, y1, 14):
                dr5.line((x0, gy, x1, gy), fill=(44, 38, 32, 210), width=2)
    save_2x(im5, "tex_pdc_whiskey_lockers.png")

    # 12. Backlit Wine Rack Wall Grid (ces_web_04.jpg & ces_web_06.jpg!)
    W, H = 768, 1280
    im6 = Image.new("RGBA", (W, H), (28, 24, 20, 255))
    dr6 = ImageDraw.Draw(im6)
    for col in range(3):
        x0 = 28 + col * 244
        x1 = x0 + 216
        dr6.rectangle((x0, 24, x1, H - 24), fill=(52, 42, 30, 255), outline=(232, 198, 128, 255), width=8)
        for row in range(18):
            ry = 48 + row * 66
            dr6.rectangle((x0 + 18, ry + 14, x1 - 48, ry + 42), fill=(24, 32, 24, 255), outline=(92, 78, 52, 255), width=2)
            dr6.rectangle((x1 - 48, ry + 22, x1 - 14, ry + 34), fill=(28, 36, 26, 255))
            dr6.rectangle((x0 + 52, ry + 18, x0 + 116, ry + 38), fill=(234, 224, 200, 255))
    save_2x(im6, "tex_pdc_wine_cellar.png")


def gen_clubhouse_f1_textures():
    # 13. Pro Shop Sign ('BIRCK BOILERMAKER GOLF COMPLEX • PRO SHOP')
    W, H = 1024, 320
    im = Image.new("RGBA", (W, H), (30, 32, 34, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((14, 14, W - 14, H - 14), outline=GOLD, width=8)
    f1 = fnt(FONT_SERIF, 62)
    t1 = "PETE DYE CLUBHOUSE"
    bb1 = dr.textbbox((0, 0), t1, font=f1)
    dr.text(((W - (bb1[2] - bb1[0])) // 2, 54), t1, font=f1, fill=GOLD_BRIGHT)
    f2 = fnt(FONT_BOLD, 48)
    t2 = "GOLF PRO SHOP  •  CHECK-IN"
    bb2 = dr.textbbox((0, 0), t2, font=f2)
    dr.text(((W - (bb2[2] - bb2[0])) // 2, 166), t2, font=f2, fill=WHITE)
    save_2x(im, "tex_pdc_proshop_sign.png")

    # 14. Framed Ackerman-Allen & Kampen-Cosler Course Map Print
    W, H = 960, 640
    im2 = Image.new("RGBA", (W, H), (242, 238, 226, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((22, 22, W - 22, H - 22), outline=WALNUT, width=14)
    dr2.rectangle((56, 56, W - 56, 460), fill=(72, 118, 66, 255), outline=BRONZE, width=4)
    # Stylized golf holes, fairways, water hazard & bunkers
    dr2.ellipse((120, 120, 380, 240), fill=(98, 152, 82, 255))
    dr2.ellipse((350, 210, 680, 360), fill=(98, 152, 82, 255))
    dr2.ellipse((620, 110, 840, 260), fill=(56, 108, 144, 255))
    for bx, by in ((310, 175), (490, 255), (650, 325), (210, 315)):
        dr2.ellipse((bx, by, bx + 54, by + 32), fill=(236, 228, 198, 255))
    f = fnt(FONT_SERIF, 32)
    t = "ACKERMAN-ALLEN & KAMPEN-COSLER"
    bb = dr2.textbbox((0, 0), t, font=f)
    dr2.text(((W - (bb[2] - bb[0])) // 2, 494), t, font=f, fill=WALNUT)
    f_s = fnt(FONT_REG, 22)
    ts = "BIRCK BOILERMAKER GOLF COMPLEX  •  PETE DYE DESIGN"
    bbs = dr2.textbbox((0, 0), ts, font=f_s)
    dr2.text(((W - (bbs[2] - bbs[0])) // 2, 548), ts, font=f_s, fill=(92, 84, 72, 255))
    save_2x(im2, "tex_pdc_course_map.png")

    # 17. Unique Framed Vintage 'PURDUE BOILERMAKER GOLF' Heritage Poster (for 19th Hole Grill `04_int`!)
    W, H = 960, 640
    im5 = Image.new("RGBA", (W, H), (28, 30, 32, 255))
    dr5 = ImageDraw.Draw(im5)
    dr5.rectangle((20, 20, W - 20, H - 20), outline=GOLD, width=12)
    dr5.rectangle((42, 42, W - 42, H - 42), outline=(112, 92, 52, 255), width=4)
    # Stylized golden 18th green & championship pin flag emblem
    dr5.ellipse((190, 120, 770, 360), fill=(36, 74, 42, 255), outline=GOLD, width=5)
    dr5.line((480, 145, 480, 305), fill=WHITE, width=7)
    dr5.polygon([(480, 148), (585, 178), (480, 210)], fill=GOLD_BRIGHT)
    dr5.ellipse((468, 298, 492, 312), fill=(18, 20, 22, 255))
    f5 = fnt(FONT_SERIF, 48)
    t5 = "PURDUE BOILERMAKER GOLF"
    bb5 = dr5.textbbox((0, 0), t5, font=f5)
    dr5.text(((W - (bb5[2] - bb5[0])) // 2, 405), t5, font=f5, fill=GOLD_BRIGHT)
    f5s = fnt(FONT_BOLD, 28)
    t5s = "CHAMPIONSHIP TRADITION  •  EST. 1933"
    bb5s = dr5.textbbox((0, 0), t5s, font=f5s)
    dr5.text(((W - (bb5s[2] - bb5s[0])) // 2, 488), t5s, font=f5s, fill=WHITE)
    save_2x(im5, "tex_pdc_art_boiler_golf.png")

    # 18. Unique Framed Pete Dye Typography Print (for Golfer Locker Room `05_int`!)
    W, H = 960, 640
    im6 = Image.new("RGBA", (W, H), (240, 234, 220, 255))
    dr6 = ImageDraw.Draw(im6)
    dr6.rectangle((22, 22, W - 22, H - 22), outline=WALNUT, width=16)
    dr6.rectangle((48, 48, W - 48, H - 48), outline=GOLD, width=5)
    fq1 = fnt(FONT_SERIF, 44)
    for idx_q, line in enumerate(('"A GREAT GOLF COURSE', 'TESTS EVERY CLUB IN THE BAG."')):
        bbq = dr6.textbbox((0, 0), line, font=fq1)
        dr6.text(((W - (bbq[2] - bbq[0])) // 2, 175 + idx_q * 74), line, font=fq1, fill=WALNUT)
    dr6.line((320, 365, 640, 365), fill=GOLD, width=6)
    fq2 = fnt(FONT_BOLD, 34)
    t_pd = "— PETE DYE, ARCHITECT"
    bbpd = dr6.textbbox((0, 0), t_pd, font=fq2)
    dr6.text(((W - (bbpd[2] - bbpd[0])) // 2, 405), t_pd, font=fq2, fill=(116, 86, 36, 255))
    fq3 = fnt(FONT_REG, 24)
    t_loc = "BIRCK BOILERMAKER GOLF COMPLEX  •  WEST LAFAYETTE"
    bbloc = dr6.textbbox((0, 0), t_loc, font=fq3)
    dr6.text(((W - (bbloc[2] - bbloc[0])) // 2, 480), t_loc, font=fq3, fill=(84, 78, 68, 255))
    save_2x(im6, "tex_pdc_art_pete_quote.png")

    # 15. Golf Complex Leaderboard TV Screen (19th Hole Bar & Pro Shop)
    W, H = 1024, 576
    im3 = Image.new("RGBA", (W, H), (22, 26, 30, 255))
    dr3 = ImageDraw.Draw(im3)
    dr3.rectangle((0, 0, W, 94), fill=(16, 18, 20, 255))
    dr3.text((40, 24), "BIRCK BOILERMAKER GOLF  |  LEADERBOARD", font=fnt(FONT_BOLD, 34), fill=GOLD_BRIGHT)
    rows = [
        ("1", "PURDUE BOILERMAKERS", "-11", "F"),
        ("2", "ACKERMAN-ALLEN OPEN", "-8", "F"),
        ("3", "KAMPEN-COSLER INVIT.", "-6", "16"),
        ("4", "BIG TEN CHAMPIONSHIP", "-4", "15"),
        ("5", "WEST LAFAYETTE AM", "-2", "14"),
    ]
    for i, (pos, nm, sc, thru) in enumerate(rows):
        y = 126 + i * 82
        bg = (34, 40, 48, 255) if i % 2 == 0 else (28, 32, 38, 255)
        dr3.rectangle((36, y, W - 36, y + 66), fill=bg, outline=(62, 68, 76, 255), width=2)
        dr3.text((64, y + 14), pos, font=fnt(FONT_BOLD, 34), fill=GOLD_BRIGHT)
        dr3.text((140, y + 14), nm, font=fnt(FONT_BOLD, 32), fill=WHITE)
        dr3.text((735, y + 14), sc, font=fnt(FONT_BOLD, 34), fill=(116, 224, 136, 255))
        dr3.text((880, y + 14), thru, font=fnt(FONT_REG, 32), fill=WHITE)
    save_2x(im3, "tex_pdc_tv_leaderboard.png")

    # 16. Illuminated Green EXIT Sign
    im4 = Image.new("RGBA", (512, 256), (26, 28, 30, 255))
    dr4 = ImageDraw.Draw(im4)
    dr4.rectangle((18, 18, 494, 238), fill=(18, 138, 66, 255), outline=(228, 232, 236, 255), width=10)
    f4 = fnt(FONT_BOLD, 132)
    bb4 = dr4.textbbox((0, 0), "EXIT", font=f4)
    dr4.text(((512 - (bb4[2] - bb4[0])) // 2, (256 - (bb4[3] - bb4[1])) // 2 - 14), "EXIT", font=f4, fill=WHITE)
    save_2x(im4, "tex_pdc_exit_sign.png")


def main():
    gen_monument_and_entry()
    gen_flags()
    gen_interior_art_and_carpet()
    gen_clubhouse_f1_textures()


if __name__ == "__main__":
    main()
