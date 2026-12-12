"""Draw a seamless angular carpet swatch from the Brenner mezzanine photograph."""
from pathlib import Path

from PIL import Image, ImageDraw
import numpy as np

grid = 96
tile_count = 8
size = grid * tile_count
image = Image.new("RGB", (size, size), "#594f48")
draw = ImageDraw.Draw(image)
textures = ("#625952", "#655950", "#574f49", "#66606a", "#625e61", "#60584c")
tan = "#bfa98d"
blue = "#7d7c78"
motif = [
    [(0, 0), (3, 0), (3, 2), (5, 2), (5, 4), (7, 4)],
    [(1, 8), (1, 5), (3, 5), (3, 4), (4, 4)],
    [(6, 0), (6, 2), (8, 2)],
    [(8, 7), (5, 7), (5, 8)],
    [(1, 2), (2, 2), (2, 3)],
]
for row in range(tile_count):
    for col in range(tile_count):
        x, y = col * grid, row * grid
        draw.rectangle((x, y, x + grid, y + grid), fill=textures[(col * 3 + row * 5) % len(textures)])
        if (row + col) % 2 == 0:
            draw.rectangle((x + 4 * grid // 8, y + 2 * grid // 8,
                            x + 7 * grid // 8, y + 4 * grid // 8), fill=blue)
        for index, path in enumerate(motif):
            p = [(x + u * grid // 8, y + v * grid // 8) for u, v in path]
            if row % 2:
                p = [(x + grid - (px - x), py) for px, py in p]
            draw.line(p, width=(10, 7, 5, 7, 5)[index], fill=tan, joint="curve")
rng = np.random.default_rng(796)
fiber = rng.normal(0, 4.0, (size, size, 1))
array = np.asarray(image, dtype=np.float32)
image = Image.fromarray(np.clip(array + fiber, 0, 255).astype(np.uint8))
out = Path(__file__).resolve().parent / "textures" / "MANN_F2_Geo_Carpet.png"
image.resize((1536, 1536), Image.Resampling.LANCZOS).convert("RGBA").save(out, optimize=True)
