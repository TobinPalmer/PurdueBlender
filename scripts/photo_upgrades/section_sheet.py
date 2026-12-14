"""Combine the outputs of sections.py into an annotated review sheet."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def assemble(source, target):
    meta = json.loads((source / "sections.json").read_text())
    sheet = Image.new("RGB", (1920, 1312), "#151d25")
    label = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 21)
    except OSError:
        font = ImageFont.load_default()
    for idx, view in enumerate(meta["views"]):
        name = view["label"]
        with Image.open(source / (name + ".jpg")) as image:
            if name == "section":
                image = image.convert("RGB")
                draw = ImageDraw.Draw(image)
                for line in json.loads((source / 'cuts.json').read_text()):
                    draw.line(line, fill="#17191c", width=1)
                sheet.paste(image, (0, 56))
                label.text((22, 15), f"Horizontal section at Z = {meta['section_z_m']:.2f} m",
                           fill="white", font=font)
                continue
            x, y = 960*(idx%2), 656+(idx//2)*328
            label.text((x+18,y+1), name.capitalize(), font=font, fill="white")
    # Retain full height for towers. Adjust width to fit each elevation.
    for idx, name in enumerate(("north", "south", "east", "west")):
        x, y = 960*(idx%2), 684+(idx//2)*328
        with Image.open(source / (name + ".jpg")) as image:
            label.rectangle((x,y,x+959,y+299),fill=image.getpixel((1,1)))
            image.thumbnail((960,300),Image.Resampling.LANCZOS)
            sheet.paste(image,(x+(960-image.width)//2,y))
    notes = [
        f"Building {meta['rank']}    /    Orthographic inspection",
        "The dark lines show mesh edges cut by the section plane.",
        "Elevations use viewport swatches and contrast colors.",
        "Use the perspective renders for finish comparisons.",
        f"Blender {meta['version']}    /    Workbench",
        f"SHA-256    {meta['sha256'][:32]}",
        f"                  {meta['sha256'][32:]}",
    ]
    for row, line in enumerate(notes):
        label.text((1010,135+row*56),line,font=font,fill="#ebcb8c" if not row else "white")
    sheet.save(target,quality=94,subsampling=0)


if __name__ == "__main__":
    assemble(Path(sys.argv[1]), Path(sys.argv[2]))
