import os
from PIL import Image, ImageDraw, ImageFont

OUT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/niswonger_aviation_tech/second_pass/textures/nisw_sign_satt_lobby.png"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def get_font(sz):
    return ImageFont.truetype(FONT_B, sz) if os.path.exists(FONT_B) else ImageFont.load_default()

def draw_centered(d, w, y, text, font, fill):
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    d.text(((w - tw) * 0.5, y), text, font=font, fill=fill)

W, H = 1024, 384
im = Image.new("RGBA", (W, H), (24, 26, 30, 255))
d = ImageDraw.Draw(im)
d.rectangle([16, 16, W - 16, H - 16], outline=(206, 184, 136, 255), width=8)
draw_centered(d, W, 56, "PURDUE POLYTECHNIC INSTITUTE", get_font(38), (206, 184, 136, 255))
draw_centered(d, W, 130, "SCHOOL OF AVIATION &", get_font(48), (250, 250, 250, 255))
draw_centered(d, W, 202, "TRANSPORTATION TECHNOLOGY", get_font(44), (250, 250, 250, 255))
draw_centered(d, W, 294, "NISWONGER AVIATION TECHNOLOGY BUILDING  •  KLAF", get_font(25), (195, 202, 212, 255))
im.convert("RGBA").save(OUT, "PNG")
print("UPDATED", OUT)
