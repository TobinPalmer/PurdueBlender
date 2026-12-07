"""Downscale the research snapshots that may be kept into audit/<id>/second_pass/sources/.

Plain Python (PIL). Full-size originals stay in the cache folder.
Usage: python make_sources.py
"""
import json
import os
import sys

from PIL import Image

BID = "massing_union_club_hotel_0d22460"
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
CACHE = os.path.join(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache", BID)
OUT = os.path.join(WC, "audit", BID, "second_pass", "sources")
os.makedirs(OUT, exist_ok=True)

JOBS = [
    (r"web\shiel_union-club-hotel-at-purdue-ext.jpg", "shiel_ext_2024.jpg", 2048),
    (r"web\shiel_union-club-hotel-at-purdue-ext-2.jpg", "shiel_ext2_2024.jpg", 2048),
    (r"refs\DD33_2400.jpg", "commons_DD33_2012_porte_cochere_east.jpg", 2048),
    (r"tmp\aerial_z20_full_ann.jpg", "esri_z20_aerial_ring_annotated.jpg", 2048),
    (r"tmp\aerial_z20_full_clean.jpg", "esri_z20_aerial_clean.jpg", 2048),
    (r"tmp\lidar_dsm.png", "lidar2018_dsm_heights.jpg", 2048),
    (r"tmp\plan_L02_t0.jpg", "bot2019_plan_L02_tile0_northup.jpg", 2048),
    (r"tmp\plan_L02_t1.jpg", "bot2019_plan_L02_tile1_northup.jpg", 2048),
    (r"tmp\plan_L02_t2.jpg", "bot2019_plan_L02_tile2_northup.jpg", 2048),
    (r"tmp\strips_L02_v.jpg", "bot2019_plan_L02_wall_strips_v.jpg", 2048),
]

res = []
for src, dst, edge in JOBS:
    p = os.path.join(CACHE, src)
    if not os.path.exists(p):
        res.append({"src": src, "missing": True})
        continue
    im = Image.open(p).convert("RGB")
    w, h = im.size
    s = min(1.0, edge / max(w, h))
    if s < 1.0:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    op = os.path.join(OUT, dst)
    im.save(op, "JPEG", quality=88, optimize=True)
    res.append({"src": src, "dst": dst, "orig_px": [w, h], "px": list(im.size), "bytes": os.path.getsize(op)})

# Oblique crops -> one contact sheet (labelled)
from PIL import ImageDraw
obl = [f for f in sorted(os.listdir(os.path.join(CACHE, "tmp"))) if f.startswith("obl_")]
if obl:
    ims = [Image.open(os.path.join(CACHE, "tmp", f)).convert("RGB") for f in obl]
    th = 360
    ims = [im.resize((round(im.width * th / im.height), th)) for im in ims]
    cols = 3
    rows = (len(ims) + cols - 1) // cols
    cw = max(im.width for im in ims)
    sheet = Image.new("RGB", (cw * cols, (th + 24) * rows), "white")
    d = ImageDraw.Draw(sheet)
    for k, (f, im) in enumerate(zip(obl, ims)):
        x, y = (k % cols) * cw, (k // cols) * (th + 24)
        sheet.paste(im, (x, y + 24))
        d.text((x + 4, y + 4), f, fill="black")
    if sheet.width > 2048:
        sc = 2048 / sheet.width
        sheet = sheet.resize((2048, round(sheet.height * sc)), Image.LANCZOS)
    op = os.path.join(OUT, "esri_z20_face_crops_sheet.jpg")
    sheet.save(op, "JPEG", quality=88, optimize=True)
    res.append({"dst": "esri_z20_face_crops_sheet.jpg", "from": obl, "bytes": os.path.getsize(op)})

meta = {}
mp = os.path.join(CACHE, "refs", "meta.json")
if os.path.exists(mp):
    try:
        m = json.load(open(mp, encoding="utf-8"))
        items = m if isinstance(m, list) else list(m.values()) if isinstance(m, dict) else []
        for it in items:
            s = json.dumps(it)
            if "DD_33" in s or "DD33" in s:
                meta = it
                break
    except Exception as e:  # noqa
        meta = {"error": str(e)}
print(json.dumps(res, indent=1))
print("DD33 meta:", json.dumps(meta)[:1500])
