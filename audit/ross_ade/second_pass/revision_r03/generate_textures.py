"""Generate 14 high-resolution 2x-supersampled antialiased RGBA textures for R140 Ross-Ade Stadium."""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/ross_ade/second_pass/revision_r03/textures")
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD_SANS = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_SERIF = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_ARIAL_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    for p in (path, FONT_ARIAL_B, FONT_SERIF):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_motion_p(draw: ImageDraw.ImageDraw, cx: float, cy: float, h: float,
                  fill=(206, 184, 136, 255), outline=(18, 18, 20, 255), white_trim=True):
    """Draw a crisp Purdue Motion P (italicized forward-leaning block P with sharp serifs & counter)."""
    # Normalized coordinates in [-0.72..0.72] x [-0.50..0.50], sheared right by +0.26*y_up
    def pt(nx, ny):
        # ny: +0.5 is top, -0.5 is bottom -> screen y decreases going up
        sx = cx + (nx + 0.24 * ny) * h
        sy = cy - ny * h
        return (sx, sy)

    outer = [
        pt(-0.56, -0.50), pt(0.06, -0.50), pt(0.06, -0.34), pt(-0.08, -0.34),
        pt(-0.08, -0.10), pt(0.32, -0.10), pt(0.56, 0.06), pt(0.56, 0.34),
        pt(0.34, 0.50), pt(-0.56, 0.50), pt(-0.56, 0.34), pt(-0.42, 0.34),
        pt(-0.42, -0.34), pt(-0.56, -0.34),
    ]
    inner = [
        pt(-0.08, 0.08), pt(0.18, 0.08), pt(0.26, 0.15), pt(0.26, 0.27),
        pt(0.18, 0.34), pt(-0.08, 0.34),
    ]
    if white_trim:
        draw.polygon(outer, fill=(248, 248, 245, 255))
        draw.line(outer + [outer[0]], fill=(248, 248, 245, 255), width=max(4, int(h * 0.085)), joint="curve")
    draw.polygon(outer, fill=outline)
    draw.line(outer + [outer[0]], fill=outline, width=max(3, int(h * 0.048)), joint="curve")
    draw.polygon(outer, fill=fill, outline=outline)
    draw.line(outer + [outer[0]], fill=outline, width=max(2, int(h * 0.028)), joint="curve")
    # Counter hole
    draw.polygon(inner, fill=outline)
    inner2 = [
        pt(-0.04, 0.12), pt(0.15, 0.12), pt(0.21, 0.17), pt(0.21, 0.25),
        pt(0.15, 0.30), pt(-0.04, 0.30),
    ]
    draw.polygon(inner2, fill=(24, 24, 26, 255))


def draw_centered_text(draw, cx, cy, text, font, fill, stroke_width=0, stroke_fill=None):
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, font=font, fill=fill,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


def save_ss(im: Image.Image, name: str, out_size: tuple[int, int]):
    out = im.resize(out_size, Image.Resampling.LANCZOS)
    out.save(OUT_DIR / name)
    print(f"SAVED {name} {out_size}")


