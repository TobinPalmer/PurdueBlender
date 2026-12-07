# Build reviewer comparison sheets (reference | render [| edge overlay]) as JPEG <= 2 MB.
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building"
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
RV = os.path.join(WC, "audit", "american_railway_building", "second_pass", "review_r01")
R = os.path.join(C, "review_r01", "renders"); S = os.path.join(C, "sources")
os.makedirs(RV, exist_ok=True)
try:
    FONT = ImageFont.truetype("arial.ttf", 22)
except Exception:
    FONT = ImageFont.load_default()
REF = {"s03": os.path.join(S, "emerg_Rail-Building-1.jpg"),
       "s05": os.path.join(S, "spoint_02_8ec4b1_ef4e9508884c44678387f12200a29f47~mv2.jpg"),
       "p104": os.path.join(S, "study_idx104_img1_660x758.jpeg"),
       "s01": os.path.join(WC, "audit", "american_railway", "purdue_rail_history_1926.jpg")}
out_sizes = {}

def ld(p):
    return Image.open(p).convert("RGB")

def label(im, txt):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, min(im.width, 12 * len(txt) + 16), 30], fill=(0, 0, 0)); d.text((6, 3), txt, fill=(255, 255, 0), font=FONT)
    return im

def fit_h(im, h):
    return im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS)

def edges(im):
    a = np.asarray(im.convert("L"), dtype=np.float32)
    gx = np.zeros_like(a); gy = np.zeros_like(a)
    gx[:, 1:-1] = a[:, 2:] - a[:, :-2]; gy[1:-1, :] = a[2:, :] - a[:-2, :]
    g = np.hypot(gx, gy); t = np.percentile(g, 91)
    m = g > max(t, 12)
    m2 = m | np.roll(m, 1, 0) | np.roll(m, 1, 1)
    return m2

def overlay(photo, render):
    p = np.asarray(photo.resize(render.size, Image.LANCZOS), dtype=np.float32) * 0.65
    m = edges(render)
    p[m] = [0, 255, 255]
    return Image.fromarray(p.astype(np.uint8))

def save(im, name, maxw=3000):
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    p = os.path.join(RV, name); q = 88
    while True:
        im.save(p, quality=q, optimize=True)
        if os.path.getsize(p) <= 2_000_000 or q < 40:
            break
        q -= 8
    out_sizes[name] = os.path.getsize(p)

def row(ims, h, gap=8):
    ims = [fit_h(i, h) for i in ims]
    W = sum(i.width for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGB", (W, h), (255, 255, 255)); x = 0
    for i in ims:
        out.paste(i, (x, 0)); x += i.width + gap
    return out

def col(rows, gap=10):
    W = max(r.width for r in rows); H = sum(r.height for r in rows) + gap * (len(rows) - 1)
    out = Image.new("RGB", (W, H), (255, 255, 255)); y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height + gap
    return out

# matched full-frame sheets
for key, rn, h in (("s03", "match_s03", 640), ("s05", "match_s05", 520), ("p104", "match_p104", 760)):
    ph = ld(REF[key]); rd = ld(os.path.join(R, rn + ".png"))
    ov = overlay(ph, rd)
    sheet = row([label(ph.copy(), "REFERENCE " + key.upper()), label(rd.copy(), "MODEL r01 " + rn), label(ov, "render edges (cyan) on reference")], h)
    save(sheet, "cmp_%s.jpg" % key)
ph = ld(REF["s01"]).resize((283 * 3, 214 * 3), Image.LANCZOS)
save(row([label(ph, "REFERENCE S01 1926 (x3)"), label(ld(os.path.join(R, "obl_S_cornerC.png")), "MODEL obl_S_cornerC (closest to S01)"), label(ld(os.path.join(R, "approx_s01_1926.png")), "MODEL SE frontal persp")], 640), "cmp_s01_1926.jpg")

# identical-pixel detail crops (renders are at the photos' native resolution)
DET = [("s03", "match_s03", (180, 60, 760, 330), "SW frieze/tablet/date block"),
       ("s03", "match_s03", (180, 500, 760, 900), "SW ground floor/entrance"),
       ("s03", "match_s03", (760, 150, 1250, 760), "SE face from S03"),
       ("s05", "match_s05", (1150, 60, 1800, 420), "SE/NE corner B frieze"),
       ("s05", "match_s05", (1400, 100, 1820, 1000), "NE face + yard fence"),
       ("s05", "match_s05", (330, 120, 1100, 1000), "SE centre bays + storefront door"),
       ("p104", "match_p104", (40, 120, 200, 700), "NW face oblique (pre-2015)"),
       ("p104", "match_p104", (150, 90, 660, 330), "SW upper (pre-2015)")]
rows_a, rows_b = [], []
for k, (key, rn, box, txt) in enumerate(DET):
    ph = ld(REF[key]).crop(box); rd = ld(os.path.join(R, rn + ".png")).crop(box)
    r = row([label(ph, "REF %s %s" % (key.upper(), txt)), label(rd, "MODEL %s" % txt)], 520 if box[3] - box[1] < 500 else 700)
    (rows_a if k < 4 else rows_b).append(r)
save(col(rows_a), "cmp_details_a.jpg", maxw=2400)
save(col(rows_b), "cmp_details_b.jpg", maxw=2400)

def grid(names, h, ncol, title_prefix=""):
    rows = []
    for i in range(0, len(names), ncol):
        ims = [label(ld(os.path.join(R, n + ".png")), title_prefix + n) for n in names[i:i + ncol] if os.path.exists(os.path.join(R, n + ".png"))]
        if ims:
            rows.append(row(ims, h))
    return col(rows)

save(grid(["elev_SE", "elev_NW", "elev_SW", "elev_NE"], 560, 2), "views_elevations.jpg")
save(grid(["obl_S_cornerC", "obl_E_cornerB", "obl_N_cornerA", "obl_W_cornerD", "roof"], 520, 2), "views_obliques_roof.jpg")
save(grid(["close_sw_upper", "close_sw_entrance", "close_se_corner_frieze", "close_se_door", "close_ne_face", "close_nw_alley", "close_cornice_cornerC"], 480, 2), "views_closeups.jpg")
save(grid(["glaze_se_ground", "glaze_nw_upper", "glaze_sw_arch"], 480, 3), "views_glazing.jpg")
save(grid(["cut_long", "cut_cross", "plan_ground", "plan_upper"], 520, 2), "views_cutaways.jpg")
json.dump(out_sizes, open(os.path.join(C, "review_r01", "sheet_sizes.json"), "w"), indent=1)
print(json.dumps(out_sizes, indent=1))
