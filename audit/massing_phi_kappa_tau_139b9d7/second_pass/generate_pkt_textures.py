"""Generate 16 crisp 2x-supersampled TrueType RGBA textures for Phi Kappa Tau (R213, 416 N Chauncey)."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
TEX_DIR = os.path.join(BASE, "audit/massing_phi_kappa_tau_139b9d7/second_pass/textures")
os.makedirs(TEX_DIR, exist_ok=True)


def _pick(cands):
    for p in cands:
        if os.path.exists(p):
            return p
    return None


F_BOLD = _pick(["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"])
F_REG = _pick(["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"])
F_SERIF = _pick(["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"]) or F_BOLD


def fnt(path, sz):
    return ImageFont.truetype(path, sz) if path else ImageFont.load_default()


def save_2x(im, name):
    out = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
    out.save(os.path.join(TEX_DIR, name), "PNG")
    print(f"Wrote {name} ({out.size[0]}x{out.size[1]})")


def draw_centered(d, text, cx, y, font, fill):
    bb = d.textbbox((0, 0), text, font=font)
    d.text((cx - (bb[2] - bb[0]) // 2, y - bb[1]), text, font=font, fill=fill)


def main():
    # 1. Crimson Serif Greek Letters 'Φ Κ Τ' on transparent alpha (matches pkt_house_416_chauncey.png 1:1!)
    W, H = 1600, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f_g = fnt(F_SERIF, 360)
    txt = "Φ Κ Τ"
    bb = d.textbbox((0, 0), txt, font=f_g)
    tx, ty = (W - (bb[2] - bb[0])) // 2, (H - (bb[3] - bb[1])) // 2 - bb[1]
    d.text((tx + 6, ty + 8), txt, font=f_g, fill=(40, 12, 14, 165))
    d.text((tx, ty), txt, font=f_g, fill=(142, 34, 38, 255))
    save_2x(im, "pkt_pediment_letters_alpha.png")

    # 2. Engraved '416' on transparent alpha for white doorway pediment (new_letters_at_416_chauncey.jpg!)
    W, H = 800, 400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_centered(d, "416", W // 2, 110, fnt(F_SERIF, 170), (74, 72, 68, 255))
    save_2x(im, "pkt_416_header_alpha.png")

    # 3. Authentic Red & White 'FDC' Fire Department Connection Sign (NW brick base, gsv_05!)
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (242, 240, 236, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=(176, 28, 32, 255), width=16)
    draw_centered(d, "FDC", W // 2, 56, fnt(F_BOLD, 142), (176, 28, 32, 255))
    save_2x(im, "pkt_fdc_plaque.png")

    # 4. Grand Foyer Crest Plaque: PHI KAPPA TAU — LAMBDA CHAPTER
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (88, 20, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], outline=(218, 186, 102, 255), width=12)
    d.rectangle([54, 54, W - 54, H - 54], outline=(218, 186, 102, 255), width=4)
    draw_centered(d, "Φ Κ Τ", W // 2, 100, fnt(F_SERIF, 180), (232, 200, 112, 255))
    draw_centered(d, "PHI KAPPA TAU", W // 2, 330, fnt(F_SERIF, 110), (248, 244, 234, 255))
    d.line([280, 480, W - 280, 480], fill=(218, 186, 102, 255), width=6)
    draw_centered(d, "LAMBDA CHAPTER  •  PURDUE UNIVERSITY", W // 2, 530, fnt(F_BOLD, 48), (232, 200, 112, 255))
    draw_centered(d, "FOUNDED NOVEMBER 20, 1920  •  416 N. CHAUNCEY AVE", W // 2, 625, fnt(F_REG, 36), (236, 228, 214, 255))
    draw_centered(d, "LEARNING  •  LEADING  •  SERVING", W // 2, 725, fnt(F_BOLD, 40), (218, 186, 102, 255))
    save_2x(im, "pkt_crest_foyer.png")

    # 5. Fraternity Composite Board (grid of framed brother portraits!)
    W, H = 1600, 1200
    im = Image.new("RGBA", (W, H), (30, 22, 20, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, W - 28, H - 28], outline=(208, 178, 98, 255), width=10)
    draw_centered(d, "PHI KAPPA TAU  •  LAMBDA CHAPTER", W // 2, 72, fnt(F_SERIF, 58), (228, 198, 112, 255))
    draw_centered(d, "PURDUE UNIVERSITY  •  2025–2026 COMPOSITE", W // 2, 152, fnt(F_BOLD, 32), (236, 232, 222, 255))
    shades = [(78, 92, 112), (96, 84, 76), (68, 86, 96), (108, 92, 80), (82, 88, 98)]
    for r in range(5):
        for c in range(8):
            px, py = 120 + c * 172, 240 + r * 175
            d.rectangle([px, py, px + 118, py + 144], fill=shades[(r * 7 + c) % len(shades)] + (255,), outline=(208, 178, 98, 255), width=3)
            # Stylized headshot silhouette
            d.ellipse([px + 34, py + 22, px + 84, py + 76], fill=(214, 184, 156, 255))
            d.pieslice([px + 14, py + 82, px + 104, py + 168], 180, 360, fill=(32, 36, 48, 255))
    save_2x(im, "pkt_composites.png")

    # 6. Crimson & Gold Fraternity Flag Banner (matches new_letters_at_416_chauncey.jpg!)
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (146, 22, 32, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([32, 32, W - 32, H - 32], outline=(238, 200, 56, 255), width=14)
    draw_centered(d, "Φ Κ Τ", W // 2, 220, fnt(F_SERIF, 360), (242, 206, 60, 255))
    save_2x(im, "pkt_flag_banner.png")

    # 7. Study Library Whiteboard
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(146, 150, 156, 255), width=14)
    d.text((72, 60), "LAMBDA CHAPTER STUDY & EVENTS", font=fnt(F_BOLD, 48), fill=(138, 26, 32, 255))
    d.line([72, 128, 1080, 128], fill=(138, 26, 32, 255), width=5)
    lines = [
        ("• ME 270 / MA 265 Review Session — Tue 7:30 PM", (28, 56, 98)),
        ("• SeriousFun Children's Network Fundraiser — Sat 11 AM", (34, 96, 68)),
        ("• Chapter Meeting (3F Chapter Room) — Sun 6:00 PM", (36, 40, 46)),
        ("• Σ F = m a  |  ΔU = Q - W  |  PV = nRT", (28, 56, 98)),
        ("• House GPA Goal: 3.45+  |  Quiet Hours: 10 PM Sun–Thu", (138, 26, 32)),
    ]
    y = 195
    for txt, col in lines:
        d.text((84, y), txt, font=fnt(F_BOLD, 38), fill=col + (255,))
        y += 120
    save_2x(im, "pkt_whiteboard.png")

    # 8. Laundry Sign
    W, H = 1400, 560
    im = Image.new("RGBA", (W, H), (30, 34, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(218, 186, 102, 255), width=10)
    draw_centered(d, "PHI KAPPA TAU HOUSE LAUNDRY", W // 2, 74, fnt(F_BOLD, 68), (246, 242, 232, 255))
    draw_centered(d, "HE DETERGENT ONLY  •  CLEAN LINT TRAPS  •  REMOVE PROMPTLY", W // 2, 215, fnt(F_BOLD, 32), (218, 186, 102, 255))
    draw_centered(d, "416 N. CHAUNCEY AVE  •  3RD FLOOR UTILITY ROOM", W // 2, 330, fnt(F_REG, 36), (220, 226, 234, 255))
    save_2x(im, "pkt_laundry_sign.png")

    # 9. Mackey Arena Purdue Basketball TV Screen
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (22, 26, 34, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 110], fill=(18, 20, 24, 255))
    draw_centered(d, "PURDUE BASKETBALL  •  LIVE FROM MACKEY ARENA", W // 2, 32, fnt(F_BOLD, 38), (207, 185, 145, 255))
    # Stylized hardwood court
    d.rectangle([80, 140, W - 80, 540], fill=(198, 152, 92, 255), outline=(240, 240, 240, 255), width=6)
    d.ellipse([W // 2 - 90, 250, W // 2 + 90, 430], fill=(207, 185, 145, 255), outline=(28, 28, 30, 255), width=6)
    d.line([W // 2, 140, W // 2, 540], fill=(240, 240, 240, 255), width=6)
    # Score bug (generous horizontal margins so text NEVER clips box border!)
    d.rectangle([86, 568, W - 86, 686], fill=(16, 18, 22, 255), outline=(207, 185, 145, 255), width=6)
    draw_centered(d, "PURDUE  84   —   IU  66   |   2ND  02:14", W // 2, 604, fnt(F_BOLD, 36), (245, 240, 228, 255))
    save_2x(im, "pkt_tv_mackey.png")

    # 10. Framed Architectural Art Print: 416 N Chauncey / Purdue Bell Tower
    W, H = 1200, 1600
    im = Image.new("RGBA", (W, H), (242, 236, 224, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([42, 42, W - 42, H - 42], outline=(52, 34, 28, 255), width=12)
    d.rectangle([110, 120, W - 110, 1140], fill=(208, 222, 232, 255))
    # Stylized Phi Kappa Tau Georgian facade silhouette
    d.rectangle([180, 640, W - 180, 1140], fill=(142, 64, 48, 255))
    d.polygon([(160, 640), (600, 440), (1040, 640)], fill=(48, 52, 58, 255))
    d.polygon([(430, 640), (600, 520), (770, 640)], fill=(238, 234, 226, 255))
    for cx in (475, 555, 645, 725):
        d.rectangle([cx - 12, 640, cx + 12, 1080], fill=(242, 238, 232, 255))
    draw_centered(d, "Φ Κ Τ", W // 2, 558, fnt(F_SERIF, 58), (146, 30, 34, 255))
    draw_centered(d, "416 N. CHAUNCEY AVE", W // 2, 1220, fnt(F_SERIF, 68), (42, 30, 26, 255))
    draw_centered(d, "PHI KAPPA TAU  •  PURDUE UNIVERSITY", W // 2, 1345, fnt(F_BOLD, 34), (138, 32, 36, 255))
    save_2x(im, "pkt_art_purdue.png")

    # 11. Room Plaque
    W, H = 800, 400
    im = Image.new("RGBA", (W, H), (36, 24, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 18, H - 18], outline=(218, 186, 102, 255), width=10)
    draw_centered(d, "SUITE 204", W // 2, 86, fnt(F_SERIF, 104), (246, 242, 232, 255))
    draw_centered(d, "PHI KAPPA TAU  •  LAMBDA CHAPTER", W // 2, 245, fnt(F_BOLD, 34), (218, 186, 102, 255))
    save_2x(im, "pkt_door_plaque.png")

    # 12. Sheet Music ('HAIL PURDUE!')
    W, H = 1024, 768
    im = Image.new("RGBA", (W, H), (248, 244, 232, 255))
    d = ImageDraw.Draw(im)
    d.line([W // 2, 24, W // 2, H - 24], fill=(176, 168, 152, 255), width=4)
    for px in (36, W // 2 + 28):
        pw = W // 2 - 64
        draw_centered(d, "HAIL PURDUE! — MARCH", px + pw // 2, 42, fnt(F_SERIF, 26), (28, 24, 20, 255))
        for st in range(4):
            y0 = 115 + st * 155
            for ln in range(5):
                d.line([px, y0 + ln * 14, px + pw, y0 + ln * 14], fill=(40, 36, 32, 255), width=2)
            for ni in range(10):
                nx = px + 26 + ni * ((pw - 52) // 9)
                ny = y0 + ((ni * 17 + st * 11) % 52)
                d.ellipse([nx - 7, ny - 5, nx + 7, ny + 5], fill=(22, 20, 18, 255))
                d.line([nx + 6, ny, nx + 6, ny - 34], fill=(22, 20, 18, 255), width=3)
    save_2x(im, "pkt_sheet_music.png")

    # 13. Oak Hardwood Planks
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (164, 118, 72, 255))
    d = ImageDraw.Draw(im)
    rh = H // 8
    shades = [(170, 124, 76), (156, 112, 68), (178, 132, 82), (148, 106, 64), (166, 120, 74)]
    for r in range(8):
        y0, y1 = r * rh, (r + 1) * rh
        c = shades[r % len(shades)]
        d.rectangle([0, y0, W, y1], fill=c + (255,))
        for g in range(6):
            gy = y0 + 14 + g * (rh // 6)
            d.line([0, gy, W, gy], fill=(c[0] - 18, c[1] - 15, c[2] - 12, 255), width=2)
        d.line([(r * 317) % W, y0, (r * 317) % W, y1], fill=(86, 60, 36, 255), width=3)
        d.line([0, y0, W, y0], fill=(82, 56, 34, 255), width=4)
    save_2x(im, "pkt_oak_planks.png")

    # 14. 12-Inch Square Ceramic Floor Tile
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (144, 148, 152, 255))
    d = ImageDraw.Draw(im)
    s = W // 4
    tones = [(190, 192, 194), (182, 185, 188), (194, 196, 196), (186, 188, 190)]
    for r in range(4):
        for c in range(4):
            d.rectangle([c * s + 6, r * s + 6, (c + 1) * s - 6, (r + 1) * s - 6], fill=tones[(r * 3 + c) % 4] + (255,))
    save_2x(im, "pkt_ceramic_floor.png")

    # 15. Light-Grey Horizontal Clapboard Vinyl Siding (matches gsv_03 & gsv_06 East rear facade!)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (196, 200, 206, 255))
    d = ImageDraw.Draw(im)
    n_laps = 16
    lh = H // n_laps
    for i in range(n_laps):
        y0 = i * lh
        d.rectangle([0, y0, W, y0 + lh - 6], fill=(202, 206, 212, 255))
        d.rectangle([0, y0 + lh - 10, W, y0 + lh - 4], fill=(182, 186, 194, 255))
        d.line([0, y0 + lh - 2, W, y0 + lh - 2], fill=(122, 128, 136, 255), width=4)
    save_2x(im, "pkt_clapboard_siding.png")

    # 16. Split-Face Grey CMU Basement Blockwork (matches gsv_01 & gsv_02!)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (104, 106, 108, 255))
    d = ImageDraw.Draw(im)
    rows, cols = 8, 4
    rh, cw = H // rows, W // cols
    shades = [(118, 120, 122), (108, 110, 112), (124, 126, 128), (112, 114, 116)]
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + off
            y0 = r * rh
            col = shades[(r * 3 + c) % len(shades)]
            d.rectangle([x0 + 5, y0 + 5, x0 + cw - 5, y0 + rh - 5], fill=col + (255,))
            # Subtle split-face texture speckles
            for k in range(14):
                sx = x0 + 12 + ((k * 47 + r * 19 + c * 31) % (cw - 24))
                sy = y0 + 10 + ((k * 29 + c * 23) % (rh - 20))
                d.rectangle([sx, sy, sx + 10, sy + 6], fill=(col[0] - 14, col[1] - 14, col[2] - 14, 255))
    save_2x(im, "pkt_cmu_plinth.png")

    # 17. Unique Dining Hall Framed Heritage Print: Purdue Bell Tower & Lambda Chapter 1920
    W, H = 1600, 1100
    im = Image.new("RGBA", (W, H), (242, 236, 224, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([34, 34, W - 34, H - 34], outline=(62, 34, 26, 255), width=14)
    d.rectangle([66, 66, W - 66, H - 66], outline=(188, 152, 74, 255), width=4)
    # Warm golden sky + stylized Purdue Bell Tower silhouette
    d.rectangle([120, 120, W - 120, 740], fill=(214, 224, 234, 255))
    d.rectangle([120, 620, W - 120, 740], fill=(78, 114, 72, 255))
    d.rectangle([725, 220, 875, 660], fill=(154, 66, 46, 255))
    d.polygon([(710, 220), (800, 145), (890, 220)], fill=(54, 58, 64, 255))
    for wy in (270, 360, 450):
        d.rectangle([768, wy, 832, wy + 58], fill=(236, 230, 214, 255))
    draw_centered(d, "LAMBDA CHAPTER  •  PURDUE UNIVERSITY", W // 2, 795, fnt(F_SERIF, 48), (128, 26, 30, 255))
    draw_centered(d, "BROTHERHOOD DINING HALL  •  CHARTERED NOVEMBER 20, 1920", W // 2, 895, fnt(F_BOLD, 30), (48, 38, 34, 255))
    save_2x(im, "pkt_art_dining.png")


if __name__ == "__main__":
    main()
