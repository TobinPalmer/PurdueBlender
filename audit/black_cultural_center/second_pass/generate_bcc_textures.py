"""Generate high-resolution anti-aliased TrueType PNG textures for Black Cultural Center (BCC).
All textures are loaded and packed inside modular/buildings/black_cultural_center.blend (0 external links).
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT_DIR, exist_ok=True)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for base in ("/mnt/c/Windows/Fonts", "C:/Windows/Fonts"):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf", size)


def _center_text(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fill)


def make_gallery_header():
    W, H = 2048, 384
    img = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(img)
    # Subtle warm gold top & bottom hairline accents
    d.rectangle([40, 22, W - 40, 28], fill=(198, 152, 58, 255))
    d.rectangle([40, H - 28, W - 40, H - 22], fill=(198, 152, 58, 255))
    f_title = _font("segoeuib.ttf", 78)
    f_sub = _font("arial.ttf", 48)
    _center_text(d, W // 2, 138, "A JOURNEY THROUGH BLACK EXCELLENCE", f_title, (238, 198, 92, 255))
    _center_text(d, W // 2, 266, "The Black Cultural Center: A 50 Year Retrospective", f_sub, (240, 236, 226, 255))
    img.save(os.path.join(OUT_DIR, "BCC_Gallery_Header.png"))


def make_gallery_mural():
    W, H = 1024, 1280
    img = Image.new("RGBA", (W, H), (204, 136, 28, 255))
    d = ImageDraw.Draw(img)
    # Warm exhibition gradient bands + subtle bottom plinth
    d.rectangle([0, 0, W, 240], fill=(176, 108, 18, 255))
    d.rectangle([0, 1060, W, H], fill=(198, 186, 162, 255))
    # Dark charcoal outer frame
    d.rectangle([0, 0, W - 1, H - 1], outline=(28, 30, 34, 255), width=18)
    # Stylized heritage figures marching beneath golden sun halo (matching int_rotunda_exhibition_gallery.jpg!)
    d.ellipse([362, 280, 662, 580], fill=(238, 184, 54, 255))
    for i, fx in enumerate(range(115, 920, 112)):
        top_y = 510 + (i % 3) * 26
        d.ellipse([fx - 26, top_y - 54, fx + 26, top_y - 2], fill=(122, 62, 14, 255))
        d.rounded_rectangle([fx - 34, top_y + 4, fx + 34, 1058], radius=14, fill=(134, 68, 16, 255))
    # Three crisp archival sepia/cream exhibition documentary panels
    panels = [(96, 360, 344, 680), (376, 310, 648, 760), (680, 360, 928, 680)]
    for x0, y0, x1, y1 in panels:
        d.rectangle([x0, y0, x1, y1], fill=(238, 224, 188, 255), outline=(92, 58, 22, 255), width=6)
        d.rectangle([x0 + 22, y0 + 24, x1 - 22, y0 + 180], fill=(168, 142, 98, 255))
        for ly in range(y0 + 206, y1 - 26, 26):
            d.rectangle([x0 + 24, ly, x1 - 36 - (ly % 48), ly + 10], fill=(96, 76, 48, 255))
    # Crisp anti-aliased TrueType exhibition titles
    f_h1 = _font("georgiab.ttf", 66)
    f_h2 = _font("segoeuib.ttf", 40)
    f_foot = _font("arialbd.ttf", 32)
    _center_text(d, W // 2, 96, "1969 — THE DAWN", f_h1, (250, 240, 212, 255))
    _center_text(d, W // 2, 182, "PURDUE BLACK CULTURAL CENTER", f_h2, (245, 214, 128, 255))
    _center_text(d, W // 2, 1170, "HERITAGE  •  CULTURE  •  EXCELLENCE", f_foot, (44, 34, 24, 255))
    img.save(os.path.join(OUT_DIR, "BCC_Gallery_Mural.png"))


def make_sign_north():
    W, H = 1280, 256
    img = Image.new("RGBA", (W, H), (34, 28, 24, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, W - 15, H - 15], outline=(196, 162, 86, 255), width=8)
    d.rectangle([28, 28, W - 29, H - 29], outline=(120, 98, 54, 255), width=3)
    f = _font("segoeuib.ttf", 76)
    _center_text(d, W // 2, H // 2, "BLACK CULTURAL CENTER", f, (238, 224, 186, 255))
    img.save(os.path.join(OUT_DIR, "BCC_Sign_North.png"))


def make_banners():
    # Gold Purdue BCC Banner
    W, H = 512, 1024
    img = Image.new("RGBA", (W, H), (28, 26, 28, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 220], fill=(204, 162, 58, 255))
    _center_text(d, W // 2, 110, "BCC", _font("segoeuib.ttf", 120), (22, 20, 22, 255))
    d.rectangle([34, 256, W - 34, 710], fill=(240, 224, 182, 255))
    d.ellipse([106, 330, 406, 630], fill=(34, 28, 24, 255))
    d.ellipse([138, 362, 374, 598], fill=(168, 48, 30, 255))
    d.ellipse([190, 414, 322, 546], fill=(218, 174, 64, 255))
    d.rectangle([244, 330, 268, 630], fill=(28, 26, 28, 255))
    _center_text(d, W // 2, 790, "BLACK CULTURAL", _font("segoeuib.ttf", 40), (242, 232, 198, 255))
    _center_text(d, W // 2, 854, "CENTER", _font("segoeuib.ttf", 48), (242, 232, 198, 255))
    _center_text(d, W // 2, 946, "PURDUE UNIVERSITY", _font("arialbd.ttf", 32), (206, 164, 62, 255))
    img.save(os.path.join(OUT_DIR, "BCC_Banner_Gold.png"))

    # Performing Arts / Cultural Heritage Banner
    img = Image.new("RGBA", (W, H), (36, 26, 42, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 220], fill=(74, 128, 48, 255))
    _center_text(d, W // 2, 110, "ARTS", _font("segoeuib.ttf", 112), (246, 244, 236, 255))
    d.rectangle([34, 256, W - 34, 710], fill=(244, 238, 224, 255))
    d.rectangle([76, 308, 176, 658], fill=(176, 46, 30, 255))
    d.rectangle([206, 308, 306, 658], fill=(212, 168, 52, 255))
    d.rectangle([336, 308, 436, 658], fill=(64, 122, 46, 255))
    d.ellipse([186, 412, 326, 552], fill=(26, 24, 26, 255))
    d.ellipse([216, 442, 296, 522], fill=(244, 238, 224, 255))
    _center_text(d, W // 2, 790, "PERFORMING ARTS", _font("segoeuib.ttf", 38), (242, 234, 206, 255))
    _center_text(d, W // 2, 854, "ENSEMBLES", _font("segoeuib.ttf", 44), (242, 234, 206, 255))
    _center_text(d, W // 2, 946, "PURDUE UNIVERSITY", _font("arialbd.ttf", 32), (206, 164, 62, 255))
    img.save(os.path.join(OUT_DIR, "BCC_Banner_Art.png"))


def make_it_and_ada():
    W, H = 640, 400
    img = Image.new("RGBA", (W, H), (22, 30, 42, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 52], fill=(14, 18, 26, 255))
    d.rectangle([16, 10, 270, 42], fill=(207, 185, 145, 255))
    _center_text(d, 143, 26, "PURDUE ITaP • LAB 204", _font("segoeuib.ttf", 20), (18, 20, 24, 255))
    d.rectangle([24, 70, 406, 366], fill=(32, 42, 58, 255), outline=(64, 82, 108, 255), width=2)
    for y in range(92, 344, 30):
        d.rectangle([44, y, 220 + (y * 37) % 156, y + 12], fill=(116, 186, 230, 255))
    d.rectangle([424, 70, 616, 210], fill=(42, 54, 74, 255), outline=(64, 82, 108, 255), width=2)
    d.rectangle([424, 228, 616, 366], fill=(38, 60, 52, 255), outline=(64, 96, 84, 255), width=2)
    img.save(os.path.join(OUT_DIR, "BCC_IT_Screen.png"))

    W, H = 512, 640
    img = Image.new("RGBA", (W, H), (24, 92, 168, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([22, 22, W - 23, H - 23], outline=(244, 246, 250, 255), width=10)
    wht = (244, 246, 250, 255)
    d.ellipse([206, 98, 270, 162], fill=wht)
    d.rectangle([224, 174, 256, 306], fill=wht)
    d.rectangle([224, 224, 336, 252], fill=wht)
    d.rectangle([224, 280, 350, 312], fill=wht)
    d.rectangle([318, 280, 350, 408], fill=wht)
    d.rectangle([318, 384, 378, 412], fill=wht)
    d.ellipse([142, 260, 322, 440], outline=wht, width=22)
    _center_text(d, W // 2, 526, "RESTROOM", _font("segoeuib.ttf", 62), wht)
    img.save(os.path.join(OUT_DIR, "BCC_ADA_Restroom.png"))


if __name__ == "__main__":
    make_gallery_header()
    make_gallery_mural()
    make_sign_north()
    make_banners()
    make_it_and_ada()
    print("Generated 7 crisp TrueType BCC textures in", OUT_DIR)
