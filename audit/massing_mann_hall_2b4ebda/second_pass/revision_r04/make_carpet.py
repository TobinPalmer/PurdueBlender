from pathlib import Path
from PIL import Image, ImageDraw
import random

random.seed(156)
n = 1024
im = Image.new("RGB", (n, n), "#554b48")
d = ImageDraw.Draw(im)
colors = ["#655850", "#786452", "#483f42", "#8d7965", "#b09a7f"]
# Large, filled rectilinear fields with narrow nested edging, inspired by P07.
for y in range(0, n, 128):
    for x in range(0, n, 128):
        d.rectangle((x, y, x + 127, y + 127), fill=random.choice(colors[:4]))
        if random.random() < 0.8:
            c = random.choice(colors[2:])
            w = random.choice([48, 72, 90])
            h = random.choice([30, 48, 72])
            ox = random.choice([8, 20, 30])
            oy = random.choice([8, 20, 30])
            d.rectangle((x + ox, y + oy, x + ox + w, y + oy + h), fill=c)
        if random.random() < 0.65:
            d.line(
                [(x + 6, y + 110), (x + 110, y + 110), (x + 110, y + 18)],
                fill="#b09a7f",
                width=7,
            )
im.save(Path(__file__).with_name("carpet.png"))
