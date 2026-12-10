"""
R154 Drew & Brittany Brees Student-Athlete Academic Center + Holloway Gymnasium (BRES)
revision_r02 High-Resolution Procedural & Typographic RGBA Texture Generator (25 portable textures).
Addresses R01-F02 (deep forest ivy + B&W athletic Champions banner), R01-F03 (true #3B322E dark bronze),
R01-F04 (SE Holloway entrance sign), R01-F06 (zero-clip Drew Brees mural + 2F TV + Classroom TV + 2F carpet tiles),
R01-F07 (Newell rubber fleck floor), and R01-F08 (warm honey-maple Belin Court + Big Ten end-wall banners).
"""
import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/brees_student_athletic_academic_center/second_pass/revision_r02/textures")
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(1542)


def load_font(size, bold=True):
    candidates = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"]
        if bold
        else ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


# 1-2. Modular 3-Tone Flashed Purdue Red/Burgundy/Clinker Running-Bond Brick (2048x2048 Albedo + Bump)
W, H = 2048, 2048
br_alb = np.zeros((H, W, 4), dtype=np.float32)
br_bmp = np.zeros((H, W, 4), dtype=np.float32)
br_alb[..., :3] = [0.47, 0.43, 0.39]
br_alb[..., 3] = 1.0
br_bmp[..., :3] = 0.22
br_bmp[..., 3] = 1.0

rows, cols = 32, 10
rh, cw = H / rows, W / cols
m_h, m_w = 5, 6
palette = np.array([
    [0.445, 0.148, 0.118],
    [0.400, 0.130, 0.103],
    [0.478, 0.170, 0.130],
    [0.300, 0.100, 0.086],
    [0.162, 0.116, 0.112],
], dtype=np.float32)
weights = [0.36, 0.22, 0.14, 0.18, 0.10]

for r in range(rows):
    y0 = int(r * rh) + m_h
    y1 = int((r + 1) * rh) - 1
    x_off = int((r % 2) * cw * 0.5)
    for c in range(cols + 1):
        col_c = palette[rng.choice(len(palette), p=weights)] + rng.uniform(-0.025, 0.025, 3)
        col_c = np.clip(col_c, 0.08, 0.70)
        b_h = rng.uniform(0.76, 0.94)
        bx0 = int((c * cw + x_off) % W)
        bw = int(cw) - m_w
        xs = (np.arange(bw) + bx0) % W
        grain = rng.normal(0.0, 0.018, (max(1, y1 - y0), bw, 1)).astype(np.float32)
        br_alb[y0:y1, xs, :3] = np.clip(col_c[None, None, :] + grain, 0.05, 0.78)
        br_bmp[y0:y1, xs, :3] = np.clip(b_h + grain * 1.4, 0.35, 1.0)

