"""
R154 Drew & Brittany Brees Student-Athlete Academic Center + Holloway Gymnasium (BRES)
High-Resolution Procedural & Typographic RGBA Texture Generator (15 portable textures).
"""
import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/brees_student_athletic_academic_center/second_pass/revision_r01/textures")
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(154)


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


# 1-2. Modular 3-Tone Flashed Purdue Red/Burgundy/Clinker Running-Bond Brick (Albedo + Bump)
# 32 courses vertically x 10 stretchers horizontally -> zero visible tiling repeat!
W, H = 2048, 2048
br_alb = np.zeros((H, W, 4), dtype=np.float32)
br_bmp = np.zeros((H, W, 4), dtype=np.float32)
br_alb[..., :3] = [0.49, 0.45, 0.41]  # warm weathered mortar
br_alb[..., 3] = 1.0
br_bmp[..., :3] = 0.22
br_bmp[..., 3] = 1.0

rows, cols = 32, 10
rh, cw = H / rows, W / cols
m_h, m_w = 5, 6
palette = np.array([
    [0.445, 0.148, 0.118],  # warm Purdue russet red
    [0.405, 0.132, 0.105],  # rich terracotta brick
    [0.480, 0.172, 0.132],  # sunlit clay red
    [0.305, 0.102, 0.088],  # deep burgundy flash
    [0.165, 0.118, 0.115],  # dark manganese clinker
], dtype=np.float32)
weights = [0.36, 0.22, 0.14, 0.18, 0.10]

for r in range(rows):
    y0 = int(r * rh) + m_h
    y1 = int((r + 1) * rh) - 1
    x_off = int((r % 2) * cw * 0.5)
    for c in range(cols + 1):
        col_c = palette[rng.choice(len(palette), p=weights)] + rng.uniform(-0.025, 0.025, 3)
        col_c = np.clip(col_c, 0.08, 0.72)
        b_h = rng.uniform(0.76, 0.94)
        bx0 = int((c * cw + x_off) % W)
        bw = int(cw) - m_w
        xs = (np.arange(bw) + bx0) % W
        grain = rng.normal(0.0, 0.018, (max(1, y1 - y0), bw, 1)).astype(np.float32)
        br_alb[y0:y1, xs, :3] = np.clip(col_c[None, None, :] + grain, 0.05, 0.80)
        br_bmp[y0:y1, xs, :3] = np.clip(b_h + grain * 1.4, 0.35, 1.0)

