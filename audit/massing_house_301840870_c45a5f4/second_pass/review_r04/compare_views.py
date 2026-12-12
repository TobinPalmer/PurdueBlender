"""Create a labeled reference/candidate image pair for the Peirce Hall review."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--reference-label", required=True)
    parser.add_argument("--candidate-label", required=True)
    args = parser.parse_args()
    width, height, heading = 750, 620, 38
    canvas = Image.new("RGB", (width * 2, height + heading), "#22252a")
    labels = (args.reference_label, args.candidate_label)
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=17)
    for index, picture in enumerate((args.reference, args.candidate)):
        with Image.open(picture) as original:
            resized = ImageOps.contain(original.convert("RGB"), (width - 24, height - 12))
        left = index * width + (width - resized.width) // 2
        top = heading + (height - resized.height) // 2
        canvas.paste(resized, (left, top))
        draw.text((index * width + 12, 10), labels[index], font=font, fill="#f1f1ee")
    args.destination.parent.mkdir(exist_ok=True, parents=True)
    canvas.save(args.destination, quality=91)


if __name__ == "__main__":
    main()
