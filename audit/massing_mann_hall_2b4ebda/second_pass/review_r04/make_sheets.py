#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw

D = Path(__file__).resolve().parent
old = D.parent / "revision_r03/renders"
for label, src, shot in [
    ("P01", "P01_purdue_uns_2007_ne_east_north_full.jpg", "ext_01_ne_hero_p01"),
    ("P02", "P02_brenner_nw_west_elevated.jpg", "ext_02_west_nw_p02"),
    ("P07", "P07_brenner_interior_clerestory_mezzanine.jpg", "int_03_f2_bridge_p07"),
]:
    im = Image.new("RGB", (1100, 3 * 370), (25, 25, 25))
    draw = ImageDraw.Draw(im)
    for i, (tag, path) in enumerate(
        [
            (label + " source, different camera/lighting", D / src),
            ("r03, same camera and lighting as r04", old / (shot + ".png")),
            ("r04 fresh-open", D / "renders" / (shot + ".png")),
        ]
    ):
        x = Image.open(path).convert("RGB")
        x.thumbnail((1080, 340))
        draw.text((10, i * 370 + 5), tag, fill="white")
        im.paste(x, ((1100 - x.width) // 2, i * 370 + 25))
    im.save(D / (label + "_comparison.jpg"), quality=94)