Image.fromarray((br_alb * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Brick_Albedo.png")
Image.fromarray((br_bmp * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Brick_Bump.png")

# 3-4. Warm Dark Architectural Bronze Horizontal-Ribbed Fascia (16 ribs @ 0.140m pitch)
FW, FH = 512, 512
fa_alb = np.zeros((FH, FW, 4), dtype=np.float32)
fa_bmp = np.zeros((FH, FW, 4), dtype=np.float32)
yy = np.linspace(0, 16.0, FH, endpoint=False)[:, None]
frac = yy - np.floor(yy)
rib_profile = np.where(frac < 0.16, 0.30, np.where(frac < 0.24, 0.72, 0.96))
noise_f = rng.normal(0.0, 0.008, (FH, FW)).astype(np.float32)
# Warm dark statuary umber-bronze #2A231E (matching S01/S02!)
base_bz = np.array([0.165, 0.138, 0.122], dtype=np.float32)
fa_alb[..., :3] = np.clip(base_bz[None, None, :] * (0.68 + 0.36 * rib_profile[:, :, None]) + noise_f[:, :, None], 0.04, 0.32)
fa_alb[..., 3] = 1.0
fa_bmp[..., :3] = np.clip(rib_profile[:, :, None] + noise_f[:, :, None] * 0.5, 0.0, 1.0)
fa_bmp[..., 3] = 1.0
Image.fromarray((fa_alb * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Bronze_Fascia_Albedo.png")
Image.fromarray((fa_bmp * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Bronze_Fascia_Bump.png")

# 5. Weathered Dark Charcoal-Grey EPDM Roof Membrane (clean parallel roll seams, ZERO diagonal moire!)
RW, RH = 512, 512
epdm = np.zeros((RH, RW, 4), dtype=np.float32)
epdm[..., :3] = [0.215, 0.212, 0.206]
grit = rng.normal(0.0, 0.016, (RH, RW)).astype(np.float32)
# Soft low-frequency horizontal weathering bands (zero diagonal checker!)
gx = np.linspace(0, 6.283, RW)[None, :]
gy = np.linspace(0, 6.283, RH)[:, None]
soft_var = 0.015 * np.sin(gx) + 0.012 * np.cos(gy)
epdm[..., :3] = np.clip(epdm[..., :3] + (soft_var + grit)[:, :, None], 0.12, 0.36)
epdm[0:RH:128, :, :3] *= 0.86
epdm[1:RH:128, :, :3] *= 0.92
epdm[..., 3] = 1.0
Image.fromarray((epdm * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_EPDM_Roof.png")

# 6. Populous 2019 Ashlar Linear-Plank Carpet (Multi-Tone Charcoal/Slate + ~6% Champagne-Gold Planks!)
CW, CH = 1024, 1024
cp = np.zeros((CH, CW, 4), dtype=np.float32)
cp[..., 3] = 1.0
p_cols, p_rows = 16, 4  # 0.25m wide x 1.00m long planks -> tile UV @ (1/4.0, 1/4.0)
pw, ph = CW // p_cols, CH // p_rows
greys = [
    np.array([0.285, 0.295, 0.312], dtype=np.float32),  # medium slate #4C4E52
    np.array([0.215, 0.222, 0.236], dtype=np.float32),  # dark charcoal #34363A
    np.array([0.335, 0.345, 0.362], dtype=np.float32),  # heather pewter
    np.array([0.250, 0.258, 0.272], dtype=np.float32),
]
gold_plank = np.array([0.825, 0.775, 0.635], dtype=np.float32)  # pale champagne-gold #D8CCA8
for c in range(p_cols):
    y_stagger = (c % 2) * (ph // 2)
    for r in range(p_rows + 1):
        is_gold = (rng.random() < 0.075)
        base_c = gold_plank.copy() if is_gold else greys[rng.integers(0, len(greys))].copy()
        base_c = np.clip(base_c + rng.uniform(-0.02, 0.02, 3), 0.12, 0.90)
        x0, x1 = c * pw, (c + 1) * pw
        ys = (np.arange(ph) + r * ph + y_stagger) % CH
        # Fine linear ribbed weave along plank length (Y)
        weave = (0.015 * np.sin(np.arange(pw)[None, :] * 1.4) + rng.normal(0.0, 0.018, (ph, pw))).astype(np.float32)
        cp[ys, x0:x1, :3] = np.clip(base_c[None, None, :] + weave[:, :, None], 0.08, 0.95)
        cp[ys[0], x0:x1, :3] *= 0.76
        cp[ys, x0, :3] *= 0.80
Image.fromarray((cp * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Plank_Carpet.png")

# 7. Crisp 1:1 Square 2x2 ft Fine-Fissured White ACT Ceiling Tile
AW, AH = 512, 512
act = np.ones((AH, AW, 4), dtype=np.float32)
act[..., :3] = 0.925
act[..., :3] += rng.normal(0.0, 0.014, (AH, AW, 1)).astype(np.float32)
# 2x2 grid of tiles per 512x512 (UV scaled by 1/1.22 -> exact 0.61m = 2ft tiles!)
for k in (0, 256):
    act[k:k + 5, :, :3] = 0.72
    act[:, k:k + 5, :3] = 0.72
    act[k + 5:k + 7, :, :3] = 0.82
    act[:, k + 5:k + 7, :3] = 0.82
act[..., :3] = np.clip(act[..., :3], 0.0, 1.0)
Image.fromarray((act * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_ACT_Ceil_2x2.png")

# 8. Crisp 300x300 mm Warm-Grey Ceramic Restroom Floor & Wainscot Tile
TW, TH = 512, 512
rt = np.ones((TH, TW, 4), dtype=np.float32)
rt[..., :3] = [0.80, 0.79, 0.76]
rt[..., :3] += rng.normal(0.0, 0.012, (TH, TW, 1)).astype(np.float32)
for k in range(0, 512, 128):
    rt[k:k + 5, :, :3] = [0.46, 0.45, 0.43]
    rt[:, k:k + 5, :3] = [0.46, 0.45, 0.43]
rt[..., :3] = np.clip(rt[..., :3], 0.0, 1.0)
Image.fromarray((rt * 255).astype(np.uint8), "RGBA").save(OUT / "BRES_Restroom_Tile.png")

# 9. Framed West Facade "CHAMPIONS / P / SCHOLARS / CITIZENS" Banner (1400x700 -> crisp vector athletic graphic!)
img_b = Image.new("RGBA", (1400, 700), (24, 24, 27, 255))
dr = ImageDraw.Draw(img_b)
# Dynamic diagonal Old Gold & Charcoal athletics stadium background rays
for i in range(14):
    x0 = -100 + i * 120
    col = (36, 36, 40, 255) if i % 2 == 0 else (48, 44, 34, 255)
    dr.polygon([(x0, 0), (x0 + 80, 0), (x0 - 80, 700), (x0 - 160, 700)], fill=col)
# Stylized athlete & student collage panels (monochrome & gold accents, zero copyrighted photos)
for cx, cy, rad, col in [
    (210, 410, 115, (62, 62, 66, 255)),
    (420, 450, 105, (78, 72, 56, 255)),
    (990, 440, 110, (66, 66, 72, 255)),
    (1170, 390, 95, (86, 76, 52, 255)),
]:
    dr.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col, outline=(206, 184, 136, 255), width=5)
# Bold stylized Purdue Motion-P centerpiece
p_gold = (207, 185, 145, 255)
p_blk = (18, 18, 20, 255)
# Outer gold italic P polygon
dr.polygon([(525, 255), (890, 255), (925, 315), (900, 425), (840, 470), (655, 470), (630, 565), (505, 565), (555, 345), (510, 345)], fill=p_gold, outline=(255, 255, 255, 255))
dr.polygon([(545, 275), (875, 275), (902, 318), (882, 408), (830, 448), (635, 448), (610, 545), (528, 545), (578, 325), (532, 325)], fill=(250, 250, 248, 255))
dr.polygon([(665, 322), (805, 322), (792, 395), (650, 395)], fill=p_blk)
# Bold top "CHAMPIONS" lettering
f_big = load_font(150, bold=True)
f_med = load_font(96, bold=True)
f_vert = load_font(76, bold=True)
dr.text((92, 26), "CHAMPIONS", font=f_big, fill=(246, 244, 238, 255), stroke_width=5, stroke_fill=(15, 15, 18, 255))
dr.text((88, 575), "SCHOLARS", font=f_med, fill=(244, 240, 228, 255), stroke_width=4, stroke_fill=(15, 15, 18, 255))
# Vertical "CITIZENS" along right edge
txt_cit = Image.new("RGBA", (620, 120), (0, 0, 0, 0))
d_cit = ImageDraw.Draw(txt_cit)
d_cit.text((30, 12), "CITIZENS", font=f_vert, fill=(244, 240, 228, 255), stroke_width=4, stroke_fill=(15, 15, 18, 255))
txt_cit = txt_cit.rotate(90, expand=True)
img_b.paste(txt_cit, (1265, 55), txt_cit)
dr.rectangle((6, 6, 1393, 693), outline=(186, 154, 88, 255), width=10)
img_b.save(OUT / "BRES_Champions_Banner.png")

# 10. Holloway Gymnasium "BELIN COURT" Playing Floor (2048x1024; U=Y_court, V=X_court -> N-S orientation!)
# Court slab covers U=[-0.5..+33.5] (34m E-W? Wait: Belin Court itself is ~18m E-W x 28m N-S centered inside bleachers!)
# Map 1024 (X) = E-W (18.0m wide) and 2048 (Y) = N-S (28.0m long) -> matches S11 N-S court!
CW_C, CH_C = 1024, 2048
c_np = np.zeros((CH_C, CW_C, 4), dtype=np.float32)
c_np[..., 3] = 1.0
# Natural clear-finished hard maple strip flooring running N-S (along Y)
strip_w = 8
for sx in range(0, CW_C, strip_w):
    tone = rng.uniform(-0.045, 0.045)
    col_m = np.clip(np.array([0.815, 0.625, 0.375], dtype=np.float32) + tone, 0.55, 0.92)
    c_np[:, sx:sx + strip_w, :3] = col_m[None, None, :]
    c_np[:, sx, :3] *= 0.90
# Subtle wood grain along Y
c_np[..., :3] = np.clip(c_np[..., :3] + rng.normal(0.0, 0.012, (CH_C, CW_C, 1)), 0.0, 1.0)
img_c = Image.fromarray((c_np * 255).astype(np.uint8), "RGBA")
dc = ImageDraw.Draw(img_c)
# Wide matte-black painted perimeter court border (matching S11!)
# Outer maple free apron -> black border box around 9m x 18m volleyball court!
# Scale: 1024 px = 18.0 m -> 56.89 px/m; 2048 px = 28.0 m -> 73.14 px/m (keep exact aspect: use 18m x 28m!)
# Volleyball court 9.0m x 18.0m centered at (512, 1024): half_x = 256, half_y = 658
bx0, by0, bx1, by1 = 160, 260, 864, 1788  # outer black border
cx0, cy0, cx1, cy1 = 256, 366, 768, 1682  # inner 9m x 18m maple playing surface
# Paint black border frame
dc.rectangle((bx0, by0, bx1, by1), fill=(24, 25, 28, 255))
# Re-paste clean maple playing surface inside court lines
maple_inner = Image.fromarray((c_np[cy0:cy1, cx0:cx1] * 255).astype(np.uint8), "RGBA")
img_c.paste(maple_inner, (cx0, cy0))
# Crisp white court boundary lines + center line + 3m attack lines
lw = 7
dc.rectangle((cx0, cy0, cx1, cy1), outline=(245, 245, 245, 255), width=lw)
dc.line([(cx0, 1024), (cx1, 1024)], fill=(245, 245, 245, 255), width=lw)
dc.line([(cx0, 1024 - 219), (cx1, 1024 - 219)], fill=(245, 245, 245, 255), width=lw)
dc.line([(cx0, 1024 + 219), (cx1, 1024 + 219)], fill=(245, 245, 245, 255), width=lw)
# Gold "BOILERMAKERS" along East & West black sidelines (just like S11!)
f_side = load_font(78, bold=True)
f_belin = load_font(44, bold=True)
for rot_ang, paste_xy in [(90, (772, 680)), (-90, (166, 680))]:
    st = Image.new("RGBA", (690, 96), (0, 0, 0, 0))
    ds = ImageDraw.Draw(st)
    ds.text((14, 6), "BOILERMAKERS", font=f_side, fill=(214, 184, 114, 255))
    st = st.rotate(rot_ang, expand=True)
    img_c.paste(st, paste_xy, st)
# "BELIN COURT" painted in black on maple near both baselines (matching S11!)
dc.text((370, 1615), "BELIN COURT", font=f_belin, fill=(28, 28, 32, 255))
t_top = Image.new("RGBA", (320, 56), (0, 0, 0, 0))
ImageDraw.Draw(t_top).text((10, 4), "BELIN COURT", font=f_belin, fill=(28, 28, 32, 255))
img_c.paste(t_top.rotate(180), (350, 382), t_top.rotate(180))
# Center-court Black & Gold Purdue Motion-P logo
p_c = Image.new("RGBA", (420, 300), (0, 0, 0, 0))
dp = ImageDraw.Draw(p_c)
dp.polygon([(60, 40), (340, 40), (370, 90), (350, 185), (300, 220), (165, 220), (145, 275), (45, 275), (85, 115), (45, 115)], fill=(20, 20, 24, 255))
dp.polygon([(78, 56), (326, 56), (350, 94), (334, 172), (292, 202), (150, 202), (132, 258), (66, 258), (105, 98), (64, 98)], fill=(208, 178, 112, 255))
dp.polygon([(170, 96), (275, 96), (264, 154), (158, 154)], fill=(20, 20, 24, 255))
p_c_rot = p_c.rotate(90, expand=True)
img_c.paste(p_c_rot, (512 - p_c_rot.width // 2, 1024 - p_c_rot.height // 2), p_c_rot)
img_c.save(OUT / "BRES_Belin_Court.png")

# 11. 2F Drew Brees #15 Heritage Wall Mural (1400x640, TV-framed layout so ZERO words are covered by the centered 65" TV!)
img_m = Image.new("RGBA", (1400, 640), (22, 23, 26, 255))
dm = ImageDraw.Draw(img_m)
# Subtle monochrome stadium lighting wash
for x in range(0, 1400, 20):
    v = int(24 + 26 * math.sin(x / 1400.0 * math.pi))
    dm.rectangle((x, 0, x + 20, 640), fill=(v, v, v + 2, 255))
for cx, cy, r in [(140, 110, 62), (1260, 110, 68)]:
    dm.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(68, 68, 72, 255))
# Top header banner cleanly ABOVE the mounted 65" TV (TV spans x=574..826, y=108..354)
dm.text((370, 22), "DREW BREES  #15  •  BOILERMAKER LEGACY", font=load_font(40, bold=True), fill=(218, 188, 118, 255))
dm.line([(60, 82), (1340, 82)], fill=(214, 184, 114, 255), width=3)
# Left panel (x=55..540): Purdue #15 quarterback silhouette + Purdue career honors!
dm.ellipse((110, 112, 206, 212), fill=(210, 210, 214, 255), outline=(40, 40, 44, 255), width=4)
dm.polygon([(68, 224), (248, 224), (268, 415), (225, 620), (92, 620), (50, 415)], fill=(54, 54, 58, 255), outline=(218, 188, 118, 255))
dm.text((108, 268), "15", font=load_font(96, bold=True), fill=(244, 242, 234, 255))
f_col_h = load_font(26, bold=True)
f_col_s = load_font(20, bold=False)
for idx_l, (t1, t2) in enumerate([
    ("BIG TEN CHAMPION", "2001 Rose Bowl Quarterback"),
    ("ACADEMIC ALL-AMERICAN", "Big Ten Medal of Honor"),
    ("MAXWELL AWARD WINNER", "2x Davey O'Brien Finalist"),
]):
    yy = 132 + idx_l * 118
    dm.text((274, yy), t1, font=f_col_h, fill=(218, 188, 118, 255))
    dm.text((274, yy + 36), t2, font=f_col_s, fill=(235, 234, 230, 255))
# Center recessed gold accent frame around TV mounting zone (x=558..842)
dm.rectangle((558, 102, 842, 376), fill=(18, 19, 22, 255), outline=(145, 122, 74, 255), width=2)
dm.text((575, 402), "CHAMPIONS  •  SCHOLARS  •  CITIZENS", font=load_font(15, bold=True), fill=(214, 184, 114, 255))
# Right panel (x=868..1355): NFL & Purdue Athletics Hall of Fame honors!
for idx_r, (t1, t2) in enumerate([
    ("SUPER BOWL XLIV MVP", "World Champion Quarterback"),
    ("WALTER PAYTON AWARD", "NFL Man of the Year"),
    ("PURDUE HALL OF FAME", "Brees Academic Center Benefactor"),
]):
    yy = 132 + idx_r * 118
    dm.text((878, yy), t1, font=f_col_h, fill=(218, 188, 118, 255))
    dm.text((878, yy + 36), t2, font=f_col_s, fill=(235, 234, 230, 255))
dm.line([(60, 565), (1340, 565)], fill=(145, 122, 74, 255), width=2)
dm.text((430, 582), "DREW AND BRITTANY BREES STUDENT-ATHLETE ACADEMIC CENTER", font=load_font(18, bold=True), fill=(205, 182, 124, 255))
img_m.save(OUT / "BRES_Drew_Brees_Mural.png")

# 12. Purdue BoilerCast 75" Classroom / Lounge Display (1024x512 matching S10A!)
img_tv = Image.new("RGBA", (1024, 512), (16, 22, 34, 255))
dtv = ImageDraw.Draw(img_tv)
dtv.rectangle((0, 0, 1024, 62), fill=(28, 30, 36, 255))
dtv.rectangle((0, 62, 1024, 68), fill=(207, 185, 145, 255))
dtv.text((34, 14), "PURDUE UNIVERSITY  |  BREES ACADEMIC PERFORMANCE CENTER", font=load_font(26, bold=True), fill=(214, 184, 114, 255))
dtv.text((310, 150), "PURDUE", font=load_font(104, bold=True), fill=(214, 184, 114, 255))
dtv.text((285, 280), "BOILERCAST  •  BRES 1F", font=load_font(40, bold=True), fill=(235, 238, 244, 255))
dtv.text((315, 355), "CHAMPIONS  •  SCHOLARS  •  CITIZENS", font=load_font(24, bold=False), fill=(176, 184, 198, 255))
img_tv.save(OUT / "BRES_Boilercast_TV.png")

# 13. Holloway Gymnasium NCAA Tournament Banners Strip (1024x256 matching S11!)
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

# 14. ITaP / Study Workstation Monitor Screen (512x256 matching S09B!)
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

# 15. 2F Lounge Round Mahogany Coffee Table w/ Inlaid Purdue Motion-P (512x512 matching S10B!)
img_mt = Image.new("RGBA", (512, 512), (82, 42, 26, 255))
mt_np = np.array(img_mt, dtype=np.float32) / 255.0
# Subtle warm mahogany wood grain
yy_m = np.linspace(0, 14.0, 512)[:, None]
grain_m = 0.03 * np.sin(yy_m * 3.1) + rng.normal(0.0, 0.012, (512, 512))
mt_np[..., 0] = np.clip(mt_np[..., 0] + grain_m, 0.15, 0.50)
mt_np[..., 1] = np.clip(mt_np[..., 1] + grain_m * 0.6, 0.08, 0.30)
mt_np[..., 2] = np.clip(mt_np[..., 2] + grain_m * 0.4, 0.04, 0.20)
img_mt = Image.fromarray((mt_np * 255).astype(np.uint8), "RGBA")
dmt = ImageDraw.Draw(img_mt)
dmt.ellipse((14, 14, 498, 498), outline=(196, 162, 96, 255), width=6)
# Inlaid gold/black Motion-P in center
dmt.polygon([(140, 165), (365, 165), (390, 205), (374, 280), (332, 308), (225, 308), (208, 355), (128, 355), (160, 224), (128, 224)], fill=(20, 20, 24, 255), outline=(214, 184, 114, 255))
dmt.polygon([(156, 178), (352, 178), (372, 210), (358, 268), (324, 294), (212, 294), (196, 340), (146, 340), (176, 210), (144, 210)], fill=(214, 184, 114, 255))
dmt.polygon([(230, 210), (312, 210), (304, 256), (220, 256)], fill=(20, 20, 24, 255))
img_mt.save(OUT / "BRES_MotionP_Table.png")

# 16-17. Photorealistic Layered 3-Lobed Climbing Boston Ivy Leaf Foliage Texture + Bump (1024x1024!)
IW, IH = 1024, 1024
ivy_img = Image.new("RGBA", (IW, IH), (20, 34, 15, 255))  # deep dark leaf-cavity shadow backdrop
ivy_bmp = Image.new("RGBA", (IW, IH), (45, 45, 45, 255))
di = ImageDraw.Draw(ivy_img)
dib = ImageDraw.Draw(ivy_bmp)
# Draw 2,600 overlapping glossy 3-lobed Boston Ivy leaves (dark -> mid -> bright sunlit olive-emerald layers)
leaf_layers = [
    (950, (28, 52, 20), (42, 72, 28), 95, 130, 18, 28),
    (950, (44, 82, 28), (68, 112, 38), 145, 195, 15, 24),
    (700, (72, 118, 40), (108, 152, 54), 205, 250, 12, 20),
]
for n_lf, c_lo, c_hi, b_lo, b_hi, r_lo, r_hi in leaf_layers:
    for _ in range(n_lf):
        cx = int(rng.integers(0, IW))
        cy = int(rng.integers(0, IH))
        r = float(rng.uniform(r_lo, r_hi))
        ang = float(rng.uniform(0, 2.0 * math.pi))
        t_c = float(rng.random())
        col = (
            int(c_lo[0] + t_c * (c_hi[0] - c_lo[0]) + rng.integers(-8, 9)),
            int(c_lo[1] + t_c * (c_hi[1] - c_lo[1]) + rng.integers(-10, 11)),
            int(c_lo[2] + t_c * (c_hi[2] - c_lo[2]) + rng.integers(-6, 7)),
            255,
        )
        col = tuple(max(8, min(220, v)) for v in col[:3]) + (255,)
        bv = int(rng.integers(b_lo, b_hi))
        bcol = (bv, bv, bv, 255)
        # 3-lobed Parthenocissus tricuspidata (Boston Ivy) leaf silhouette!
        pts = []
        for lobe_a, rad_mul in [(-0.75, 0.85), (-0.35, 0.55), (0.0, 1.15), (0.35, 0.55), (0.75, 0.85), (1.45, 0.52), (3.14, 0.42), (-1.45, 0.52)]:
            aa = ang + lobe_a
            pts.append((cx + math.cos(aa) * r * rad_mul, cy + math.sin(aa) * r * rad_mul))
        # Wrap tile cleanly across edges for seamless repeating!
        for ox in (-IW, 0, IW):
            for oy in (-IH, 0, IH):
                if -40 <= cx + ox <= IW + 40 and -40 <= cy + oy <= IH + 40:
                    sh = [(px + ox, py + oy) for (px, py) in pts]
                    di.polygon(sh, fill=col, outline=(max(8, col[0] - 18), max(12, col[1] - 24), max(6, col[2] - 12), 255))
                    dib.polygon(sh, fill=bcol, outline=(max(20, bv - 45),) * 3 + (255,))
                    # Subtle leaf midrib vein
                    di.line([(cx + ox, cy + oy), (cx + ox + math.cos(ang) * r * 0.9, cy + oy + math.sin(ang) * r * 0.9)],
                            fill=(min(235, col[0] + 24), min(240, col[1] + 28), min(180, col[2] + 16), 255), width=1)
ivy_img.save(OUT / "BRES_Boston_Ivy_Leaves.png")
ivy_bmp.save(OUT / "BRES_Boston_Ivy_Bump.png")

# 18. Crisp Authentic 50-Star, 13-Stripe US Flag for Holloway Gymnasium NE Wall (1024x540 matching S11!)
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

# 19. Dedicated Holloway Gymnasium Volleyball Digital LED Scoreboard & Gondola Display (1024x512 matching S11!)
img_sb = Image.new("RGBA", (1024, 512), (14, 15, 18, 255))
dsb = ImageDraw.Draw(img_sb)
dsb.rectangle((0, 0, 1024, 72), fill=(24, 25, 30, 255))
dsb.rectangle((0, 72, 1024, 80), fill=(214, 184, 114, 255))
dsb.text((140, 18), "HOLLOWAY GYMNASIUM  •  BELIN COURT", font=load_font(34, bold=True), fill=(218, 188, 118, 255))
# Score panels: PURDUE 25 | SET 3 | GUEST 18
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

print(f"[OK] Generated {len(list(OUT.glob('*.png')))} BRES RGBA textures in {OUT}")