def make_field_rohrman():
    """120-yard (109.73m) x 53.33-yard (48.77m) Rohrman Field turf texture!
    UV mapping: u=0 (West sideline) -> u=1 (East sideline); v=0 (South endzone back V=-77.08) -> v=1 (North endzone back V=+32.64).
    Note: PIL y=0 is TOP = UV v=1 (NORTH endzone PURDUE), PIL y=H is BOTTOM = UV v=0 (SOUTH endzone BOILERMAKERS)!"""
    W, H = 1536, 3072
    im = Image.new("RGBA", (W, H), (48, 98, 36, 255))
    dr = ImageDraw.Draw(im)

    # 24 five-yard mowing stripes across 120 yards (each 5 yds = H / 24 = 128 px)
    yd_px = H / 120.0
    for i in range(24):
        y0 = int(round(i * 5 * yd_px))
        y1 = int(round((i + 1) * 5 * yd_px))
        col = (44, 92, 34, 255) if (i % 2 == 0) else (58, 114, 43, 255)
        dr.rectangle([0, y0, W, y1], fill=col)

    # Subtle micro turf blade grain
    for gx in range(0, W, 16):
        dr.line([(gx, 0), (gx, H)], fill=(0, 0, 0, 7), width=1)

    # Black painted North End Zone (top 0..10 yds) & South End Zone (bottom 110..120 yds)
    ez_h = int(round(10 * yd_px))
    dr.rectangle([16, 16, W - 16, ez_h - 4], fill=(22, 24, 26, 255))
    dr.rectangle([16, H - ez_h + 4, W - 16, H - 16], fill=(22, 24, 26, 255))

    # Bold Old Gold PURDUE (North End Zone) & BOILERMAKERS (South End Zone)
    f_ez_n = _font(FONT_IMPACT, 200)
    f_ez_s = _font(FONT_IMPACT, 172)
    draw_centered_text(dr, W * 0.5, ez_h * 0.5, "P U R D U E", f_ez_n,
                       fill=(206, 184, 136, 255), stroke_width=5, stroke_fill=(248, 248, 245, 255))
    draw_centered_text(dr, W * 0.5, H - ez_h * 0.5, "BOILERMAKERS", f_ez_s,
                       fill=(206, 184, 136, 255), stroke_width=4, stroke_fill=(248, 248, 245, 255))

    # Crisp white outer sidelines, endlines & goal lines
    white = (242, 242, 238, 255)
    dr.rectangle([0, 0, W, 18], fill=white)
    dr.rectangle([0, H - 18, W, H], fill=white)
    dr.rectangle([0, 0, 18, H], fill=white)
    dr.rectangle([W - 18, 0, W, H], fill=white)

    # Yard lines every 5 yards from goal line (10) to goal line (110)
    for yd in range(10, 111, 5):
        yy = int(round(yd * yd_px))
        lw = 12 if yd in (10, 110) else 6
        dr.rectangle([18, yy - lw // 2, W - 18, yy + lw // 2], fill=white)

    # Hash marks every 1 yard (NCAA: 60 ft = 37.5% from each sideline -> x = 0.375*W & 0.625*W)
    hx_l, hx_r = int(W * 0.375), int(W * 0.625)
    for yd in range(11, 110):
        if yd % 5 == 0:
            continue
        yy = int(round(yd * yd_px))
        # Sideline ticks + inner NCAA hash marks
        dr.rectangle([22, yy - 2, 46, yy + 2], fill=white)
        dr.rectangle([W - 46, yy - 2, W - 22, yy + 2], fill=white)
        dr.rectangle([hx_l - 14, yy - 2, hx_l + 14, yy + 2], fill=white)
        dr.rectangle([hx_r - 14, yy - 2, hx_r + 14, yy + 2], fill=white)

    # Bold White Yard Numerals (10, 20, 30, 40, 50, 40, 30, 20, 10) rotated facing West & East sidelines
    f_num = _font(FONT_IMPACT, 88)
    for idx, num_s in enumerate(["10", "20", "30", "40", "50", "40", "30", "20", "10"]):
        yy = int(round((20 + idx * 10) * yd_px))
        # Create small rotated stamp for West side (readable from West Pavilion) & East side
        stamp = Image.new("RGBA", (180, 120), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        draw_centered_text(sd, 90, 60, num_s, f_num, white)
        st_w = stamp.rotate(-90, expand=True)
        st_e = stamp.rotate(90, expand=True)
        im.alpha_composite(st_w, (int(W * 0.16) - st_w.width // 2, yy - st_w.height // 2))
        im.alpha_composite(st_e, (int(W * 0.84) - st_e.width // 2, yy - st_e.height // 2))

    # Midfield Giant Purdue Motion P (centered at 50-yd line, rotated to read from West Pavilion!)
    p_stamp = Image.new("RGBA", (620, 460), (0, 0, 0, 0))
    pd = ImageDraw.Draw(p_stamp)
    draw_motion_p(pd, 310, 230, 320, fill=(206, 184, 136, 255), outline=(18, 18, 20, 255), white_trim=True)
    p_rot = p_stamp.rotate(-90, expand=True)
    im.alpha_composite(p_rot, (W // 2 - p_rot.width // 2, H // 2 - p_rot.height // 2))

    # Twin B1G logos at North & South 25-yard lines
    f_b1g = _font(FONT_IMPACT, 66)
    for b_yd, bx_frac, rot_a in ((35, 0.25, -90), (85, 0.75, 90)):
        bs = Image.new("RGBA", (180, 96), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bs)
        draw_centered_text(bd, 90, 48, "B1G", f_b1g, (22, 24, 28, 255), stroke_width=4, stroke_fill=(242, 242, 238, 255))
        br = bs.rotate(rot_a, expand=True)
        im.alpha_composite(br, (int(W * bx_frac) - br.width // 2, int(b_yd * yd_px) - br.height // 2))

    save_ss(im, "RA_Field_Rohrman.png", (1024, 2048))


def make_rohrman_screen():
    W, H = 2048, 768
    im = Image.new("RGBA", (W, H), (14, 16, 20, 255))
    dr = ImageDraw.Draw(im)
    # Side vertical gold/crimson accent ribbons
    dr.rectangle([0, 0, 280, H], fill=(24, 26, 32, 255))
    dr.rectangle([W - 280, 0, W, H], fill=(24, 26, 32, 255))
    dr.rectangle([280, 0, 294, H], fill=(206, 184, 136, 255))
    dr.rectangle([W - 294, 0, W - 280, H], fill=(206, 184, 136, 255))
    # Top banner
    dr.rectangle([294, 0, W - 294, 110], fill=(20, 20, 24, 255))
    draw_centered_text(dr, W * 0.5, 55, "ROHRMAN FIELD  •  ROSS-ADE STADIUM", _font(FONT_BOLD_SANS, 44), (206, 184, 136, 255))
    # Giant center Motion P on dark steel background
    draw_motion_p(dr, W * 0.5, 360, 320, fill=(206, 184, 136, 255), outline=(12, 12, 14, 255), white_trim=True)
    # Bottom live scoreboard strip
    dr.rectangle([294, 590, W - 294, H], fill=(10, 12, 16, 255))
    dr.rectangle([294, 590, W - 294, 598], fill=(206, 184, 136, 255))
    draw_centered_text(dr, 540, 678, "PURDUE  35", _font(FONT_IMPACT, 74), (206, 184, 136, 255))
    draw_centered_text(dr, W * 0.5, 678, "Q4   4:12", _font(FONT_BOLD_SANS, 54), (245, 245, 242, 255))
    draw_centered_text(dr, W - 540, 678, "VISITORS  14", _font(FONT_IMPACT, 70), (220, 224, 230, 255))
    # Side panels
    draw_centered_text(dr, 140, 220, "BOILER", _font(FONT_IMPACT, 64), (206, 184, 136, 255))
    draw_centered_text(dr, 140, 300, "UP!", _font(FONT_IMPACT, 80), (245, 245, 242, 255))
    draw_centered_text(dr, 140, 520, "1ST & 10", _font(FONT_BOLD_SANS, 44), (206, 184, 136, 255))
    draw_centered_text(dr, W - 140, 220, "HAMMER", _font(FONT_IMPACT, 56), (206, 184, 136, 255))
    draw_centered_text(dr, W - 140, 300, "DOWN!", _font(FONT_IMPACT, 68), (245, 245, 242, 255))
    draw_centered_text(dr, W - 140, 520, "BALL ON 32", _font(FONT_BOLD_SANS, 36), (206, 184, 136, 255))
    save_ss(im, "RA_Rohrman_Screen.png", (1024, 384))


def make_rohrman_rear():
    W, H = 2048, 1536
    im = Image.new("RGBA", (W, H), (52, 50, 48, 255))
    dr = ImageDraw.Draw(im)
    # Architectural metal rain-screen grid (6 x 10 panels, S15B!)
    for gx in range(0, W, W // 10):
        dr.line([(gx, 0), (gx, H)], fill=(34, 32, 31, 255), width=6)
    for gy in range(0, H, H // 6):
        dr.line([(0, gy), (W, gy)], fill=(34, 32, 31, 255), width=6)
    draw_centered_text(dr, W * 0.5, 165, "ROHRMAN FIELD", _font(FONT_IMPACT, 92), (218, 214, 204, 255),
                       stroke_width=3, stroke_fill=(24, 24, 26, 255))
    draw_centered_text(dr, W * 0.5, 315, "ROSS-ADE STADIUM", _font(FONT_IMPACT, 168), (218, 214, 204, 255),
                       stroke_width=4, stroke_fill=(24, 24, 26, 255))
    draw_motion_p(dr, W * 0.5, 920, 760, fill=(206, 184, 136, 255), outline=(22, 22, 24, 255), white_trim=True)
    save_ss(im, "RA_Rohrman_Rear.png", (1024, 768))


def make_north_fascia():
    W, H = 4096, 512
    im = Image.new("RGBA", (W, H), (30, 32, 36, 255))
    dr = ImageDraw.Draw(im)
    for gx in range(0, W, 64):
        dr.line([(gx, 0), (gx, H)], fill=(22, 24, 28, 255), width=3)
    draw_motion_p(dr, 540, 256, 300)
    draw_motion_p(dr, W - 540, 256, 300)
    draw_centered_text(dr, W * 0.5, 140, "ROHRMAN FIELD", _font(FONT_IMPACT, 128), (206, 184, 136, 255))
    draw_centered_text(dr, W * 0.5, 335, "ROSS-ADE STADIUM", _font(FONT_IMPACT, 215), (206, 184, 136, 255))
    save_ss(im, "RA_North_Fascia.png", (2048, 256))


def make_north_ribbon():
    W, H = 4096, 384
    im = Image.new("RGBA", (W, H), (16, 17, 20, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 24], fill=(206, 184, 136, 255))
    dr.rectangle([0, H - 24, W, H], fill=(206, 184, 136, 255))
    # Generous horizontal breathing room so Motion P emblems never clip adjacent letters (R02-F04!)
    draw_motion_p(dr, 210, H * 0.5, 190)
    draw_motion_p(dr, W * 0.5, H * 0.5, 190)
    draw_motion_p(dr, W - 210, H * 0.5, 190)
    draw_centered_text(dr, W * 0.275, H * 0.5, "PURDUE FOOTBALL  •  BOILER UP", _font(FONT_IMPACT, 104), (242, 242, 238, 255))
    draw_centered_text(dr, W * 0.725, H * 0.5, "ROSS-ADE STADIUM  •  HAMMER DOWN", _font(FONT_IMPACT, 98), (206, 184, 136, 255))
    save_ss(im, "RA_North_Ribbon.png", (2048, 192))


def make_pavilion_signs():
    for fname, label in [("RA_Pavilion_Purdue.png", "PURDUE UNIVERSITY"),
                         ("RA_Pavilion_RossAde.png", "ROSS-ADE STADIUM")]:
        W, H = 2048, 384
        im = Image.new("RGBA", (W, H), (36, 38, 42, 255))
        dr = ImageDraw.Draw(im)
        draw_centered_text(dr, W * 0.5, H * 0.5, label, _font(FONT_IMPACT, 185),
                           fill=(206, 184, 136, 255), stroke_width=6, stroke_fill=(248, 248, 245, 255))
        save_ss(im, fname, (1024, 192))


def make_motion_p_plaque():
    W, H = 1024, 768
    im = Image.new("RGBA", (W, H), (36, 38, 42, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([28, 28, W - 28, H - 28], outline=(206, 184, 136, 255), width=14)
    draw_motion_p(dr, W * 0.5, H * 0.5, 500)
    save_ss(im, "RA_Motion_P_Gold.png", (512, 384))


def make_tyler_trent():
    """Transparent-background laser-cut Old Gold lettering for open curved black wrought-iron Tyler Trent Student Gate arch (S15B-C!)."""
    W, H = 2048, 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    gold_rich = (206, 162, 60, 255)
    dark_out = (16, 16, 18, 255)
    # Open see-through laser-cut Old Gold lettering with crisp black steel backing outline!
    draw_centered_text(dr, W * 0.21, H * 0.50, "TYLER TRENT", _font(FONT_IMPACT, 146), gold_rich,
                       stroke_width=9, stroke_fill=dark_out)
    dr.ellipse([W * 0.50 - 155, H * 0.50 - 155, W * 0.50 + 155, H * 0.50 + 155],
               fill=(20, 20, 22, 235), outline=gold_rich, width=18)
    dr.ellipse([W * 0.50 - 170, H * 0.50 - 170, W * 0.50 + 170, H * 0.50 + 170],
               outline=dark_out, width=10)
    draw_centered_text(dr, W * 0.50, H * 0.48, "T²", _font(FONT_SERIF, 215), (242, 212, 130, 255),
                       stroke_width=6, stroke_fill=dark_out)
    draw_centered_text(dr, W * 0.79, H * 0.50, "STUDENT GATE", _font(FONT_IMPACT, 142), gold_rich,
                       stroke_width=9, stroke_fill=dark_out)
    save_ss(im, "RA_Tyler_Trent_Gate.png", (1024, 256))


def make_tiller_mural():
    W, H = 2048, 768
    im = Image.new("RGBA", (W, H), (20, 22, 26, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([24, 24, W - 24, H - 24], outline=(206, 184, 136, 255), width=12)
    draw_motion_p(dr, 320, H * 0.5, 360)
    draw_centered_text(dr, 1280, 210, "JOE TILLER TUNNEL", _font(FONT_IMPACT, 135), (206, 184, 136, 255))
    dr.rectangle([720, 315, 1840, 327], fill=(206, 184, 136, 255))
    draw_centered_text(dr, 1280, 440, "BOILER UP  •  HAMMER DOWN", _font(FONT_BOLD_SANS, 78), (245, 245, 242, 255))
    draw_centered_text(dr, 1280, 585, "CRADLE OF QUARTERBACKS  •  EST. 1924", _font(FONT_SERIF, 58), (195, 182, 150, 255))
    save_ss(im, "RA_Tiller_Tunnel_Mural.png", (1024, 384))


def make_lobby_mural():
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (72, 56, 44, 255))
    dr = ImageDraw.Draw(im)
    # Warm sepia architectural heritage collage (matching S19C Gate K elevator murals!)
    dr.rectangle([30, 30, W - 30, H - 30], fill=(92, 72, 54, 255), outline=(206, 184, 136, 255), width=14)
    for k in range(3):
        x0 = 70 + k * 640
        dr.rectangle([x0, 80, x0 + 580, H - 220], fill=(58, 44, 34, 255), outline=(180, 152, 104, 255), width=6)
        # Stylized stadium arches & gridiron silhouettes
        dr.arc([x0 + 60, 180, x0 + 520, 620], 180, 360, fill=(196, 170, 124, 255), width=14)
        for yd in range(6):
            yy = 540 + yd * 40
            dr.line([(x0 + 40, yy), (x0 + 540, yy)], fill=(140, 118, 86, 255), width=4)
    draw_motion_p(dr, W * 0.5, 420, 260)
    draw_centered_text(dr, W * 0.5, H - 125, "ROSS-ADE STADIUM  •  CENTURY OF BOILERMAKER FOOTBALL  •  1924 – 2024",
                       _font(FONT_SERIF, 44), (235, 218, 178, 255))
    save_ss(im, "RA_Lobby_Mural.png", (1024, 512))


def make_concession_menu():
    W, H = 2048, 640
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 155], fill=(18, 18, 20, 255))
    dr.rectangle([0, 155, W, 168], fill=(206, 184, 136, 255))
    draw_centered_text(dr, W * 0.5, 78, "BOILER GRILL  •  GAMEDAY CONCESSIONS", _font(FONT_IMPACT, 88), (206, 184, 136, 255))
    items_l = [("BOILERMAKER BURGER", "$10"), ("ALL-BEEF HOT DOG", "$6"), ("LOADED NACHOS", "$8"), ("BAVARIAN PRETZEL", "$6")]
    items_r = [("CHICKEN TENDERS", "$11"), ("KETTLE POPCORN", "$5"), ("FOUNTAIN SODA", "$4"), ("BOTTLED WATER", "$4")]
    f_it = _font(FONT_BOLD_SANS, 48)
    for i, (nm, pr) in enumerate(items_l):
        y = 230 + i * 95
        dr.text((90, y), nm, font=f_it, fill=(242, 242, 238, 255))
        dr.text((820, y), pr, font=f_it, fill=(206, 184, 136, 255))
    dr.rectangle([1018, 210, 1028, 595], fill=(80, 76, 66, 255))
    for i, (nm, pr) in enumerate(items_r):
        y = 230 + i * 95
        dr.text((1090, y), nm, font=f_it, fill=(242, 242, 238, 255))
        dr.text((1840, y), pr, font=f_it, fill=(206, 184, 136, 255))
    save_ss(im, "RA_Concession_Menu.png", (1024, 320))


def make_press_monitor():
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (14, 20, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 92], fill=(24, 28, 36, 255))
    draw_centered_text(dr, W * 0.5, 46, "SHIVELY MEDIA CENTER  •  LIVE TELEMETRY", _font(FONT_BOLD_SANS, 34), (206, 184, 136, 255))
    # Mini green field diagram on left + stats on right
    dr.rectangle([36, 126, 560, 440], fill=(42, 92, 34, 255), outline=(230, 230, 225, 255), width=4)
    for x in range(88, 540, 52):
        dr.line([(x, 126), (x, 440)], fill=(230, 230, 225, 255), width=2)
    draw_motion_p(dr, 298, 283, 100)
    dr.rectangle([596, 126, 988, 440], fill=(22, 30, 42, 255), outline=(206, 184, 136, 255), width=3)
    for idx, line in enumerate(["PURDUE: 35   OPP: 14", "PASS YDS: 342", "RUSH YDS: 168", "TIME: 04:12  4TH QTR"]):
        dr.text((624, 160 + idx * 66), line, font=_font(FONT_BOLD_SANS, 30), fill=(240, 240, 236, 255))
    dr.rectangle([36, 468, 988, 544], fill=(20, 22, 28, 255))
    draw_centered_text(dr, W * 0.5, 506, "BIG TEN NETWORK  •  ROSS-ADE BROADCAST FEED", _font(FONT_BOLD_SANS, 28), (206, 184, 136, 255))
    save_ss(im, "RA_Press_Monitor.png", (512, 288))


def make_exit_sign():
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (242, 242, 238, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, W - 16, H - 16], outline=(36, 38, 42, 255), width=16)
    draw_centered_text(dr, W * 0.5, H * 0.5, "EXIT", _font(FONT_IMPACT, 148), (208, 22, 22, 255))
    save_ss(im, "RA_Exit_Sign.png", (256, 128))


def make_suite_tv_live():
    """Distinct live Big Ten Network broadcast view for Luxury Suites & Club HDTVs (separate from Press Telemetry!)."""
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (24, 52, 86, 255))
    dr = ImageDraw.Draw(im)
    # Sky & stadium upper tier backdrop
    dr.rectangle([0, 0, W, 175], fill=(82, 124, 172, 255))
    dr.rectangle([0, 175, W, 290], fill=(42, 46, 52, 255))
    for i in range(0, W, 28):
        dr.rectangle([i, 195, i + 20, 275], fill=(140, 130, 108, 255) if (i // 28) % 3 == 0 else (70, 74, 80, 255))
    # Perspective green football field below
    dr.rectangle([0, 290, W, H], fill=(44, 118, 38, 255))
    for k in range(1, 9):
        y = 290 + k * 34
        dr.line([(0, y), (W, y)], fill=(54, 134, 46, 255), width=14)
    for x in range(110, W, 145):
        dr.line([(x, 290), (x + (x - W * 0.5) * 0.35, H)], fill=(238, 240, 235, 255), width=4)
    # Players in black/gold vs white jerseys on the turf
    for px, py, col in [(340, 395, (20, 20, 24, 255)), (410, 410, (20, 20, 24, 255)), (485, 388, (20, 20, 24, 255)),
                        (555, 420, (20, 20, 24, 255)), (625, 392, (235, 235, 230, 255)), (690, 405, (235, 235, 230, 255)),
                        (450, 455, (20, 20, 24, 255)), (585, 448, (235, 235, 230, 255))]:
        dr.ellipse([px - 10, py - 24, px + 10, py - 6], fill=(206, 184, 136, 255))
        dr.rectangle([px - 11, py - 6, px + 11, py + 16], fill=col)
    # Crisp bottom broadcast scorebug
    dr.rectangle([32, 488, W - 32, 552], fill=(16, 18, 22, 242), outline=(206, 184, 136, 255), width=3)
    dr.rectangle([32, 488, 138, 552], fill=(206, 184, 136, 255))
    draw_centered_text(dr, 85, 520, "BTN", _font(FONT_IMPACT, 38), (18, 18, 22, 255))
    draw_centered_text(dr, 330, 520, "PURDUE  35", _font(FONT_IMPACT, 36), (225, 200, 145, 255))
    draw_centered_text(dr, 580, 520, "VISITORS  14", _font(FONT_IMPACT, 34), (240, 240, 238, 255))
    draw_centered_text(dr, 818, 520, "4TH  4:12  •  1ST & 10", _font(FONT_BOLD_SANS, 22), (220, 220, 215, 255))
    # Top-right LIVE badge
    dr.rectangle([W - 180, 26, W - 32, 74], fill=(185, 28, 28, 255))
    draw_centered_text(dr, W - 106, 50, "LIVE HD", _font(FONT_BOLD_SANS, 28), (255, 255, 255, 255))
    save_ss(im, "RA_Suite_TV_Live.png", (512, 288))


def make_lobby_special_relief():
    """Warm bronze/sepia Boilermaker Special locomotive relief mural & ROSS-ADE PAVILION banner for Gate K Lobby (S19C!)."""
    W, H = 1600, 720
    im = Image.new("RGBA", (W, H), (54, 42, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, W - 16, H - 16], outline=(206, 184, 136, 255), width=12)
    dr.rectangle([36, 36, W - 36, H - 36], outline=(138, 114, 78, 255), width=4)
    # Top architectural banner
    draw_centered_text(dr, W * 0.5, 118, "ROSS-ADE PAVILION", _font(FONT_IMPACT, 88), (222, 198, 146, 255))
    dr.line([(180, 178), (W - 180, 178)], fill=(206, 184, 136, 255), width=5)
    # Stylized vintage Boilermaker Special steam locomotive relief silhouette in center
    # Boiler cylinder, smokestack, cab, cowcatcher & 4 spoked drive wheels!
    dr.rectangle([420, 310, 1020, 470], fill=(92, 74, 52, 255), outline=(216, 192, 140, 255), width=6)
    dr.rectangle([980, 235, 1210, 485], fill=(82, 66, 46, 255), outline=(216, 192, 140, 255), width=6)
    dr.rectangle([1020, 275, 1170, 365], fill=(42, 34, 24, 255), outline=(196, 174, 128, 255), width=4)
    dr.rectangle([485, 220, 565, 312], fill=(96, 78, 54, 255), outline=(216, 192, 140, 255), width=5)
    dr.polygon([(420, 405), (305, 515), (420, 515)], fill=(86, 68, 48, 255), outline=(216, 192, 140, 255))
    dr.rectangle([410, 470, 1230, 512], fill=(72, 56, 38, 255), outline=(206, 184, 136, 255), width=4)
    for wx, wr in [(495, 52), (630, 52), (805, 62), (960, 62), (1120, 48)]:
        dr.ellipse([wx - wr, 525 - wr, wx + wr, 525 + wr], fill=(50, 40, 28, 255), outline=(220, 196, 144, 255), width=7)
        dr.ellipse([wx - 14, 525 - 14, wx + 14, 525 + 14], fill=(206, 184, 136, 255))
    dr.line([(200, 588), (W - 200, 588)], fill=(206, 184, 136, 255), width=6)
    draw_centered_text(dr, W * 0.5, 640, "PURDUE BOILERMAKERS  •  BOILERMAKER SPECIAL HERITAGE  •  EST. 1924", _font(FONT_BOLD_SANS, 34), (214, 192, 144, 255))
    save_ss(im, "RA_Lobby_Special_Relief.png", (800, 360))


def make_locker_whiteboard():
    """Coach's gameday X's-and-O's football playbook whiteboard for Team Staging / Locker Alcove."""
    W, H = 1280, 640
    im = Image.new("RGBA", (W, H), (242, 244, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([12, 12, W - 12, H - 12], outline=(46, 50, 56, 255), width=10)
    dr.rectangle([22, 22, W - 22, 108], fill=(24, 26, 30, 255))
    draw_centered_text(dr, W * 0.5, 65, "GAMEDAY KEYS  •  CRADLE OF QUARTERBACKS  •  PLAYBOOK", _font(FONT_IMPACT, 42), (206, 184, 136, 255))
    # Line of scrimmage + offensive O's & defensive X's + gold/red route arrows
    dr.line([(70, 330), (830, 330)], fill=(120, 126, 134, 255), width=4)
    for ox, oy in [(330, 365), (390, 365), (450, 365), (510, 365), (570, 365), (450, 445), (450, 520), (160, 365), (740, 365), (660, 415)]:
        dr.ellipse([ox - 16, oy - 16, ox + 16, oy + 16], outline=(24, 26, 32, 255), width=5)
    for dx, dy in [(350, 275), (430, 275), (510, 275), (590, 275), (390, 210), (520, 210), (170, 235), (735, 235), (450, 155)]:
        dr.line([(dx - 13, dy - 13), (dx + 13, dy + 13)], fill=(182, 34, 34, 255), width=5)
        dr.line([(dx + 13, dy - 13), (dx - 13, dy + 13)], fill=(182, 34, 34, 255), width=5)
    # Route arrows
    dr.line([(160, 345), (160, 190), (310, 140)], fill=(22, 92, 178, 255), width=6)
    dr.line([(740, 345), (740, 220), (575, 165)], fill=(22, 92, 178, 255), width=6)
    dr.line([(660, 398), (660, 285), (795, 245)], fill=(176, 124, 24, 255), width=6)
    # Right-column gameday checklist
    dr.line([(875, 130), (875, 600)], fill=(175, 180, 188, 255), width=4)
    notes = ["1. WIN THE TRENCHES", "2. ZERO TURNOVERS", "3. FAST TEMPO DRIVE", "4. PROTECT ROHRMAN", "5. PLAY 60 MINUTES!"]
    for idx, txt in enumerate(notes):
        dr.text((896, 168 + idx * 82), txt, font=_font(FONT_BOLD_SANS, 24), fill=(26, 28, 34, 255))
    save_ss(im, "RA_Locker_Whiteboard.png", (640, 320))


def main():
    make_field_rohrman()
    make_rohrman_screen()
    make_rohrman_rear()
    make_north_fascia()
    make_north_ribbon()
    make_pavilion_signs()
    make_motion_p_plaque()
    make_tyler_trent()
    make_tiller_mural()
    make_lobby_mural()
    make_concession_menu()
    make_press_monitor()
    make_exit_sign()
    make_suite_tv_live()
    make_lobby_special_relief()
    make_locker_whiteboard()
    print(f"DONE: generated {len(list(OUT_DIR.glob('*.png')))} textures in {OUT_DIR}")


if __name__ == "__main__":
    main()
