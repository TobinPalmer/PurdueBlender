"""zoom_refs.py - PSYC second pass: 3x LANCZOS + autocontrast zooms of the small department photos
(cache only, for close reading; nothing here is committed). Usage: python zoom_refs.py"""
from pathlib import Path

from PIL import Image, ImageOps

C = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
F7 = C / "research" / "fetch7"
W4 = C / "research" / "fetch4" / "wayback"
OUT = C / "work" / "zoom"
OUT.mkdir(parents=True, exist_ok=True)
items = [
    (F7 / "k7_001.jpg", "k7_001_building1_2002", None, 3),
    (F7 / "k7_002.jpg", "k7_002_building2_2001", None, 3),
    (F7 / "s7_001.gif", "s7_001_sla_quicktake_1995", None, 4),
    (F7 / "k7_006.jpg", "k7_006_clinical_buildfr_2003", None, 5),
    (F7 / "k7_005.jpg", "k7_005_psychnet_cartoon_1997", (0, 0, 240, 135), 4),
    (W4 / "w001.gif", "w001_psychmap_1999", (6, 48, 224, 198), 5),
]
for p, name, crop, s in items:
    try:
        im = Image.open(p).convert("RGB")
    except Exception as e:
        print("ERR", p, e)
        continue
    if crop:
        im = im.crop(crop)
    big = im.resize((im.width * s, im.height * s), Image.LANCZOS)
    big = ImageOps.autocontrast(big, cutoff=0.5)
    fp = OUT / f"{name}_x{s}.jpg"
    big.save(fp, quality=90)
    print(fp.name, im.size, big.size)
