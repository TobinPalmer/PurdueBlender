from PIL import Image, ImageOps, ImageDraw
from pathlib import Path

p = Path(__file__).resolve().parent
research = (
    p.parents[3]
    / "research/second_pass/buildings/massing_mann_hall_2b4ebda/r03_research"
)
renders = p.parent / "revision_r03/renders"
pairs = [
    (
        "stair_video_comparison.jpg",
        research / "frame_145.jpg",
        renders / "int_02_nw_stair_p06.png",
        "Purdue dedication video 2:25 (2007; crowd obscures stair)",
        "r03 int_02 (different viewpoint; no precise matching)",
    ),
    (
        "east_video_comparison.jpg",
        research / "frame_155.jpg",
        renders / "ext_09_video_east.png",
        "Purdue dedication video 2:35 (2007; low resolution)",
        "r03 ext_09 (different viewpoint and lighting)",
    ),
]
for name, a, b, la, lb in pairs:
    out = Image.new("RGB", (1400, 550), "#202020")
    d = ImageDraw.Draw(out)
    for i, (path, label) in enumerate([(a, la), (b, lb)]):
        im = Image.open(path).convert("RGB")
        im.thumbnail((680, 500))
        out.paste(im, (i * 700 + (700 - im.width) // 2, 32))
        d.text((i * 700 + 10, 8), label, fill="white")
    out.save(p / name, quality=90)
