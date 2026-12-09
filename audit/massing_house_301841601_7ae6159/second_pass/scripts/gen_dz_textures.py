"""Generate 12 crisp 2x-supersampled TrueType RGBA textures for Delta Zeta (825 Hilltop Dr, FID 752)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path(__file__).resolve().parents[1] / "textures"
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fnt(path, sz):
    try:
        return ImageFont.truetype(path, sz)
    except Exception:
        return ImageFont.load_default()


def save_2x(img, name, out_w, out_h):
    img.resize((out_w, out_h), Image.LANCZOS).save(TEX_DIR / name, format="PNG")
    print(f"  GENERATED {name:34s} ({out_w}x{out_h})")


def draw_centered(dr, y, text, font, fill, w):
    bb = dr.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    dr.text(((w - tw) * 0.5, y), text, font=font, fill=fill)


def main():
    # 1. Black Granite Monument Sign: "XI OMEGA CHAPTER / Delta Zeta / 825" (sv_01 & sv_09!)
    W, H = 1024, 1536
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([48, 48, W - 48, H - 48], outline=(195, 185, 165, 255), width=8)
    # Circular engraved crest seal
    cx, cy, r = W // 2, 470, 265
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(218, 210, 194, 255), width=14)
    dr.ellipse([cx - r + 28, cy - r + 28, cx + r - 28, cy + r - 28], outline=(180, 170, 152, 255), width=5)
    draw_centered(dr, cy - 220, "XI OMEGA CHAPTER", fnt(FONT_SERIF, 44), (228, 220, 204, 255), W)
    # Lamp & Rose emblem
    dr.polygon([(cx - 95, cy - 10), (cx + 95, cy - 10), (cx + 55, cy + 55), (cx - 55, cy + 55)], fill=(216, 188, 128, 255))
    dr.ellipse([cx - 28, cy - 88, cx + 28, cy - 26], fill=(220, 108, 146, 255))
    draw_centered(dr, cy + 75, "Δ Ζ", fnt(FONT_SERIF, 110), (235, 228, 212, 255), W)
    draw_centered(dr, 825, "Delta Zeta", fnt(FONT_SERIF, 126), (236, 228, 212, 255), W)
    dr.line([180, 995, W - 180, 995], fill=(200, 188, 165, 255), width=5)
    draw_centered(dr, 1045, "PURDUE UNIVERSITY", fnt(FONT_BOLD, 46), (195, 188, 174, 255), W)
    draw_centered(dr, 1185, "8 2 5", fnt(FONT_SERIF, 140), (232, 224, 208, 255), W)
    save_2x(im, "DZ_Monument_Sign_Tex.png", 512, 768)

    # 2. White Wood-Framed Welcome Sign: Rose-pink "Delta Zeta" (left terrace in sv_01 & sv_08!)
    W, H = 1536, 768
    im = Image.new("RGBA", (W, H), (248, 246, 242, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=(206, 86, 132, 255), width=14)
    dr.rectangle([68, 68, W - 68, H - 68], outline=(38, 124, 72, 255), width=6)
    draw_centered(dr, 170, "Delta Zeta", fnt(FONT_SERIF, 196), (206, 74, 124, 255), W)
    draw_centered(dr, 450, "XI OMEGA CHAPTER  •  EST. 1988", fnt(FONT_BOLD, 56), (34, 112, 64, 255), W)
    save_2x(im, "DZ_Welcome_Sign_Tex.png", 768, 384)

    # 3. Carved Limestone Plaque above SE Entrance Arch: "ΔΖ" (sv_08 & sv_11!)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (210, 196, 170, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([52, 52, W - 52, H - 52], outline=(162, 148, 124, 255), width=18)
    dr.rectangle([92, 92, W - 92, H - 92], outline=(176, 162, 138, 255), width=8)
    draw_centered(dr, 290, "Δ Ζ", fnt(FONT_SERIF, 320), (146, 132, 108, 255), W)
    draw_centered(dr, 720, "1988", fnt(FONT_SERIF, 92), (154, 140, 116, 255), W)
    save_2x(im, "DZ_Limestone_Crest_Tex.png", 512, 512)

    # 4. Inlaid Marble Rotunda Floor Medallion (Rose Pink, Kelly Green & Cream!)
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (236, 232, 224, 255))
    dr = ImageDraw.Draw(im)
    cx, cy = W // 2, H // 2
    dr.ellipse([48, 48, W - 48, H - 48], fill=(32, 98, 58, 255), outline=(192, 162, 96, 255), width=22)
    dr.ellipse([120, 120, W - 120, H - 120], fill=(244, 240, 234, 255), outline=(202, 82, 128, 255), width=16)
    dr.ellipse([190, 190, W - 190, H - 190], fill=(248, 238, 242, 255), outline=(192, 162, 96, 255), width=8)
    draw_centered(dr, 335, "Δ Ζ", fnt(FONT_SERIF, 250), (192, 66, 116, 255), W)
    draw_centered(dr, 650, "XI OMEGA", fnt(FONT_BOLD, 68), (32, 98, 58, 255), W)
    save_2x(im, "DZ_Floor_Medallion_Tex.png", 512, 512)

    # 5. Xi Omega Chapter Composite Photo Wall (Lobby Gallery)
    W, H = 1600, 1100
    im = Image.new("RGBA", (W, H), (36, 32, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=(208, 178, 108, 255), width=10)
    draw_centered(dr, 78, "DELTA ZETA  •  XI OMEGA CHAPTER", fnt(FONT_SERIF, 62), (236, 224, 194, 255), W)
    draw_centered(dr, 158, "PURDUE UNIVERSITY  •  2025–2026 COMPOSITE", fnt(FONT_BOLD, 38), (218, 126, 162, 255), W)
    # 5 rows x 10 neat portrait ovals
    for r in range(5):
        for c in range(10):
            px = 135 + c * 140
            py = 250 + r * 155
            dr.ellipse([px - 42, py - 52, px + 42, py + 52], fill=(216, 198, 182, 255), outline=(204, 174, 106, 255), width=3)
            dr.ellipse([px - 18, py - 30, px + 18, py + 8], fill=(162, 122, 102, 255))
            dr.chord([px - 32, py + 8, px + 32, py + 56], 180, 360, fill=(58, 86, 68, 255) if (r + c) % 2 == 0 else (168, 72, 110, 255))
    save_2x(im, "DZ_Chapter_Composite_Tex.png", 800, 550)

    # 6. Formal Parlor Fireplace Overmantel Crest Plaque
    W, H = 1400, 1000
    im = Image.new("RGBA", (W, H), (246, 242, 236, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([44, 44, W - 44, H - 44], outline=(188, 158, 92, 255), width=14)
    dr.rectangle([72, 72, W - 72, H - 72], outline=(36, 104, 62, 255), width=6)
    draw_centered(dr, 120, "DELTA ZETA SORORITY", fnt(FONT_SERIF, 74), (32, 92, 56, 255), W)
    # Shield crest
    cx, cy = W // 2, 470
    dr.polygon([(cx - 160, cy - 170), (cx + 160, cy - 170), (cx + 150, cy + 40), (cx, cy + 195), (cx - 150, cy + 40)],
               fill=(206, 78, 126, 255), outline=(188, 158, 92, 255), width=12)
    dr.polygon([(cx - 115, cy - 130), (cx + 115, cy - 130), (cx + 105, cy + 25), (cx, cy + 145), (cx - 105, cy + 25)],
               fill=(36, 104, 62, 255))
    draw_centered(dr, cy - 75, "Δ Ζ", fnt(FONT_SERIF, 130), (244, 232, 198, 255), W)
    draw_centered(dr, 740, "XI OMEGA CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 44), (58, 52, 48, 255), W)
    draw_centered(dr, 815, "ESTABLISHED 1988  •  825 HILLTOP DRIVE", fnt(FONT_REG, 36), (118, 96, 78, 255), W)
    save_2x(im, "DZ_Heraldic_Crest_Tex.png", 700, 500)

    # 7. Chapter / Ritual Room Banner (generous inset inside double gold/rose border!)
    W, H = 1800, 720
    im = Image.new("RGBA", (W, H), (30, 96, 58, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([40, 40, W - 40, H - 40], outline=(218, 186, 114, 255), width=12)
    dr.rectangle([66, 66, W - 66, H - 66], outline=(228, 120, 162, 255), width=6)
    draw_centered(dr, 150, "ΔΖ  •  DELTA ZETA  •  ΔΖ", fnt(FONT_SERIF, 86), (248, 244, 238, 255), W)
    draw_centered(dr, 330, "XI OMEGA CHAPTER  —  PURDUE UNIVERSITY", fnt(FONT_BOLD, 54), (244, 188, 210, 255), W)
    draw_centered(dr, 455, "LOVE THAT IS EVER STEADFAST  •  FOUNDED 1902", fnt(FONT_SERIF, 44), (226, 198, 132, 255), W)
    save_2x(im, "DZ_Ritual_Banner_Tex.png", 900, 360)

    # 8. Academic Study Library Board (clean column spacing & generous right margin inside border!)
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), (248, 248, 246, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, 170], fill=(198, 74, 122, 255))
    draw_centered(dr, 68, "XI OMEGA ACADEMIC STUDY CENTER", fnt(FONT_BOLD, 60), (255, 255, 255, 255), W)
    dr.rectangle([38, 188, W - 38, H - 38], outline=(38, 108, 64, 255), width=8)
    lines = [
        ("QUIET STUDY HOURS:", "SUN–THU  6:00 PM – 11:00 PM"),
        ("CHAPTER GPA GOAL:",  "3.55+  •  DEAN'S LIST HONORS"),
        ("TUTORING GROUPS:",   "CHEM 115 • MA 161 • CS 180 • BIOL 203"),
        ("PHILANTHROPY:",      "STARKEY HEARING • SERIOUSFUN"),
        ("UPCOMING EVENTS:",   "CHAPTER SUN 6PM • ROSE FORMAL"),
    ]
    for i, (k, v) in enumerate(lines):
        yy = 248 + i * 116
        dr.text((84, yy), k, font=fnt(FONT_BOLD, 34), fill=(32, 98, 58, 255))
        dr.text((575, yy), v, font=fnt(FONT_REG, 32), fill=(52, 54, 58, 255))
        if i < len(lines) - 1:
            dr.line([82, yy + 72, W - 82, yy + 72], fill=(214, 218, 214, 255), width=3)
    save_2x(im, "DZ_Study_Board_Tex.png", 800, 450)

    # 9. Dining Hall Botanical Rose Art
    W, H = 1200, 900
    im = Image.new("RGBA", (W, H), (244, 240, 234, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=(188, 162, 108, 255), width=10)
    # Stylized Killarney Rose & stems
    for rx, ry, rad, col in [(420, 380, 145, (214, 92, 138, 255)), (760, 340, 130, (226, 126, 164, 255)), (590, 500, 120, (194, 68, 116, 255))]:
        dr.line([rx, ry + 80, W // 2, 780], fill=(42, 114, 68, 255), width=14)
        dr.ellipse([rx - rad, ry - rad, rx + rad, ry + rad], fill=col, outline=(164, 48, 92, 255), width=6)
        dr.ellipse([rx - rad * 0.62, ry - rad * 0.62, rx + rad * 0.62, ry + rad * 0.62], fill=(236, 152, 184, 255))
        dr.ellipse([rx - rad * 0.30, ry - rad * 0.30, rx + rad * 0.30, ry + rad * 0.30], fill=(198, 64, 114, 255))
    save_2x(im, "DZ_Dining_Art_Tex.png", 600, 450)

    # 10. Bedroom Wall Art ("BOILER UP • DELTA ZETA")
    W, H = 1024, 1280
    im = Image.new("RGBA", (W, H), (248, 240, 244, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([48, 48, W - 48, H - 48], outline=(202, 78, 126, 255), width=14)
    dr.rectangle([82, 82, W - 82, H - 82], outline=(38, 112, 66, 255), width=6)
    draw_centered(dr, 210, "Δ Ζ", fnt(FONT_SERIF, 250), (202, 74, 122, 255), W)
    draw_centered(dr, 560, "DELTA ZETA", fnt(FONT_SERIF, 108), (34, 102, 60, 255), W)
    draw_centered(dr, 730, "PURDUE UNIVERSITY", fnt(FONT_BOLD, 56), (176, 140, 68, 255), W)
    draw_centered(dr, 850, "825 HILLTOP DRIVE", fnt(FONT_REG, 48), (92, 86, 82, 255), W)
    draw_centered(dr, 980, "BOILER UP!", fnt(FONT_BOLD, 74), (202, 74, 122, 255), W)
    save_2x(im, "DZ_Bedroom_Art_Tex.png", 512, 640)

    # 11. Study Laptop Screen
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (244, 247, 250, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 68], fill=(34, 96, 60, 255))
    dr.text((32, 18), "PURDUE BRIGHTSPACE  •  STUDY NOTES", font=fnt(FONT_BOLD, 30), fill=(255, 255, 255, 255))
    dr.rectangle([36, 98, 480, 590], fill=(255, 255, 255, 255), outline=(196, 206, 214, 255), width=4)
    dr.rectangle([510, 98, W - 36, 590], fill=(255, 255, 255, 255), outline=(196, 206, 214, 255), width=4)
    for k in range(9):
        yy = 135 + k * 48
        dr.rectangle([62, yy, 320 + (k * 37) % 130, yy + 18], fill=(142, 162, 178, 255))
    dr.ellipse([610, 180, 880, 450], fill=(224, 112, 154, 255), outline=(34, 96, 60, 255), width=8)
    dr.pieslice([610, 180, 880, 450], 0, 130, fill=(38, 118, 70, 255))
    save_2x(im, "DZ_Laptop_Screen_Tex.png", 512, 320)

    # 12. Living Lounge / Chapter TV Screen
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (24, 42, 34, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([38, 38, W - 38, H - 38], outline=(214, 182, 108, 255), width=8)
    draw_centered(dr, 125, "WELCOME TO DELTA ZETA", fnt(FONT_SERIF, 74), (248, 244, 238, 255), W)
    draw_centered(dr, 255, "XI OMEGA CHAPTER  •  PURDUE UNIVERSITY", fnt(FONT_BOLD, 46), (236, 146, 182, 255), W)
    dr.rectangle([160, 365, W - 160, 560], fill=(38, 76, 56, 255), outline=(214, 182, 108, 255), width=4)
    draw_centered(dr, 405, "SUNDAY CHAPTER 6:00 PM  •  STUDY TABLES 7:00 PM", fnt(FONT_BOLD, 38), (244, 240, 232, 255), W)
    draw_centered(dr, 475, "BOILERMAKER PHILANTHROPY WEEK  •  825 HILLTOP DR", fnt(FONT_REG, 36), (222, 206, 164, 255), W)
    save_2x(im, "DZ_TV_Screen_Tex.png", 640, 360)

    # 13. Unique Grand Dining Hall Heritage Watercolor ("PURDUE BELL TOWER & HILLTOP")
    W, H = 1400, 900
    im = Image.new("RGBA", (W, H), (242, 238, 228, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([42, 42, W - 42, H - 42], outline=(182, 152, 86, 255), width=12)
    # Soft pastel sky & Purdue Bell Tower silhouette framed by golden autumn trees
    dr.rectangle([86, 86, W - 86, 610], fill=(186, 212, 230, 255))
    dr.rectangle([86, 560, W - 86, 700], fill=(116, 152, 98, 255))
    # Iconic Purdue Bell Tower center silhouette
    cx = W // 2
    dr.rectangle([cx - 58, 160, cx + 58, 620], fill=(164, 96, 68, 255), outline=(112, 62, 42, 255), width=4)
    dr.rectangle([cx - 68, 145, cx + 68, 175], fill=(216, 204, 182, 255))
    dr.rectangle([cx - 32, 205, cx + 32, 315], fill=(238, 232, 218, 255))
    dr.ellipse([cx - 28, 345, cx + 28, 401], fill=(246, 242, 232, 255), outline=(44, 42, 40, 255), width=5)
    for tx, ty, tr, col in [(280, 480, 110, (78, 128, 72, 255)), (440, 505, 90, (214, 158, 68, 255)),
                            (960, 505, 95, (210, 118, 148, 255)), (1120, 480, 115, (68, 118, 66, 255))]:
        dr.rectangle([tx - 12, ty + 60, tx + 12, 640], fill=(106, 78, 56, 255))
        dr.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=col)
    draw_centered(dr, 735, "PURDUE UNIVERSITY  •  WEST LAFAYETTE", fnt(FONT_SERIF, 48), (62, 54, 48, 255), W)
    save_2x(im, "DZ_Dining_Campus_Art_Tex.png", 700, 450)

    # 14. Printed Musical Sheet Music for Baby Grand Piano ("HAIL PURDUE!")
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (250, 247, 238, 255))
    dr = ImageDraw.Draw(im)
    dr.line([W // 2, 24, W // 2, H - 24], fill=(190, 184, 170, 255), width=4)
    draw_centered(dr, 32, "HAIL PURDUE!  •  XI OMEGA CHAPTER", fnt(FONT_SERIF, 32), (34, 32, 30, 255), W // 2)
    draw_centered(dr, 32, "ALLEGRO MAESTOSO", fnt(FONT_SERIF, 28), (34, 32, 30, 255), W + W // 2)
    for page_x in (48, W // 2 + 40):
        pw = W // 2 - 88
        for st in range(4):
            y0 = 105 + st * 124
            for ln in range(5):
                dr.line([page_x, y0 + ln * 14, page_x + pw, y0 + ln * 14], fill=(42, 42, 44, 255), width=2)
            for bx in (0, pw // 3, (2 * pw) // 3, pw):
                dr.line([page_x + bx, y0, page_x + bx, y0 + 56], fill=(42, 42, 44, 255), width=3)
            for ni in range(9):
                nx = page_x + 32 + ni * ((pw - 56) // 9)
                ny = y0 + ((st * 3 + ni * 2) % 5) * 14
                dr.ellipse([nx - 8, ny - 6, nx + 8, ny + 6], fill=(28, 28, 30, 255))
                dr.line([nx + 7, ny, nx + 7, ny - 38], fill=(28, 28, 30, 255), width=3)
    save_2x(im, "DZ_Sheet_Music_Tex.png", 512, 320)


if __name__ == "__main__":
    main()
