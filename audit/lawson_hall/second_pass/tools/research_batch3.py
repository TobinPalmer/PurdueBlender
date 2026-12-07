"""lawson_hall research batch 3 (plain Python): detail crops for the facade schedule.

python audit/lawson_hall/second_pass/tools/research_batch3.py
Writes zoom crops to cache/lawson_hall/refs/zoom/ (not committed).
"""
from pathlib import Path
from PIL import Image

CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lawson_hall")
WEB = CACHE / "refs" / "web"
PD = CACHE / "refs" / "pdf"
OUT = CACHE / "refs" / "zoom"
OUT.mkdir(parents=True, exist_ok=True)

ext = Image.open(WEB / "www.purdue.edu_uns_images_+2006_lawson-ext.jpg").convert("RGB")
fl = Image.open(WEB / "live.staticflickr.com_65535_49472634441_260360f350_b.jpg").convert("RGB")
print("ext", ext.size, "flickr", fl.size)


def crop_rel(im, box_on_w, w_ref, z, name, maxe=1600):
    s = im.width / float(w_ref)
    x0, y0, x1, y1 = box_on_w
    c = im.crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)))
    c = c.resize((int(c.width * z), int(c.height * z)), Image.LANCZOS)
    if max(c.size) > maxe:
        r = maxe / max(c.size)
        c = c.resize((int(c.width * r), int(c.height * r)), Image.LANCZOS)
    p = OUT / name
    c.save(p, quality=90)
    print("saved", p.name, c.size)


# boxes are given on the 1400-px (ext) / 1024-px (flickr) views that were inspected
crop_rel(ext, (1270, 380, 1400, 800), 1400, 3.0, "ext_east_face_far_right.jpg")
crop_rel(ext, (0, 380, 330, 800), 1400, 2.0, "ext_south_face_left.jpg")
crop_rel(ext, (300, 560, 1060, 880), 1400, 1.6, "ext_storefront_steps.jpg")
crop_rel(fl, (820, 350, 1000, 545), 1024, 4.0, "flickr_east_face.jpg")
crop_rel(fl, (600, 300, 850, 545), 1024, 3.0, "flickr_se_block_commons.jpg")
crop_rel(fl, (190, 290, 450, 550), 1024, 3.0, "flickr_south_face.jpg")

for lvl, box in ((1, (360, 1020, 920, 1420)), (2, (330, 1030, 880, 1480)), (3, (330, 1030, 880, 1480))):
    p = PD / f"plan_L{lvl}_full.png"
    if p.exists():
        im = Image.open(p).convert("L")
        print("plan", lvl, im.size)
        c = im.crop(box)
        c = c.resize((int(c.width * 1.8), int(c.height * 1.8)), Image.LANCZOS)
        c.convert("RGB").save(OUT / f"plan_L{lvl}_south_end_zoom.jpg", quality=90)
        print("saved plan zoom", lvl, c.size)
