import os
from PIL import Image, ImageDraw, ImageFont
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building"
RV = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\american_railway_building\second_pass\review_r01"
S05 = os.path.join(C, "sources", "spoint_02_8ec4b1_ef4e9508884c44678387f12200a29f47~mv2.jpg")
R05 = os.path.join(C, "review_r01", "renders", "match_s05.png")
try:
    F = ImageFont.truetype("arial.ttf", 20)
except Exception:
    F = ImageFont.load_default()
ph = Image.open(S05).convert("RGB"); rd = Image.open(R05).convert("RGB")
rows = []
for box, txt, k in (((1330, 80, 1530, 210), "corner B block (SE face)", 4), ((640, 690, 920, 1010), "SE storefront door", 3)):
    a = ph.crop(box); b = rd.crop(box)
    a = a.resize((a.width * k, a.height * k), Image.LANCZOS); b = b.resize((b.width * k, b.height * k), Image.LANCZOS)
    # pixel grid every 20 source px for measuring
    for im in (a, b):
        d = ImageDraw.Draw(im)
        for x in range(0, box[2] - box[0] + 1, 20):
            d.line([(x * k, 0), (x * k, 8)], fill=(255, 255, 0), width=2)
        for y in range(0, box[3] - box[1] + 1, 20):
            d.line([(0, y * k), (8, y * k)], fill=(255, 255, 0), width=2)
    W = a.width * 2 + 10; H = a.height + 30
    out = Image.new("RGB", (W, H), (255, 255, 255)); out.paste(a, (0, 30)); out.paste(b, (a.width + 10, 30))
    d = ImageDraw.Draw(out)
    d.text((4, 4), "REF S05 %s  box %s  x%d (ticks = 20 src px)" % (txt, box, k), fill=(0, 0, 0), font=F)
    d.text((a.width + 14, 4), "MODEL match_s05 same box", fill=(0, 0, 0), font=F)
    rows.append(out)
W = max(r.width for r in rows); H = sum(r.height for r in rows) + 10
sheet = Image.new("RGB", (W, H), (255, 255, 255)); y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height + 10
if sheet.width > 2000:
    sheet = sheet.resize((2000, int(sheet.height * 2000 / sheet.width)), Image.LANCZOS)
p = os.path.join(RV, "cmp_zoom_s05_cornerblock_door.jpg"); sheet.save(p, quality=85, optimize=True)
print(p, os.path.getsize(p), sheet.size)
