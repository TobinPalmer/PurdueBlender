"""Generate 2x-supersampled antialiased serif RGBA textures for R206 Fairway Cooperative revision_r02."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math

OUT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_fairway_cooperative_2101b77/second_pass/revision_r02/textures")
OUT.mkdir(parents=True, exist_ok=True)

FONT_SERIF = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
FONT_GEORGIA = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_SANS = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def _save_ss(im: Image.Image, name: str, scale: int = 2):
    w, h = im.size
    out = im.resize((w // scale, h // scale), Image.Resampling.LANCZOS)
    out.save(OUT / name)
    print(f"Generated {name}: {out.size}")


def draw_centered_text(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font_path: str, size: int, fill, tracking: int = 0):
    fnt = ImageFont.truetype(font_path, size)
    if tracking == 0:
        bbox = draw.textbbox((0, 0), text, font=fnt)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, font=fnt, fill=fill)
    else:
        widths = []
        for ch in text:
            b = draw.textbbox((0, 0), ch, font=fnt)
            widths.append((b[2] - b[0], b[0], b[1], b[3] - b[1]))
        total_w = sum(w[0] for w in widths) + tracking * (len(text) - 1)
        max_h = max(w[3] for w in widths)
        x = cx - total_w / 2
        for ch, (cw, bx0, by0, ch_h) in zip(text, widths):
            draw.text((x - bx0, cy - ch_h / 2 - by0), ch, font=fnt, fill=fill)
            x += cw + tracking


def make_all():
    # 1. Porch Pediment "BYX" Sign (crisp Times New Roman Bold serif dark navy on warm white)
    im = Image.new("RGBA", (1024, 320), (238, 236, 229, 255))
    d = ImageDraw.Draw(im)
    draw_centered_text(d, 512, 160, "BYX", FONT_SERIF, 215, (28, 36, 58, 255), tracking=24)
    _save_ss(im, "FW_Sign_BYX_Pediment.png")

    # 2. Rooftop Mechanical Well Giant "BYX" Parapet Sign on white horizontal clapboard siding
    im = Image.new("RGBA", (2048, 768), (236, 236, 232, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 768, 36):
        d.rectangle([0, y, 2048, y + 4], fill=(208, 208, 204, 255))
        d.rectangle([0, y + 4, 2048, y + 7], fill=(246, 246, 243, 255))
    draw_centered_text(d, 1024, 384, "BYX", FONT_SERIF, 500, (24, 34, 62, 255), tracking=50)
    _save_ss(im, "FW_Sign_BYX_RoofWell.png")

    # 3. Purple Wooden Walkout Bench Backrest ("B   Y   X", Georgia Bold)
    im = Image.new("RGBA", (1024, 256), (66, 30, 112, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1024, 16], fill=(48, 20, 84, 255))
    d.rectangle([0, 240, 1024, 256], fill=(48, 20, 84, 255))
    draw_centered_text(d, 512, 128, "B  Y  X", FONT_GEORGIA, 168, (248, 248, 252, 255), tracking=22)
    _save_ss(im, "FW_Sign_BYX_Bench.png")

    # 4. Heritage Chapter Plaque ("FAIRWAY HOUSE / BETA UPSILON CHI / EST. 1957 • PURDUE")
    im = Image.new("RGBA", (1024, 640), (34, 26, 54, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 1004, 620], outline=(206, 172, 86, 255), width=12)
    d.rectangle([42, 42, 982, 598], outline=(168, 138, 66, 255), width=4)
    draw_centered_text(d, 512, 165, "FAIRWAY HOUSE", FONT_SERIF, 96, (238, 210, 118, 255), tracking=8)
    d.rectangle([160, 255, 864, 265], fill=(206, 172, 86, 255))
    draw_centered_text(d, 512, 360, "BETA UPSILON CHI", FONT_SERIF, 78, (246, 244, 236, 255), tracking=6)
    draw_centered_text(d, 512, 495, "EST. 1957  •  PURDUE UNIVERSITY", FONT_GEORGIA, 42, (214, 196, 152, 255), tracking=4)
    _save_ss(im, "FW_Sign_Heritage.png")

    # 5. Illuminated Red EXIT Sign
    im = Image.new("RGBA", (512, 256), (242, 242, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 502, 246], outline=(38, 40, 44, 255), width=14)
    draw_centered_text(d, 256, 128, "EXIT", FONT_SANS, 148, (218, 22, 22, 255), tracking=12)
    _save_ss(im, "FW_Sign_Exit.png")

    # 6. Carved Limestone Heraldic Shield Crest for NW Chimney (construct1.jpeg & drawfront.png!)
    im = Image.new("RGBA", (512, 640), (192, 182, 162, 255))
    d = ImageDraw.Draw(im)
    # Recessed bevel border
    d.rectangle([16, 16, 496, 624], outline=(140, 130, 112, 255), width=14)
    # Heraldic shield polygon
    shield = [(110, 88), (402, 88), (402, 330), (350, 448), (256, 548), (162, 448), (110, 330)]
    d.polygon(shield, fill=(166, 156, 136, 255), outline=(112, 102, 86, 255))
    inner = [(134, 112), (378, 112), (378, 322), (334, 428), (256, 514), (178, 428), (134, 322)]
    d.polygon(inner, fill=(208, 198, 178, 255), outline=(128, 118, 100, 255))
    # Cross & carved BYX monogram inside shield
    d.rectangle([244, 140, 268, 470], fill=(154, 144, 126, 255))
    d.rectangle([156, 248, 356, 272], fill=(154, 144, 126, 255))
    draw_centered_text(d, 256, 200, "BYX", FONT_SERIF, 72, (98, 90, 76, 255), tracking=6)
    draw_centered_text(d, 256, 358, "1957", FONT_SERIF, 54, (110, 100, 86, 255), tracking=4)
    _save_ss(im, "FW_Chimney_Crest.png")

    # 7. Authentic 13-Stripe & 50-Star United States Flag (1024x540 final)
    W, H = 2048, 1080
    im = Image.new("RGBA", (W, H), (242, 242, 240, 255))
    d = ImageDraw.Draw(im)
    sh = H / 13.0
    for k in range(13):
        if k % 2 == 0:
            d.rectangle([0, int(k * sh), W, int((k + 1) * sh)], fill=(172, 28, 38, 255))
    cw, ch = int(W * 0.40), int(7 * sh)
    d.rectangle([0, 0, cw, ch], fill=(22, 38, 92, 255))
    # 50 crisp 5-point white stars (alternating 6 and 5 per row across 9 rows)
    def draw_star(cx, cy, r_out):
        pts = []
        for s in range(10):
            ang = -math.pi / 2 + s * math.pi / 5
            rr = r_out if s % 2 == 0 else r_out * 0.40
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=(248, 248, 250, 255))
    for row in range(9):
        n_stars = 6 if row % 2 == 0 else 5
        sy = (row + 1) * (ch / 10.0)
        for col in range(n_stars):
            sx = (col + (0.5 if n_stars == 6 else 1.0)) * (cw / 6.0)
            draw_star(sx, sy, 18)
    _save_ss(im, "FW_Flag_USA.png")

    # 8. Framed Campus Art (Purdue Bell Tower sunset silhouette + warm sky gradient)
    im = Image.new("RGBA", (640, 480), (236, 232, 222, 255))
    d = ImageDraw.Draw(im)
    for y in range(44, 300):
        t = (y - 44) / 256.0
        col = (int(44 + 170 * t), int(72 + 100 * t), int(112 + 25 * t), 255)
        d.line([(44, y), (596, y)], fill=col)
    d.rectangle([44, 300, 596, 436], fill=(54, 82, 46, 255))
    d.ellipse([110, 96, 206, 192], fill=(248, 222, 134, 255))
    # Stylized Purdue Bell Tower silhouette
    d.rectangle([280, 118, 360, 356], fill=(142, 72, 44, 255))
    d.rectangle([292, 86, 348, 122], fill=(214, 198, 168, 255))
    d.polygon([(284, 88), (356, 88), (320, 52)], fill=(78, 86, 94, 255))
    d.rectangle([308, 140, 332, 220], fill=(238, 214, 152, 255))
    _save_ss(im, "FW_Art_Campus.png")

    # 9. Framed BYX Coat of Arms Wall Art
    im = Image.new("RGBA", (640, 480), (238, 234, 224, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([38, 38, 602, 442], fill=(32, 38, 62, 255))
    d.ellipse([180, 100, 460, 380], outline=(214, 178, 84, 255), width=14)
    d.ellipse([204, 124, 436, 356], outline=(168, 138, 66, 255), width=4)
    draw_centered_text(d, 320, 225, "BYX", FONT_SERIF, 108, (238, 208, 116, 255), tracking=8)
    draw_centered_text(d, 320, 305, "BROTHERS UNDER CHRIST", FONT_GEORGIA, 18, (236, 234, 226, 255), tracking=2)
    _save_ss(im, "FW_Art_BYX_Crest.png")

    # 10. Lounge Flat-Screen TV Display (clean modern UI typography)
    im = Image.new("RGBA", (1024, 576), (18, 26, 42, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([36, 36, 988, 148], fill=(46, 32, 78, 255))
    draw_centered_text(d, 512, 92, "PURDUE  BYX  •  FAIRWAY HOUSE", FONT_SANS, 44, (242, 216, 112, 255), tracking=4)
    d.rounded_rectangle([44, 178, 492, 532], radius=18, fill=(28, 44, 68, 255))
    d.rounded_rectangle([532, 178, 980, 532], radius=18, fill=(32, 42, 62, 255))
    draw_centered_text(d, 268, 245, "BROTHERHOOD", FONT_SANS, 34, (245, 245, 248, 255))
    draw_centered_text(d, 268, 340, "Cell Groups • Wed 8 PM", FONT_GEORGIA, 28, (176, 218, 246, 255))
    draw_centered_text(d, 268, 435, "Chapter Meeting • Sun 7 PM", FONT_GEORGIA, 28, (242, 204, 96, 255))
    draw_centered_text(d, 756, 245, "HOUSE SCHEDULE", FONT_SANS, 34, (245, 245, 248, 255))
    draw_centered_text(d, 756, 340, "Family Dinner • 5:30 PM", FONT_GEORGIA, 28, (176, 236, 188, 255))
    draw_centered_text(d, 756, 435, "Worship Night • Fri 8 PM", FONT_GEORGIA, 28, (242, 204, 96, 255))
    _save_ss(im, "FW_TV_Display.png")

    # 11. Dry-Erase Meeting Room Whiteboard
    im = Image.new("RGBA", (1024, 576), (244, 246, 248, 255))
    d = ImageDraw.Draw(im)
    draw_centered_text(d, 512, 82, "CHAPTER  AGENDA", FONT_SANS, 54, (28, 56, 136, 255), tracking=6)
    d.rectangle([80, 138, 944, 148], fill=(38, 78, 168, 255))
    fnt = ImageFont.truetype(FONT_SANS, 40)
    d.text((100, 195), "1. House Stewardship & Work Duties", font=fnt, fill=(38, 42, 52, 255))
    d.text((100, 290), "2. Exam Week Study Hours", font=fnt, fill=(38, 42, 52, 255))
    d.text((100, 385), "3. Intramural Basketball & Volleyball", font=fnt, fill=(168, 36, 42, 255))
    _save_ss(im, "FW_Whiteboard.png")


if __name__ == "__main__":
    make_all()
