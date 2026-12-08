"""Generate 3 crisp, self-contained graphic RGBA PNGs for Phi Mu (201 Waldron St)
to be packed inside modular/buildings/massing_house_301836574_fff1661.blend:
  1. phimu_quatrefoil_badge.png  - Illuminated brushed-gold & black Barbed Phi Mu Quatrefoil Badge
  2. phimu_monument_plaque.png   - Carved Indiana limestone 'PHI MU / Founded 1929' corner plaque
  3. phimu_composite_wall.png    - Framed Phi Mu Delta Epsilon Chapter composite portrait wall
"""
import os, math
from PIL import Image, ImageDraw, ImageFont

out_dir = "audit/massing_house_301836574_fff1661/second_pass/textures"
os.makedirs(out_dir, exist_ok=True)

def load_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

# ---------------------------------------------------------------------------
# 1. Brushed-Gold & Black Barbed Phi Mu Quatrefoil Badge (1024x1024)
# ---------------------------------------------------------------------------
def make_quatrefoil():
    S = 1024
    # Transparent background so exterior brick wall badge has a crisp barbed-quatrefoil silhouette!
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx, cy = S // 2, S // 2

    # Draw outer brushed-gold barbed quatrefoil (4 diagonal barbs + 4 cardinal lobes)
    # 4 corner barbs (rotated square / diamond points)
    barb_r = 415
    barbs = []
    for k in range(4):
        ang = math.radians(45 + k * 90)
        barbs.append((cx + barb_r * math.cos(ang), cy + barb_r * math.sin(ang)))
        ang_mid = math.radians(90 + k * 90)
        barbs.append((cx + 210 * math.cos(ang_mid), cy + 210 * math.sin(ang_mid)))
    dr.polygon(barbs, fill=(214, 174, 78, 255), outline=(245, 215, 130, 255))

    # 4 outer gold lobes (N, E, S, W)
    lobe_off = 195
    lobe_r = 228
    for dx, dy in [(0, -lobe_off), (lobe_off, 0), (0, lobe_off), (-lobe_off, 0)]:
        dr.ellipse([cx+dx-lobe_r, cy+dy-lobe_r, cx+dx+lobe_r, cy+dy+lobe_r],
                   fill=(226, 188, 92, 255), outline=(250, 224, 145, 255), width=8)
    # Center fill
    dr.ellipse([cx-240, cy-240, cx+240, cy+240], fill=(226, 188, 92, 255))

    # Inner recessed black enamel quatrefoil shield
    in_r = 172
    for dx, dy in [(0, -172), (172, 0), (0, 172), (-172, 0)]:
        dr.ellipse([cx+dx-in_r, cy+dy-in_r, cx+dx+in_r, cy+dy+in_r], fill=(20, 18, 22, 255))
    dr.ellipse([cx-190, cy-190, cx+190, cy+190], fill=(20, 18, 22, 255))

    # Gold inner filigree border rings
    for dx, dy in [(0, -172), (172, 0), (0, 172), (-172, 0)]:
        dr.ellipse([cx+dx-in_r+14, cy+dy-in_r+14, cx+dx+in_r-14, cy+dy+in_r-14],
                   outline=(212, 172, 76, 255), width=6)

    # Top lobe: 3 gold 5-pointed stars
    def draw_star(sx, sy, r_out, r_in, col):
        pts = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            r = r_out if i % 2 == 0 else r_in
            pts.append((sx + r * math.cos(a), sy + r * math.sin(a)))
        dr.polygon(pts, fill=col)

    draw_star(cx, cy - 235, 34, 14, (242, 206, 110, 255))
    draw_star(cx - 72, cy - 195, 26, 11, (242, 206, 110, 255))
    draw_star(cx + 72, cy - 195, 26, 11, (242, 206, 110, 255))

    # Center rose-gold heart & bond accent above Φ M
    dr.ellipse([cx - 34, cy - 118, cx + 4, cy - 80], fill=(228, 128, 152, 255))
    dr.ellipse([cx - 4, cy - 118, cx + 34, cy - 80], fill=(228, 128, 152, 255))
    dr.polygon([(cx - 32, cy - 92), (cx + 32, cy - 92), (cx, cy - 52)], fill=(228, 128, 152, 255))

    # Crisp gold Greek letters Φ M in center band
    f_big = load_font(196, bold=True)
    txt = "Φ M"
    bbox = dr.textbbox((0, 0), txt, font=f_big)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    dr.text((cx - tw // 2, cy - 28), txt, fill=(246, 214, 122, 255), font=f_big)

    # Bottom lobe: 1852 • 1929 gold scroll centered cleanly inside bottom black lobe
    f_sm = load_font(38, bold=True)
    stxt = "1852 • 1929"
    sb = dr.textbbox((0, 0), stxt, font=f_sm)
    dr.text((cx - (sb[2]-sb[0])//2, cy + 218), stxt, fill=(238, 202, 112, 255), font=f_sm)

    im.save(os.path.join(out_dir, "phimu_quatrefoil_badge.png"))
    print("Saved phimu_quatrefoil_badge.png")

# ---------------------------------------------------------------------------
# 2. Carved Limestone Corner Monument Plaque: 'PHI MU / Founded 1929' (1024x512)
# ---------------------------------------------------------------------------
def make_monument_plaque():
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (194, 186, 170, 255))
    dr = ImageDraw.Draw(im)
    # Subtle stone bevel border
    dr.rectangle([18, 18, W-18, H-18], outline=(140, 132, 118, 255), width=8)
    dr.rectangle([32, 32, W-32, H-32], outline=(218, 212, 198, 255), width=4)

    f_title = load_font(152, bold=True)
    f_sub   = load_font(68, bold=False)
    t1 = "PHI MU"
    b1 = dr.textbbox((0, 0), t1, font=f_title)
    dr.text(((W - (b1[2]-b1[0]))//2 + 3, 98), t1, fill=(220, 214, 200, 255), font=f_title)
    dr.text(((W - (b1[2]-b1[0]))//2, 95), t1, fill=(58, 52, 46, 255), font=f_title)

    # Thin carved divider rule
    dr.rectangle([210, 285, W-210, 293], fill=(108, 98, 86, 255))

    t2 = "Founded 1929"
    b2 = dr.textbbox((0, 0), t2, font=f_sub)
    dr.text(((W - (b2[2]-b2[0]))//2 + 2, 328), t2, fill=(220, 214, 200, 255), font=f_sub)
    dr.text(((W - (b2[2]-b2[0]))//2, 326), t2, fill=(72, 64, 56, 255), font=f_sub)

    im.save(os.path.join(out_dir, "phimu_monument_plaque.png"))
    print("Saved phimu_monument_plaque.png")

# ---------------------------------------------------------------------------
# 3. Framed Chapter Composite Portrait Wall (1024x768)
# ---------------------------------------------------------------------------
def make_composite():
    W, H = 1024, 768
    im = Image.new("RGBA", (W, H), (244, 236, 232, 255))
    dr = ImageDraw.Draw(im)
    # Rose & gold inner mat border
    dr.rectangle([16, 16, W-16, H-16], outline=(188, 108, 128, 255), width=12)
    dr.rectangle([32, 32, W-32, H-32], outline=(196, 162, 82, 255), width=4)

    f_hdr = load_font(56, bold=True)
    f_sub = load_font(30, bold=False)
    t1 = "PHI MU  •  DELTA EPSILON"
    b1 = dr.textbbox((0, 0), t1, font=f_hdr)
    dr.text(((W - (b1[2]-b1[0]))//2, 56), t1, fill=(92, 42, 58, 255), font=f_hdr)
    t2 = "PURDUE UNIVERSITY  —  201 WALDRON STREET"
    b2 = dr.textbbox((0, 0), t2, font=f_sub)
    dr.text(((W - (b2[2]-b2[0]))//2, 128), t2, fill=(138, 92, 104, 255), font=f_sub)

    # Grid of portrait ovals (6 rows x 10 cols = 60 chapter members)
    pal = [(216, 174, 152), (194, 150, 130), (228, 188, 168), (172, 130, 110)]
    hair = [(68, 46, 32), (148, 114, 68), (44, 34, 28), (124, 72, 44)]
    for r in range(5):
        for c in range(10):
            px = 102 + c * 91
            py = 218 + r * 102
            # Portrait frame
            dr.ellipse([px-28, py-36, px+28, py+36], fill=(226, 212, 216, 255), outline=(186, 154, 88, 255), width=3)
            # Stylized shoulders (blush rose/cream) & head silhouette
            s_col = (212, 138, 158, 255) if (r + c) % 2 == 0 else (238, 228, 224, 255)
            dr.ellipse([px-20, py+8, px+20, py+34], fill=s_col)
            h_col = hair[(r*3 + c*5) % len(hair)]
            dr.ellipse([px-15, py-25, px+15, py+4], fill=h_col)
            f_col = pal[(r + c*2) % len(pal)]
            dr.ellipse([px-11, py-20, px+11, py+4], fill=f_col)
            # Tiny nameplate bar
            dr.rectangle([px-22, py+40, px+22, py+45], fill=(118, 96, 88, 255))

    im.save(os.path.join(out_dir, "phimu_composite_wall.png"))
    print("Saved phimu_composite_wall.png")

make_quatrefoil()
make_monument_plaque()
make_composite()
