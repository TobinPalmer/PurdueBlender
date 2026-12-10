"""Generate 2x-supersampled antialiased TrueType RGBA PNGs for R138 Ray W. Herrick Laboratories (HLAB)."""

import math
import os
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/ray_w_herrick_laboratories/second_pass/revision_r01/textures"
os.makedirs(TEX_DIR, exist_ok=True)


def _font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                idx = 1 if (bold and p.endswith(".ttc")) else 0
                return ImageFont.truetype(p, size=size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(p, size=size)
                except Exception:
                    pass
    return ImageFont.load_default()


def _save_ss(img, name, target_size):
    out = img.resize(target_size, Image.Resampling.LANCZOS)
    path = os.path.join(TEX_DIR, name)
    out.save(path, "PNG")
    print(f"[TEX] Saved {path} ({out.size})")


# 1. Main Atrium Feature Wall Architectural Sign (1024x240 final, 2048x480 2x supersampled)
im = Image.new("RGBA", (2048, 480), (30, 33, 38, 255))
d = ImageDraw.Draw(im)
d.rectangle([16, 16, 2032, 464], fill=(40, 44, 50, 255), outline=(185, 190, 196, 255), width=6)
d.rectangle([42, 42, 2006, 58], fill=(208, 162, 52, 255))
d.rectangle([42, 422, 2006, 438], fill=(208, 162, 52, 255))
d.text((1024, 118), "PURDUE UNIVERSITY", font=_font(54, bold=True), fill=(218, 176, 68, 255), anchor="mm")
d.text((1024, 240), "RAY W. HERRICK LABORATORIES", font=_font(104, bold=True), fill=(244, 246, 248, 255), anchor="mm")
d.text((1024, 355), "SCHOOL OF MECHANICAL ENGINEERING   •   LEED GOLD RESEARCH FACILITY", font=_font(38, bold=False), fill=(195, 202, 210, 255), anchor="mm")
_save_ss(im, "HLAB_Sign_Main.png", (1024, 240))

# 2. Exterior Brushed-Silver Dedication Plaque (640x256 final, 1280x512 2x)
im = Image.new("RGBA", (1280, 512), (174, 178, 184, 255))
d = ImageDraw.Draw(im)
d.rectangle([18, 18, 1262, 494], fill=(196, 200, 205, 255), outline=(88, 92, 98, 255), width=8)
d.rectangle([50, 50, 1230, 62], fill=(158, 122, 40, 255))
d.text((640, 148), "RAY W. HERRICK", font=_font(82, bold=True), fill=(36, 40, 46, 255), anchor="mm")
d.text((640, 258), "LABORATORIES", font=_font(82, bold=True), fill=(36, 40, 46, 255), anchor="mm")
d.text((640, 385), "177 S. RUSSELL STREET  •  PURDUE UNIVERSITY", font=_font(40, bold=False), fill=(62, 66, 72, 255), anchor="mm")
_save_ss(im, "HLAB_Exterior_Plaque.png", (640, 256))

# 3. High-Res Lab DAQ Telemetry Oscilloscope Screen (512x320 final, 1024x640 2x)
im = Image.new("RGBA", (1024, 640), (16, 22, 32, 255))
d = ImageDraw.Draw(im)
d.rectangle([18, 18, 1006, 98], fill=(26, 40, 62, 255))
d.text((512, 58), "HERRICK LABS  •  REAL-TIME DAQ TELEMETRY", font=_font(36, bold=True), fill=(224, 236, 248, 255), anchor="mm")
d.rectangle([30, 120, 994, 598], fill=(11, 16, 24, 255), outline=(48, 72, 98, 255), width=3)
for gx in range(110, 990, 88):
    d.line([(gx, 122), (gx, 596)], fill=(26, 40, 56, 255), width=2)
for gy in range(180, 590, 72):
    d.line([(32, gy), (992, gy)], fill=(26, 40, 56, 255), width=2)
pts1 = [(x, int(330 + 115 * math.sin((x - 36) * 0.015))) for x in range(36, 988, 6)]
pts2 = [(x, int(410 + 78 * math.cos((x - 36) * 0.022))) for x in range(36, 988, 6)]
pts3 = [(x, int(250 + 55 * math.sin((x - 36) * 0.032 + 1.1))) for x in range(36, 988, 6)]
d.line(pts1, fill=(68, 224, 148, 255), width=7)
d.line(pts2, fill=(242, 188, 56, 255), width=7)
d.line(pts3, fill=(84, 178, 248, 255), width=5)
d.text((64, 562), "CH1: 124.8 kPa   |   CH2: 21.4 °C   |   RPM: 2450   |   COP: 4.18", font=_font(26, bold=False), fill=(168, 188, 206, 255))
_save_ss(im, "HLAB_DAQ_Screen.png", (512, 320))

# 4. Crisp Engineering Schematic Whiteboard (560x320 final, 1120x640 2x)
im = Image.new("RGBA", (1120, 640), (244, 246, 248, 255))
d = ImageDraw.Draw(im)
d.rectangle([12, 12, 1108, 628], outline=(170, 176, 184, 255), width=10)
d.text((560, 66), "LIVING LABORATORIES  —  DOUBLE-SKIN THERMAL LOOP", font=_font(36, bold=True), fill=(26, 52, 92, 255), anchor="mm")
d.line([(60, 102), (1060, 102)], fill=(195, 204, 214, 255), width=4)
# Schematic blocks & flow arrows
boxes = [
    (80, 170, 350, 370, (222, 236, 250, 255), (40, 88, 152, 255), "ROOFTOP\nCHILLER BANK"),
    (430, 170, 690, 370, (250, 238, 214, 255), (176, 116, 24, 255), "RADIANT\nCHILLED BEAMS"),
    (770, 170, 1040, 370, (224, 244, 232, 255), (36, 134, 82, 255), "DOUBLE-SKIN\nFACADE CAVITY"),
]
for x0, y0, x1, y1, bg, bd, lbl in boxes:
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=bg, outline=bd, width=6)
    d.multiline_text(((x0+x1)//2, (y0+y1)//2), lbl, font=_font(30, bold=True), fill=bd, anchor="mm", align="center")
d.line([(350, 270), (430, 270)], fill=(50, 60, 74, 255), width=8)
d.line([(690, 270), (770, 270)], fill=(50, 60, 74, 255), width=8)
d.text((560, 468), "Q_total = m · c_p · ΔT   |   Target ΔT = 5.5 K   |   LEED Gold Net Load -42%", font=_font(28, bold=False), fill=(48, 56, 68, 255), anchor="mm")
d.text((560, 535), "Purdue School of Mechanical Engineering  •  Herrick Labs", font=_font(24, bold=False), fill=(110, 118, 128, 255), anchor="mm")
_save_ss(im, "HLAB_Whiteboard.png", (560, 320))