Image.fromarray((br_alb * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Brick_Albedo.png")
Image.fromarray((br_bmp * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Brick_Bump.png")

# 3-4. Authentic Deep Dark Architectural Statuary Bronze Fascia (R01-F03: true sRGB #362E2A -> linear mean ~0.036, 0.026, 0.022!)
FW, FH = 512, 512
fa_alb = np.zeros((FH, FW, 4), dtype=np.float32)
fa_bmp = np.zeros((FH, FW, 4), dtype=np.float32)
yy = np.linspace(0, 16.0, FH, endpoint=False)[:, None]
frac = yy - np.floor(yy)
rib_profile = np.where(frac < 0.16, 0.35, np.where(frac < 0.24, 0.76, 0.98))
noise_f = rng.normal(0.0, 0.005, (FH, FW)).astype(np.float32)
# sRGB #38302B = (0.220, 0.188, 0.169) -> converts to Blender linear ~(0.039, 0.029, 0.024) matching S01/S02!
base_bz = np.array([0.215, 0.184, 0.166], dtype=np.float32)
fa_alb[..., :3] = np.clip(base_bz[None, None, :] * (0.76 + 0.28 * rib_profile[:, :, None]) + noise_f[:, :, None], 0.06, 0.26)
fa_alb[..., 3] = 1.0
fa_bmp[..., :3] = np.clip(rib_profile[:, :, None] + noise_f[:, :, None] * 0.5, 0.0, 1.0)
fa_bmp[..., 3] = 1.0
Image.fromarray((fa_alb * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Bronze_Fascia_Albedo.png")
Image.fromarray((fa_bmp * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Bronze_Fascia_Bump.png")

# 5. Weathered Dark Charcoal-Grey EPDM Roof Membrane (clean parallel roll seams, zero moire!)
RW, RH = 512, 512
epdm = np.zeros((RH, RW, 4), dtype=np.float32)
epdm[..., :3] = [0.215, 0.212, 0.206]
grit = rng.normal(0.0, 0.015, (RH, RW)).astype(np.float32)
gx = np.linspace(0, 6.283, RW)[None, :]
gy = np.linspace(0, 6.283, RH)[:, None]
soft_var = 0.014 * np.sin(gx) + 0.011 * np.cos(gy)
epdm[..., :3] = np.clip(epdm[..., :3] + (soft_var + grit)[:, :, None], 0.12, 0.34)
epdm[0:RH:128, :, :3] *= 0.86
epdm[1:RH:128, :, :3] *= 0.92
epdm[..., 3] = 1.0
Image.fromarray((epdm * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_EPDM_Roof.png")

# 6. Populous 2019 Ashlar Linear-Plank Carpet (1F Multi-Tone Charcoal/Slate + Champagne-Gold Planks!)
CW, CH = 1024, 1024
cp = np.zeros((CH, CW, 4), dtype=np.float32)
cp[..., 3] = 1.0
p_cols, p_rows = 16, 4
pw, ph = CW // p_cols, CH // p_rows
greys = [
    np.array([0.285, 0.295, 0.312], dtype=np.float32),
    np.array([0.215, 0.222, 0.236], dtype=np.float32),
    np.array([0.335, 0.345, 0.362], dtype=np.float32),
    np.array([0.250, 0.258, 0.272], dtype=np.float32),
]
gold_plank = np.array([0.825, 0.775, 0.635], dtype=np.float32)
for c in range(p_cols):
    y_stagger = (c % 2) * (ph // 2)
    for r in range(p_rows + 1):
        is_gold = (rng.random() < 0.075)
        base_c = gold_plank.copy() if is_gold else greys[rng.integers(0, len(greys))].copy()
        base_c = np.clip(base_c + rng.uniform(-0.02, 0.02, 3), 0.12, 0.90)
        ys = (np.arange(ph - 2) + r * ph + y_stagger) % CH
        xs = np.arange(c * pw + 1, (c + 1) * pw - 1)
        weave = rng.normal(0.0, 0.015, (len(ys), len(xs), 1)).astype(np.float32)
        cp[np.ix_(ys, xs, [0, 1, 2])] = np.clip(base_c[None, None, :] + weave, 0.08, 0.95)
Image.fromarray((cp * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Plank_Carpet.png")

# 7. White 2x2 Acoustic Ceiling Tile (ACT) Grid
AW, AH = 512, 512
act = np.ones((AH, AW, 4), dtype=np.float32)
act[..., :3] = 0.915 + rng.normal(0.0, 0.012, (AH, AW, 1))
for t in (0, 1, 2, 255, 256, 257, 510, 511):
    act[t, :, :3] = 0.72
    act[:, t, :3] = 0.72
act[..., :3] = np.clip(act[..., :3], 0.65, 0.96)
Image.fromarray((act * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_ACT_Ceil_2x2.png")

# 8. Commercial Restroom 300x300mm Porcelain Floor & Wainscot Ceramic Tile
TW, TH = 512, 512
rt = np.ones((TH, TW, 4), dtype=np.float32)
rt[..., :3] = 0.785
for r in range(4):
    for c in range(4):
        shade = 0.77 + rng.uniform(-0.025, 0.025)
        y0, y1 = r * 128 + 3, (r + 1) * 128 - 2
        x0, x1 = c * 128 + 3, (c + 1) * 128 - 2
        rt[y0:y1, x0:x1, :3] = np.clip(shade + rng.normal(0.0, 0.008, (y1 - y0, x1 - x0, 1)), 0.65, 0.88)
for k in range(0, 512, 128):
    rt[max(0, k - 2):min(512, k + 3), :, :3] = 0.48
    rt[:, max(0, k - 2):min(512, k + 3), :3] = 0.48
Image.fromarray((rt * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Restroom_Tile.png")

# 9. Framed West Wall "CHAMPIONS / P / SCHOLARS / CITIZENS" Athletic Banner (R01-F02: high-contrast monochrome stadium stripes & Purdue graphic design!)
BW, BH = 1400, 700
img_b = Image.new("RGBA", (BW, BH), (22, 23, 27, 255))
db = ImageDraw.Draw(img_b)
# Crisp high-contrast monochrome architectural diagonal photo-weave strips + halftone dot matrix (authentic Purdue Athletics banner graphics!)
for sx in range(-400, BW + 400, 72):
    shade = 34 if ((sx // 72) % 2 == 0) else 24
    db.polygon([(sx, 0), (sx + 48, 0), (sx + 210, BH), (sx + 162, BH)], fill=(shade, shade, shade + 2, 255))
# Subtle halftone stadium texture & 5 vertical gold-hairline grid dividers matching S01/S02 banner framing
for gx in (280, 560, 840, 1120):
    db.line([(gx, 24), (gx, BH - 24)], fill=(64, 58, 44, 255), width=2)
for hx in range(44, BW - 44, 28):
    for hy in range(155, BH - 155, 28):
        if ((hx + hy) // 28) % 2 == 0:
            db.ellipse((hx - 3, hy - 3, hx + 3, hy + 3), fill=(54, 56, 62, 255))
# Gold athletic accent stripes flanking Motion-P
db.rectangle((28, 308, BW - 148, 326), fill=(196, 166, 98, 255))
db.rectangle((28, 340, BW - 148, 348), fill=(115, 102, 72, 255))
db.rectangle((28, 362, BW - 148, 370), fill=(115, 102, 72, 255))
db.rectangle((28, 384, BW - 148, 402), fill=(196, 166, 98, 255))
# Crisp Purdue athletics secondary badge typography in left/right panels
db.text((54, 198), "PURDUE", font=load_font(42, bold=True), fill=(168, 168, 174, 255))
db.text((54, 248), "ATHLETICS", font=load_font(34, bold=True), fill=(198, 170, 106, 255))
db.text((54, 434), "BOILERMAKERS", font=load_font(32, bold=True), fill=(168, 168, 174, 255))
db.text((54, 476), "WEST LAFAYETTE", font=load_font(22, bold=True), fill=(138, 138, 144, 255))
db.text((942, 204), "ACADEMIC", font=load_font(38, bold=True), fill=(168, 168, 174, 255))
db.text((942, 248), "EXCELLENCE", font=load_font(34, bold=True), fill=(198, 170, 106, 255))
db.text((942, 434), "BIG TEN", font=load_font(36, bold=True), fill=(168, 168, 174, 255))
db.text((942, 478), "EST. 1869", font=load_font(24, bold=True), fill=(138, 138, 144, 255))

# Subtle gold framing border + dark scrim bands for crisp typography legibility
db.rectangle((14, 14, BW - 14, BH - 14), outline=(212, 184, 118, 255), width=10)
db.rectangle((26, 26, 760, 142), fill=(16, 17, 20, 235))
db.rectangle((26, 548, 540, 668), fill=(16, 17, 20, 235))
db.rectangle((1248, 235, 1372, 668), fill=(16, 17, 20, 235))

# Giant Purdue Motion-P centerpiece (bold white + Old Gold outline + black inner contour)
p_pts = [
    (470, 196), (860, 196), (924, 252), (892, 412), (804, 466),
    (618, 466), (590, 546), (434, 546), (492, 314), (434, 314),
]
db.polygon(p_pts, fill=(248, 246, 240, 255), outline=(214, 184, 114, 255), width=8)
db.polygon([(636, 286), (766, 286), (750, 370), (618, 370)], fill=(22, 23, 26, 255), outline=(214, 184, 114, 255), width=5)

db.text((54, 44), "CHAMPIONS", font=load_font(86, bold=True), fill=(248, 246, 240, 255))
db.text((54, 566), "SCHOLARS", font=load_font(74, bold=True), fill=(214, 184, 114, 255))
cit_img = Image.new("RGBA", (420, 110), (0, 0, 0, 0))
ImageDraw.Draw(cit_img).text((12, 14), "CITIZENS", font=load_font(74, bold=True), fill=(248, 246, 240, 255))
cit_rot = cit_img.rotate(90, expand=True)
img_b.paste(cit_rot, (1256, 248), cit_rot)
img_b.save(OUT / "BRES_Champions_Banner.png")

# 10. Holloway Gymnasium "BELIN COURT" Competition Hardwood Maple Floor (R01-F08: rich warm honey-amber maple matching S11!)
MCW, MCH = 1024, 2048
court = np.zeros((MCH, MCW, 4), dtype=np.float32)
court[..., 3] = 1.0
# Rich warm honey-maple planks (#D6AC72 .. #E4BE84 -> zero pale pink!)
for st in range(64):
    x0, x1 = st * 16, (st + 1) * 16
    tone = rng.uniform(0.91, 1.06)
    base_m = np.array([0.845 * tone, 0.675 * tone, 0.435 * tone], dtype=np.float32)
    yy_s = np.linspace(0, 28.0, MCH)[:, None]
    grain = 0.022 * np.sin(yy_s * rng.uniform(1.8, 3.6) + rng.uniform(0, 6.28)) + rng.normal(0.0, 0.010, (MCH, 16))
    court[:, x0:x1, :3] = np.clip(base_m[None, None, :] + grain[:, :, None], 0.35, 0.94)
    court[:, x0, :3] *= 0.87
img_c = Image.fromarray((court * 255).astype(np.uint8), "RGBA")
dc = ImageDraw.Draw(img_c)
# Jet-black volleyball perimeter apron border
dc.rectangle((148, 260, 876, 1788), fill=(18, 19, 22, 255))
# Warm inner 9m x 18m maple playing court
inner_crop = Image.fromarray((court[364:1684, 252:772] * 255).astype(np.uint8), "RGBA")
img_c.paste(inner_crop, (252, 364))
dc.rectangle((252, 364, 772, 1684), outline=(246, 246, 244, 255), width=8)
dc.line([(252, 1024), (772, 1024)], fill=(246, 246, 244, 255), width=8)
dc.line([(252, 804), (772, 804)], fill=(246, 246, 244, 255), width=7)
dc.line([(252, 1244), (772, 1244)], fill=(246, 246, 244, 255), width=7)
f_side = load_font(76, bold=True)
f_belin = load_font(44, bold=True)
for rot_ang, paste_xy in [(90, (774, 680)), (-90, (166, 680))]:
    st_i = Image.new("RGBA", (690, 96), (0, 0, 0, 0))
    ImageDraw.Draw(st_i).text((14, 6), "BOILERMAKERS", font=f_side, fill=(218, 186, 114, 255))
    st_i = st_i.rotate(rot_ang, expand=True)
    img_c.paste(st_i, paste_xy, st_i)
dc.text((370, 1615), "BELIN COURT", font=f_belin, fill=(22, 22, 26, 255))
t_top = Image.new("RGBA", (320, 56), (0, 0, 0, 0))
ImageDraw.Draw(t_top).text((10, 4), "BELIN COURT", font=f_belin, fill=(22, 22, 26, 255))
img_c.paste(t_top.rotate(180), (350, 382), t_top.rotate(180))
p_c = Image.new("RGBA", (420, 300), (0, 0, 0, 0))
dp = ImageDraw.Draw(p_c)
dp.polygon([(60, 40), (340, 40), (370, 90), (350, 185), (300, 220), (165, 220), (145, 275), (45, 275), (85, 115), (45, 115)], fill=(18, 19, 22, 255))
dp.polygon([(78, 56), (326, 56), (350, 94), (334, 172), (292, 202), (150, 202), (132, 258), (66, 258), (105, 98), (64, 98)], fill=(214, 182, 110, 255))
dp.polygon([(170, 96), (275, 96), (264, 154), (158, 154)], fill=(18, 19, 22, 255))
p_c_rot = p_c.rotate(90, expand=True)
img_c.paste(p_c_rot, (512 - p_c_rot.width // 2, 1024 - p_c_rot.height // 2), p_c_rot)
img_c.save(OUT / "BRES_Belin_Court.png")

# 11. 2F Drew Brees #15 Heritage Wall Mural (R01-F06: ZERO TV bezel clipping, ZERO bar-table blocking, crisp athletic #15 crest!)
# Wall span: U=-23.60..-13.60 (10.0m -> 1400px -> 140 px/m); Z=4.69..7.15 (2.46m -> 640px -> 260 px/m)
# TV span: U=-19.50..-17.70 -> x = 574..826; Z=5.79..6.73 -> y = 109..354
# Bar tables top Z=5.57 -> y = 411 from top! So ALL text stays STRICTLY above y=390 and OUTSIDE x=535..865!
img_m = Image.new("RGBA", (1400, 640), (20, 21, 24, 255))
dm = ImageDraw.Draw(img_m)
for x in range(0, 1400, 16):
    v = int(22 + 22 * math.sin(x / 1400.0 * math.pi))
    dm.rectangle((x, 0, x + 16, 640), fill=(v, v, v + 2, 255))
# Subtle diagonal stadium spotlight rays (no primitive gray circles!)
for rx0 in (-60, 140, 960, 1180):
    dm.polygon([(rx0, 0), (rx0 + 95, 0), (rx0 + 240, 640), (rx0 + 130, 640)], fill=(38, 39, 43, 255))
# Top banner cleanly ABOVE TV (y=16..76)
f_top = load_font(38, bold=True)
top_txt = "DREW BREES  #15  •  BOILERMAKER LEGACY"
tw_top = dm.textlength(top_txt, font=f_top)
dm.text(((1400 - tw_top) * 0.5, 20), top_txt, font=f_top, fill=(218, 188, 118, 255))
dm.line([(48, 76), (1352, 76)], fill=(214, 184, 114, 255), width=3)

# Left Athletic Portrait Emblem (x=48..252, y=94..390 — strictly ABOVE bar table y=411!):
# Crisp framed monochrome + Old Gold Purdue #15 Quarterback Jersey & Helmet Shield Crest (NO snowman!)
dm.rectangle((48, 94, 254, 388), fill=(15, 16, 19, 255), outline=(214, 184, 114, 255), width=3)
# Stylized Purdue Old Gold Helmet w/ dark facemask bar
dm.pieslice((96, 108, 206, 204), 175, 365, fill=(208, 178, 112, 255), outline=(245, 242, 232, 255), width=2)
dm.rectangle((96, 152, 206, 186), fill=(196, 166, 102, 255))
dm.rectangle((146, 158, 212, 194), fill=(26, 27, 30, 255), outline=(222, 224, 228, 255), width=3)
dm.line([(150, 170), (210, 170)], fill=(222, 224, 228, 255), width=2)
dm.line([(150, 182), (210, 182)], fill=(222, 224, 228, 255), width=2)
# Sculpted Purdue #15 football jersey shoulders & bold #15
dm.polygon([(66, 214), (236, 214), (246, 276), (222, 376), (80, 376), (56, 276)], fill=(28, 29, 34, 255), outline=(214, 184, 114, 255), width=3)
dm.line([(68, 230), (112, 216)], fill=(214, 184, 114, 255), width=5)
dm.line([(234, 230), (190, 216)], fill=(214, 184, 114, 255), width=5)
dm.text((92, 238), "15", font=load_font(104, bold=True), fill=(246, 244, 238, 255))

# Left Column Honors (strictly inside x=272..524, y=104..378 -> 100% clear of TV x=548..852 AND bar table y=411!)
f_ch = load_font(18, bold=True)
f_cs = load_font(16, bold=False)
for idx_l, (t1, t2) in enumerate([
    ("BIG TEN CHAMPION", "2001 Rose Bowl QB"),
    ("ACADEMIC ALL-AMERICAN", "Big Ten Medal of Honor"),
    ("MAXWELL AWARD", "2x Davey O'Brien Finalist"),
]):
    yy = 108 + idx_l * 94
    assert dm.textlength(t1, font=f_ch) <= 255, f"Left text too wide: {t1} ({dm.textlength(t1, font=f_ch)})"
    assert dm.textlength(t2, font=f_cs) <= 255, f"Left sub too wide: {t2} ({dm.textlength(t2, font=f_cs)})"
    dm.text((274, yy), t1, font=f_ch, fill=(218, 188, 118, 255))
    dm.text((274, yy + 30), t2, font=f_cs, fill=(235, 234, 230, 255))
    dm.line([(274, yy + 64), (520, yy + 64)], fill=(72, 66, 52, 255), width=1)

# Center Dedicated TV Reserve Frame (x=548..852, y=94..372 — TV sits cleanly inside x=574..826, y=109..354!)
dm.rectangle((548, 94, 852, 372), fill=(14, 15, 18, 255), outline=(165, 138, 82, 255), width=3)
cap_t = "CHAMPIONS  •  SCHOLARS  •  CITIZENS"
dm.text(((1400 - dm.textlength(cap_t, font=load_font(16, bold=True))) * 0.5, 384), cap_t, font=load_font(16, bold=True), fill=(214, 184, 114, 255))

# Right Column Honors (strictly inside x=884..1350, y=104..378 -> 100% clear of TV AND bar table y=411!)
for idx_r, (t1, t2) in enumerate([
    ("SUPER BOWL XLIV MVP", "World Champion Quarterback"),
    ("WALTER PAYTON AWARD", "NFL Man of the Year"),
    ("PURDUE HALL OF FAME", "Academic Center Benefactor"),
]):
    yy = 108 + idx_r * 94
    dm.text((884, yy), t1, font=f_ch, fill=(218, 188, 118, 255))
    dm.text((884, yy + 30), t2, font=f_cs, fill=(235, 234, 230, 255))
    dm.line([(884, yy + 64), (1330, yy + 64)], fill=(72, 66, 52, 255), width=1)

# Subtle clean lower architectural wainscot band below bar tables (zero text blocked!)
dm.rectangle((0, 420, 1400, 640), fill=(18, 19, 22, 255))
dm.line([(48, 420), (1352, 420)], fill=(125, 106, 66, 255), width=2)
img_m.save(OUT / "BRES_Drew_Brees_Mural.png")

# 12. 1F Open Study TV Display (Floor-accurate 1F Open Study Hub!)
img_tv = Image.new("RGBA", (1024, 512), (16, 22, 34, 255))
dtv = ImageDraw.Draw(img_tv)
dtv.rectangle((0, 0, 1024, 62), fill=(26, 28, 34, 255))
dtv.rectangle((0, 62, 1024, 68), fill=(207, 185, 145, 255))
dtv.text((34, 14), "PURDUE ATHLETICS  |  BREES 1F OPEN STUDY & TUTORING HUB", font=load_font(24, bold=True), fill=(214, 184, 114, 255))
dtv.text((285, 138), "BOILERMAKERS", font=load_font(62, bold=True), fill=(214, 184, 114, 255))
dtv.text((230, 235), "TODAY'S TUTORING & STUDY SCHEDULE", font=load_font(30, bold=True), fill=(238, 240, 246, 255))
for idx_s, row_s in enumerate(["09:00 AM  •  Calculus & Physics Drop-In (Room 120)", "01:30 PM  •  Academic Mentoring & Writing Lab", "05:00 PM  •  Student-Athlete Study Table"]):
    dtv.rectangle((140, 292 + idx_s * 54, 884, 336 + idx_s * 54), fill=(26, 36, 54, 255), outline=(145, 126, 84, 255), width=2)
    dtv.text((168, 302 + idx_s * 54), row_s, font=load_font(22, bold=False), fill=(230, 234, 240, 255))
img_tv.save(OUT / "BRES_Boilercast_TV.png")

# 13. Holloway Gymnasium NCAA Tournament Banners Strip
img_nb = Image.new("RGBA", (1024, 256), (24, 25, 28, 255))
dnb = ImageDraw.Draw(img_nb)
years = ["1981", "1982", "1983", "1984", "1985", "1987", "2004", "2005", "2006", "2008", "2010", "2011", "2013", "2019", "2021", "2024"]
bw_n = 1024 // len(years)
f_ny = load_font(22, bold=True)
f_ns = load_font(14, bold=True)
for i, yr in enumerate(years):
    x0 = i * bw_n + 4
    x1 = (i + 1) * bw_n - 4
    dnb.rectangle((x0, 12, x1, 240), fill=(22, 23, 26, 255), outline=(214, 184, 114, 255), width=3)
    dnb.rectangle((x0 + 4, 16, x1 - 4, 52), fill=(214, 184, 114, 255))
    dnb.text((x0 + 9, 24), "NCAA", font=f_ns, fill=(20, 20, 22, 255))
    dnb.text((x0 + 6, 98), yr, font=f_ny, fill=(246, 244, 238, 255))
    dnb.text((x0 + 10, 152), "VOLLEY", font=load_font(11, bold=True), fill=(214, 184, 114, 255))
    dnb.text((x0 + 16, 172), "BALL", font=load_font(11, bold=True), fill=(214, 184, 114, 255))
img_nb.save(OUT / "BRES_NCAA_Banners.png")

# 14. ITaP / Study Workstation Monitor Screen
img_mon = Image.new("RGBA", (512, 256), (236, 240, 246, 255))
dmn = ImageDraw.Draw(img_mon)
dmn.rectangle((0, 0, 512, 34), fill=(26, 32, 44, 255))
dmn.rectangle((0, 34, 512, 39), fill=(207, 185, 145, 255))
dmn.text((14, 8), "Purdue Brightspace  •  BRES Academic Center", font=load_font(15, bold=True), fill=(235, 235, 235, 255))
dmn.rectangle((24, 56, 236, 232), fill=(255, 255, 255, 255), outline=(198, 204, 214, 255), width=2)
dmn.rectangle((256, 56, 488, 146), fill=(255, 255, 255, 255), outline=(198, 204, 214, 255), width=2)
dmn.rectangle((256, 158, 488, 232), fill=(36, 98, 178, 255))
dmn.text((280, 182), "ITaP Lab Workstation", font=load_font(18, bold=True), fill=(255, 255, 255, 255))
for li in range(5):
    dmn.rectangle((40, 76 + li * 28, 210 - (li % 3) * 24, 88 + li * 28), fill=(185, 194, 208, 255))
img_mon.save(OUT / "BRES_ITaP_Monitor.png")

# 15. 2F Lounge Round Mahogany Coffee Table w/ Inlaid Purdue Motion-P
img_mt = Image.new("RGBA", (512, 512), (82, 42, 26, 255))
mt_np = np.array(img_mt, dtype=np.float32) / 255.0
yy_m = np.linspace(0, 14.0, 512)[:, None]
grain_m = 0.03 * np.sin(yy_m * 3.1) + rng.normal(0.0, 0.012, (512, 512))
mt_np[..., 0] = np.clip(mt_np[..., 0] + grain_m, 0.15, 0.50)
mt_np[..., 1] = np.clip(mt_np[..., 1] + grain_m * 0.6, 0.08, 0.30)
mt_np[..., 2] = np.clip(mt_np[..., 2] + grain_m * 0.4, 0.04, 0.20)
img_mt = Image.fromarray((mt_np * 255).astype(np.uint8), "RGBA")
dmt = ImageDraw.Draw(img_mt)
dmt.ellipse((14, 14, 498, 498), outline=(196, 162, 96, 255), width=6)
dmt.polygon([(140, 165), (365, 165), (390, 205), (374, 280), (332, 308), (225, 308), (208, 355), (128, 355), (160, 224), (128, 224)], fill=(20, 20, 24, 255), outline=(214, 184, 114, 255))
dmt.polygon([(156, 178), (352, 178), (372, 210), (358, 268), (324, 294), (212, 294), (196, 340), (146, 340), (176, 210), (144, 210)], fill=(214, 184, 114, 255))
dmt.polygon([(230, 210), (312, 210), (304, 256), (220, 256)], fill=(20, 20, 24, 255))
img_mt.save(OUT / "BRES_MotionP_Table.png")

# 16-17. Deep Lush Forest-Green Climbing Boston Ivy Leaf Foliage Texture + Bump (R01-F02: #183212..#3A5E26, zero pale mint!)
IW, IH = 1024, 1024
ivy_img = Image.new("RGBA", (IW, IH), (16, 28, 12, 255))
ivy_bmp = Image.new("RGBA", (IW, IH), (38, 38, 38, 255))
di = ImageDraw.Draw(ivy_img)
dib = ImageDraw.Draw(ivy_bmp)
leaf_layers = [
    (1100, (20, 42, 16), (32, 58, 22), 88, 125, 18, 28),
    (1100, (32, 62, 22), (48, 82, 28), 140, 190, 15, 24),
    (800,  (46, 84, 28), (66, 106, 36), 200, 248, 12, 20),
]
for n_lf, c_lo, c_hi, b_lo, b_hi, r_lo, r_hi in leaf_layers:
    for _ in range(n_lf):
        cx = int(rng.integers(0, IW))
        cy = int(rng.integers(0, IH))
        r = float(rng.uniform(r_lo, r_hi))
        ang = float(rng.uniform(0, 2.0 * math.pi))
        t_c = float(rng.random())
        col = (
            int(c_lo[0] + t_c * (c_hi[0] - c_lo[0]) + rng.integers(-6, 7)),
            int(c_lo[1] + t_c * (c_hi[1] - c_lo[1]) + rng.integers(-8, 9)),
            int(c_lo[2] + t_c * (c_hi[2] - c_lo[2]) + rng.integers(-5, 6)),
            255,
        )
        col = tuple(max(8, min(135, v)) for v in col[:3]) + (255,)
        bv = int(rng.integers(b_lo, b_hi))
        bcol = (bv, bv, bv, 255)
        pts = []
        for lobe_a, rad_mul in [(-0.75, 0.85), (-0.35, 0.55), (0.0, 1.15), (0.35, 0.55), (0.75, 0.85), (1.45, 0.52), (3.14, 0.42), (-1.45, 0.52)]:
            aa = ang + lobe_a
            pts.append((cx + math.cos(aa) * r * rad_mul, cy + math.sin(aa) * r * rad_mul))
        for ox in (-IW, 0, IW):
            for oy in (-IH, 0, IH):
                if -40 <= cx + ox <= IW + 40 and -40 <= cy + oy <= IH + 40:
                    sh = [(px + ox, py + oy) for (px, py) in pts]
                    di.polygon(sh, fill=col, outline=(max(6, col[0] - 14), max(10, col[1] - 18), max(4, col[2] - 10), 255))
                    dib.polygon(sh, fill=bcol, outline=(max(16, bv - 45),) * 3 + (255,))
                    di.line([(cx + ox, cy + oy), (cx + ox + math.cos(ang) * r * 0.88, cy + oy + math.sin(ang) * r * 0.88)],
                            fill=(min(145, col[0] + 16), min(155, col[1] + 22), min(105, col[2] + 10), 255), width=1)
ivy_img.save(OUT / "BRES_Boston_Ivy_Leaves.png")
ivy_bmp.save(OUT / "BRES_Boston_Ivy_Bump.png")

# 18. Crisp Authentic 50-Star, 13-Stripe US Flag for Holloway Gymnasium NE Wall
FW_U, FH_U = 1024, 540
img_us = Image.new("RGBA", (FW_U, FH_U), (242, 240, 236, 255))
dus = ImageDraw.Draw(img_us)
sh_u = FH_U / 13.0
for st in range(13):
    if st % 2 == 0:
        dus.rectangle((0, int(st * sh_u), FW_U, int((st + 1) * sh_u)), fill=(178, 34, 52, 255))
canton_w = int(FW_U * 0.40)
canton_h = int(7 * sh_u)
dus.rectangle((0, 0, canton_w, canton_h), fill=(26, 46, 94, 255))
for row_s in range(9):
    n_st = 6 if row_s % 2 == 0 else 5
    sy_u = int((row_s + 0.8) * (canton_h / 9.6))
    for col_s in range(n_st):
        sx_u = int(((col_s + (0.5 if row_s % 2 == 0 else 1.0)) * (canton_w / 6.0)))
        dus.ellipse((sx_u - 6, sy_u - 6, sx_u + 6, sy_u + 6), fill=(246, 246, 248, 255))
img_us.save(OUT / "BRES_US_Flag.png")

# 19. Dedicated Holloway Gymnasium Volleyball Digital LED Scoreboard & Gondola Display
img_sb = Image.new("RGBA", (1024, 512), (14, 15, 18, 255))
dsb = ImageDraw.Draw(img_sb)
dsb.rectangle((0, 0, 1024, 72), fill=(24, 25, 30, 255))
dsb.rectangle((0, 72, 1024, 80), fill=(214, 184, 114, 255))
dsb.text((140, 18), "HOLLOWAY GYMNASIUM  •  BELIN COURT", font=load_font(34, bold=True), fill=(218, 188, 118, 255))
dsb.rectangle((42, 110, 355, 378), fill=(22, 24, 30, 255), outline=(214, 184, 114, 255), width=4)
dsb.rectangle((388, 130, 636, 358), fill=(20, 22, 28, 255), outline=(145, 128, 86, 255), width=3)
dsb.rectangle((669, 110, 982, 378), fill=(22, 24, 30, 255), outline=(160, 165, 175, 255), width=4)
dsb.text((104, 126), "PURDUE", font=load_font(44, bold=True), fill=(218, 188, 118, 255))
dsb.text((112, 198), "25", font=load_font(148, bold=True), fill=(252, 226, 132, 255))
dsb.text((442, 152), "SET 3", font=load_font(46, bold=True), fill=(240, 240, 244, 255))
dsb.text((425, 236), "SETS  2 - 0", font=load_font(34, bold=True), fill=(218, 188, 118, 255))
dsb.text((748, 126), "GUEST", font=load_font(44, bold=True), fill=(230, 234, 240, 255))
dsb.text((742, 198), "18", font=load_font(148, bold=True), fill=(246, 128, 92, 255))
dsb.rectangle((42, 412, 982, 482), fill=(214, 184, 114, 255))
dsb.text((196, 428), "BOILERMAKER VOLLEYBALL  •  BIG TEN", font=load_font(32, bold=True), fill=(18, 18, 22, 255))
img_sb.save(OUT / "BRES_Holloway_Scoreboard.png")

# 20. NEW: 2F Commercial Woven Taupe/Heather Carpet Tiles (R01-F06: eliminates flat beige 2F floor!)
CTW, CTH = 1024, 1024
ct2 = np.zeros((CTH, CTW, 4), dtype=np.float32)
ct2[..., 3] = 1.0
for r in range(4):
    for c in range(4):
        y0, y1 = r * 256, (r + 1) * 256
        x0, x1 = c * 256, (c + 1) * 256
        base_t = np.array([0.46, 0.43, 0.39], dtype=np.float32) + rng.uniform(-0.025, 0.025, 3)
        # Alternating quarter-turn woven rib texture (horizontal vs vertical loop pile!)
        if (r + c) % 2 == 0:
            rib = 0.022 * np.sin(np.linspace(0, 64.0 * math.pi, 256))[:, None]
        else:
            rib = 0.022 * np.sin(np.linspace(0, 64.0 * math.pi, 256))[None, :]
        heather = rng.normal(0.0, 0.024, (256, 256, 1)).astype(np.float32)
        ct2[y0:y1, x0:x1, :3] = np.clip(base_t[None, None, :] + rib[:, :, None] + heather, 0.20, 0.72)
        # Crisp subtle 2px tile seam
        ct2[y0:y0 + 2, x0:x1, :3] *= 0.76
        ct2[y0:y1, x0:x0 + 2, :3] *= 0.76
Image.fromarray((ct2 * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_2F_Carpet_Tiles.png")

# 21. NEW: Floor-Accurate 2F Drew Brees Lounge TV Display (R01-F06: says BRES 2F, never 1F!)
img_tv2 = Image.new("RGBA", (1024, 512), (16, 18, 22, 255))
dt2 = ImageDraw.Draw(img_tv2)
dt2.rectangle((0, 0, 1024, 64), fill=(26, 27, 32, 255))
dt2.rectangle((0, 64, 1024, 72), fill=(214, 184, 114, 255))
dt2.text((34, 16), "PURDUE ATHLETICS  |  BRES 2F  •  DREW BREES #15 LOUNGE", font=load_font(24, bold=True), fill=(218, 188, 118, 255))
dt2.rectangle((48, 104, 620, 456), fill=(28, 34, 44, 255), outline=(214, 184, 114, 255), width=3)
dt2.text((90, 148), "BOILERMAKER", font=load_font(56, bold=True), fill=(218, 188, 118, 255))
dt2.text((90, 224), "ALL-ACCESS", font=load_font(62, bold=True), fill=(246, 246, 248, 255))
dt2.text((90, 318), "LIVE CAMPUS ATHLETICS FEED", font=load_font(24, bold=True), fill=(185, 194, 206, 255))
dt2.rectangle((90, 372, 255, 418), fill=(195, 36, 42, 255))
dt2.text((112, 382), "●  ON AIR", font=load_font(24, bold=True), fill=(255, 255, 255, 255))
# Right sidebar scores/updates
dt2.rectangle((654, 104, 976, 456), fill=(22, 24, 30, 255), outline=(110, 100, 76, 255), width=2)
dt2.text((682, 126), "PURDUE SCORES", font=load_font(24, bold=True), fill=(218, 188, 118, 255))
for i_sc, sc_t in enumerate(["VB: PUR 3 - 0 IU", "MBB: PUR 84 - 71", "FB: ROSS-ADE SAT", "GPA: 3.38 RECORD"]):
    dt2.rectangle((676, 178 + i_sc * 64, 954, 226 + i_sc * 64), fill=(32, 36, 44, 255))
    dt2.text((692, 190 + i_sc * 64), sc_t, font=load_font(20, bold=True), fill=(238, 240, 244, 255))
img_tv2.save(OUT / "BRES_Lounge_2F_TV.png")

# 22. NEW: Floor-Accurate 1F Dividable Classroom BoilerCast Lecture Slide (R01-F06!)
img_cls = Image.new("RGBA", (1024, 512), (242, 244, 248, 255))
dcl = ImageDraw.Draw(img_cls)
dcl.rectangle((0, 0, 1024, 74), fill=(22, 24, 30, 255))
dcl.rectangle((0, 74, 1024, 82), fill=(214, 184, 114, 255))
dcl.text((34, 20), "BOILERCAST  •  BRES 1F FLEXIBLE CLASSROOM  |  LEADERSHIP SEMINAR", font=load_font(23, bold=True), fill=(218, 188, 118, 255))
dcl.text((48, 112), "Student-Athlete Academic Success Framework", font=load_font(34, bold=True), fill=(22, 26, 36, 255))
for idx_b, bt in enumerate(["1. Weekly Academic Advisor & Learning Specialist Check-Ins", "2. Small-Group Collaborative Problem Solving (Pods A-F)", "3. Exam Preparation & Purdue Brightspace Analytics", "4. Travel & Competition Academic Continuity Plan"]):
    dcl.text((66, 184 + idx_b * 62), bt, font=load_font(24, bold=False), fill=(44, 50, 62, 255))
dcl.rectangle((720, 180, 968, 438), fill=(226, 232, 242, 255), outline=(145, 126, 84, 255), width=3)
dcl.text((756, 198), "TERM METRICS", font=load_font(20, bold=True), fill=(26, 30, 38, 255))
for bi, bh_v in enumerate((95, 130, 165, 195)):
    bx = 752 + bi * 50
    dcl.rectangle((bx, 418 - bh_v, bx + 34, 418), fill=(198, 164, 92, 255) if bi == 3 else (46, 64, 96, 255))
img_cls.save(OUT / "BRES_Classroom_TV.png")

# 23. NEW: Holloway Gymnasium Big Ten & Purdue Championship End-Wall Banners (R01-F08: replaces blank flat colored rectangles!)
img_b10 = Image.new("RGBA", (1024, 384), (24, 25, 28, 255))
db1 = ImageDraw.Draw(img_b10)
b_specs = [
    ((22, 44, 92), "BIG TEN", "1979", "CHAMPS"),
    ((165, 28, 36), "BIG TEN", "1982", "CHAMPS"),
    ((186, 152, 82), "PURDUE", "1985", "BIG TEN"),
    ((22, 44, 92), "ELITE 8", "2010", "NCAA"),
    ((165, 28, 36), "ELITE 8", "2020", "NCAA"),
    ((30, 32, 36), "SWEET 16", "2024", "NCAA"),
]
bw_b = 1024 // 6
for idx_bn, (bg_rgb, l1, yr_b, l3) in enumerate(b_specs):
    x0 = idx_bn * bw_b + 8
    x1 = (idx_bn + 1) * bw_b - 8
    db1.rectangle((x0, 14, x1, 368), fill=bg_rgb + (255,), outline=(218, 188, 118, 255), width=4)
    db1.rectangle((x0 + 8, 22, x1 - 8, 76), fill=(218, 188, 118, 255))
    db1.text((x0 + 18, 34), l1, font=load_font(22, bold=True), fill=(18, 19, 22, 255))
    db1.text((x0 + 26, 138), yr_b, font=load_font(40, bold=True), fill=(248, 246, 240, 255))
    db1.line([(x0 + 22, 212), (x1 - 22, 212)], fill=(218, 188, 118, 255), width=3)
    db1.text((x0 + 22, 246), l3, font=load_font(22, bold=True), fill=(238, 228, 196, 255))
    # Decorative bottom pennant V-chevron
    db1.polygon([(x0 + 30, 315), ((x0 + x1) // 2, 348), (x1 - 30, 315)], fill=(218, 188, 118, 255))
img_b10.save(OUT / "BRES_BigTen_Banners.png")

# 24. NEW: Newell Training Room Speckled Athletic Rubber Floor Texture (R01-F07!)
RFW, RFH = 512, 512
rf = np.zeros((RFH, RFW, 4), dtype=np.float32)
rf[..., :3] = [0.155, 0.162, 0.174]
rf[..., :3] += rng.normal(0.0, 0.012, (RFH, RFW, 1))
# Classic EPDM gold/grey/white athletic rubber floor flecks!
for _ in range(3800):
    fx, fy = int(rng.integers(0, RFW - 3)), int(rng.integers(0, RFH - 3))
    c_fl = rng.choice([0, 1, 2], p=[0.55, 0.30, 0.15])
    col_f = ([0.36, 0.37, 0.39], [0.58, 0.56, 0.52], [0.76, 0.64, 0.34])[c_fl]
    rf[fy:fy + 2, fx:fx + 2, :3] = col_f
rf[..., :3] = np.clip(rf[..., :3], 0.08, 0.85)
rf[..., 3] = 1.0
Image.fromarray((rf * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Rubber_Fleck.png")

# 25. NEW: Discreet SE Weist Fan Plaza "HOLLOWAY GYMNASIUM" Entrance Header Plaque (R01-F04!)
img_he = Image.new("RGBA", (1024, 192), (38, 32, 28, 255))
dhe = ImageDraw.Draw(img_he)
dhe.rectangle((6, 6, 1018, 186), outline=(214, 184, 114, 255), width=5)
dhe.text((168, 30), "HOLLOWAY GYMNASIUM", font=load_font(56, bold=True), fill=(218, 188, 118, 255))
dhe.text((238, 114), "SALLY & BOB WEIST PLAZA ENTRANCE", font=load_font(28, bold=True), fill=(238, 236, 230, 255))
img_he.save(OUT / "BRES_Holloway_Entrance_Sign.png")

print(f"[OK] Generated {len(list(OUT.glob('*.png')))} R154 revision_r02 RGBA textures in {OUT}")
