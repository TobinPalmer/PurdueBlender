"""Generate 6 crisp high-resolution TrueType RGBA textures for Rank 117: Sigma Kappa Sorority (Phi Chapter, 427 N. Russell St.)."""
import os, math
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join("audit", "massing_house_301840869_1b80ace", "second_pass", "textures")
os.makedirs(OUT_DIR, exist_ok=True)

def _load_font(size: int, serif: bool = True, bold: bool = True):
    if serif:
        paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    else:
        paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def _center_text(dr, y, txt, font, fill, w):
    bb = dr.textbbox((0, 0), txt, font=font)
    tw = bb[2] - bb[0]
    dr.text(((w - tw) // 2, y), txt, fill=fill, font=font)

# 1. SK_SigKapBench_Tex (640 x 192) — Iconic Lavender Wooden Sorority Lawn Bench ("SIG KAP" in crisp white block letters, sv_02!)
im1 = Image.new("RGBA", (640, 192), (142, 114, 184, 255))
dr1 = ImageDraw.Draw(im1)
# Subtle wood plank seams
for yy in (48, 96, 144):
    dr1.line([(0, yy), (640, yy)], fill=(108, 84, 148, 255), width=3)
f_bench = _load_font(96, serif=False, bold=True)
_center_text(dr1, 44, "SIG KAP", f_bench, (248, 246, 252, 255), 640)
im1.save(os.path.join(OUT_DIR, "SK_SigKapBench_Tex.png"))

# 2. SK_HeritagePlaque_Tex (768 x 512) — Grand Foyer Brass/Maroon Heritage Plaque ("SIGMA KAPPA | PHI CHAPTER | PURDUE UNIVERSITY | EST. 1918")
im2 = Image.new("RGBA", (768, 512), (96, 28, 56, 255))
dr2 = ImageDraw.Draw(im2)
dr2.rectangle([16, 16, 752, 496], outline=(216, 182, 102, 255), width=8)
dr2.rectangle([30, 30, 738, 482], outline=(188, 152, 78, 255), width=3)
_center_text(dr2, 56,  "Σ  Κ", _load_font(96, serif=True, bold=True), (235, 204, 128, 255), 768)
_center_text(dr2, 178, "SIGMA KAPPA SORORITY", _load_font(44, serif=True, bold=True), (248, 242, 232, 255), 768)
dr2.line([(130, 246), (638, 246)], fill=(216, 182, 102, 255), width=3)
_center_text(dr2, 268, "PHI CHAPTER  •  PURDUE UNIVERSITY", _load_font(28, serif=True, bold=True), (236, 212, 172, 255), 768)
_center_text(dr2, 326, "427 NORTH RUSSELL STREET", _load_font(26, serif=True, bold=False), (232, 224, 214, 255), 768)
_center_text(dr2, 384, "ONE HEART  •  ONE WAY  •  EST. 1918", _load_font(26, serif=True, bold=True), (218, 184, 112, 255), 768)
im2.save(os.path.join(OUT_DIR, "SK_HeritagePlaque_Tex.png"))

# 3. SK_AddressPlaque_Tex (384 x 160) — Crisp White & Gold "427" Transom / Entry Plaque (sv_01!)
im3 = Image.new("RGBA", (384, 160), (242, 240, 234, 255))
dr3 = ImageDraw.Draw(im3)
dr3.rounded_rectangle([10, 10, 374, 150], radius=14, outline=(52, 42, 36, 255), width=6)
_center_text(dr3, 30, "427", _load_font(84, serif=True, bold=True), (38, 30, 26, 255), 384)
im3.save(os.path.join(OUT_DIR, "SK_AddressPlaque_Tex.png"))

# 4. SK_ArtBotanical_Tex (512 x 640) — Framed Violet & Dove Botanical Parlor Painting (Sigma Kappa Official Flower: Violet!)
im4 = Image.new("RGBA", (512, 640), (240, 236, 226, 255))
dr4 = ImageDraw.Draw(im4)
dr4.rectangle([28, 28, 484, 612], fill=(246, 243, 235, 255), outline=(182, 166, 140, 255), width=4)
# Classical botanical violet cluster & sage stems
stems = [((256, 540), (175, 265)), ((256, 540), (256, 195)), ((256, 540), (338, 255)),
         ((256, 540), (135, 365)), ((256, 540), (376, 360))]
for a, b in stems:
    dr4.line([a, b], fill=(64, 102, 68, 255), width=6)
for lx, ly in [(170, 410), (340, 415), (200, 470), (312, 475)]:
    dr4.ellipse([lx-42, ly-24, lx+42, ly+24], fill=(74, 114, 72, 255))
# Violet blossoms (5 petals each + golden center)
for fx, fy, r in [(175, 255, 32), (256, 185, 38), (338, 245, 32), (140, 345, 28), (372, 342, 28), (256, 295, 30)]:
    for k in range(5):
        ang = 2 * math.pi * k / 5 - math.pi / 2
        px = fx + int(r * 0.65 * math.cos(ang))
        py = fy + int(r * 0.65 * math.sin(ang))
        col = (114, 64, 146, 255) if k % 2 == 0 else (142, 92, 174, 255)
        dr4.ellipse([px - r//2, py - r//2, px + r//2, py + r//2], fill=col)
    dr4.ellipse([fx-9, fy-9, fx+9, fy+9], fill=(236, 196, 68, 255))
_center_text(dr4, 558, "VIOLA  SORORIA  •  SIGMA KAPPA", _load_font(18, serif=True, bold=False), (92, 74, 96, 255), 512)
im4.save(os.path.join(OUT_DIR, "SK_ArtBotanical_Tex.png"))

# 5. SK_ArtCampus_Tex (640 x 448) — Framed Warm Watercolor Campus Bell Tower & Arch Landscape for Dining/Study Rooms
im5 = Image.new("RGBA", (640, 448), (226, 232, 240, 255))
dr5 = ImageDraw.Draw(im5)
# Soft sky gradient
for y in range(280):
    t = y / 280.0
    dr5.line([(0, y), (640, y)], fill=(int(176 + 52*t), int(198 + 38*t), int(226 + 18*t), 255))
# Golden autumn trees & campus lawn
dr5.rectangle([0, 280, 640, 448], fill=(104, 134, 84, 255))
dr5.polygon([(245, 448), (295, 280), (345, 280), (395, 448)], fill=(208, 198, 180, 255))
for tx, ty, rx, ry, col in [
    (110, 250, 78, 62, (164, 98, 48, 255)), (205, 260, 56, 48, (196, 142, 54, 255)),
    (445, 255, 62, 52, (186, 122, 48, 255)), (538, 248, 76, 62, (142, 84, 44, 255)),
]:
    dr5.ellipse([tx-rx, ty-ry, tx+rx, ty+ry], fill=col)
# Purdue Bell Tower silhouette in warm brick & limestone
dr5.rectangle([292, 82, 348, 288], fill=(146, 72, 52, 255))
dr5.rectangle([286, 128, 354, 140], fill=(224, 212, 188, 255))
dr5.rectangle([286, 206, 354, 218], fill=(224, 212, 188, 255))
dr5.polygon([(288, 82), (320, 46), (352, 82)], fill=(96, 88, 82, 255))
dr5.ellipse([306, 94, 334, 122], fill=(242, 236, 216, 255), outline=(60, 50, 44, 255), width=2)
im5.save(os.path.join(OUT_DIR, "SK_ArtCampus_Tex.png"))

# 6. SK_RugMedallion_Tex (512 x 512) — Classical Cream, Plum & Gold Woven Parlor Medallion Rug
im6 = Image.new("RGBA", (512, 512), (222, 212, 196, 255))
dr6 = ImageDraw.Draw(im6)
dr6.rectangle([14, 14, 498, 498], outline=(98, 42, 74, 255), width=18)
dr6.rectangle([42, 42, 470, 470], outline=(178, 148, 88, 255), width=6)
dr6.rectangle([58, 58, 454, 454], outline=(118, 92, 134, 255), width=4)
# Central floral diamond medallion
dr6.polygon([(256, 118), (382, 256), (256, 394), (130, 256)], fill=(116, 56, 86, 255), outline=(192, 162, 98, 255))
dr6.polygon([(256, 158), (344, 256), (256, 354), (168, 256)], fill=(228, 218, 200, 255))
dr6.ellipse([212, 212, 300, 300], fill=(138, 108, 158, 255), outline=(188, 156, 94, 255), width=5)
dr6.ellipse([236, 236, 276, 276], fill=(220, 190, 116, 255))
for cx, cy in [(86, 86), (426, 86), (86, 426), (426, 426)]:
    dr6.ellipse([cx-18, cy-18, cx+18, cy+18], fill=(116, 56, 86, 255))
im6.save(os.path.join(OUT_DIR, "SK_RugMedallion_Tex.png"))

print("Generated 6 high-res TrueType RGBA textures in", OUT_DIR)
