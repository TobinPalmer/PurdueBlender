"""Pull a few neighbour-dossier images (read-only, via `git show origin/master:<path>`) into the
cache, plus upright/contrast-normalised copies of the two 2014 Commons photos, and build
captioned contact sheets for viewing.  Nothing is written into the working copy.

Usage: python neighbour_refs.py
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research")
ND = CACHE / "neighbours"
ND.mkdir(parents=True, exist_ok=True)

PATHS = [
    "research/second_pass/buildings/peirce_hall/sources/purdue_events_facade_2022.jpg",
    "research/second_pass/buildings/stanley_coulter_hall/sources/garden_northward_2004.jpg",
    "research/second_pass/buildings/stanley_coulter_hall/sources/garden_northwest_2004.jpg",
    "research/second_pass/buildings/stanley_coulter_hall/sources/garden_westward_2004.jpg",
    "research/second_pass/buildings/stanley_coulter_hall/sources/garden_southward_2004.jpg",
    "research/second_pass/buildings/stanley_coulter_hall/sources/purdue_archive_exterior.jpg",
    "research/second_pass/buildings/stanley_coulter_hall/sources/purdue_english_front.jpg",
    "research/second_pass/buildings/bell_tower/sources/purdue_elevated_ese.webp",
    "research/second_pass/buildings/bell_tower/sources/purdue_snow_mall.webp",
    "research/second_pass/buildings/bell_tower/sources/purdue_moon_context.webp",
    "research/second_pass/buildings/bell_tower/sources/purdue_cover.webp",
    "research/second_pass/buildings/bell_tower/sources/commons_2024.jpg",
    "research/second_pass/buildings/bell_tower/sources/purdue_base_arch.webp",
    "research/second_pass/buildings/bell_tower/sources/purdue_evening_upward.webp",
    "audit/material_review_psychological_sciences.png",
    "research/second_pass/buildings/peirce_hall/README.md",
    "research/second_pass/buildings/stanley_coulter_hall/sources/context_download_index.json",
    "research/second_pass/buildings/bell_tower/sources/photo_essay_image_candidates.json",
    "research/second_pass/buildings/bell_tower/sources/reference_download_index.json",
]


def sheet(items, out, cols=3, tw=528, th=396, cap_h=20):
    rows = (len(items) + cols - 1) // cols
    W, H = cols * (tw + 4), rows * (th + cap_h + 4)
    s = Image.new("RGB", (W, H), (25, 25, 25))
    d = ImageDraw.Draw(s)
    for k, (p, cap) in enumerate(items):
        x, y = (k % cols) * (tw + 4), (k // cols) * (th + cap_h + 4)
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            im.thumbnail((tw, th))
            s.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        except Exception as e:
            d.text((x + 4, y + 4), "error %s" % e, fill=(255, 80, 80))
        d.text((x + 2, y + th + 3), cap[:80], fill=(240, 240, 120))
    s.save(out, quality=86)
    print("sheet", out, s.size)


def main():
    imgs = []
    for p in PATHS:
        dst = ND / Path(p).name
        if not dst.exists():
            r = subprocess.run(["git", "show", "origin/master:" + p], cwd=WC, capture_output=True)
            if r.returncode != 0:
                print("MISSING", p, r.stderr[:200])
                continue
            dst.write_bytes(r.stdout)
        print("ok", dst.name, dst.stat().st_size)
        if dst.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            try:
                with Image.open(dst) as im:
                    print("   size", im.size)
            except Exception as e:
                print("   PIL error", e)
            imgs.append((dst, dst.name))
    if imgs:
        sheet(imgs[:9], CACHE / "sheets" / "neighbours_a.jpg")
        if len(imgs) > 9:
            sheet(imgs[9:18], CACHE / "sheets" / "neighbours_b.jpg")
    # upright, contrast-normalised 2014 Commons photos
    src = WC / "research/second_pass/buildings/psychological_sciences/sources"
    for name in ["psych_sciences_sign_2014_original.jpg", "psych_sciences_door_2014_original.jpg"]:
        im = Image.open(src / name)
        exif = im.getexif()
        print(name, "raw size", im.size, "orientation", exif.get(0x0112))
        up = ImageOps.exif_transpose(im).convert("RGB")
        up.save(CACHE / name.replace("_original.jpg", "_upright_full.jpg"), quality=92)
        v = up.copy()
        v.thumbnail((1600, 1600))
        ImageOps.autocontrast(v, cutoff=0.5).save(CACHE / name.replace("_original.jpg", "_upright_1600.jpg"), quality=88)
        print("   upright", up.size, "->", v.size)


if __name__ == "__main__":
    (CACHE / "sheets").mkdir(parents=True, exist_ok=True)
    main()
