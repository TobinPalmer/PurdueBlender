"""Render both independent review views from the library opened in Blender."""

import bpy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import render_details as r

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
sc = r.setup(16)
r.camera(sc, (37.6, 30.6, 6.50), target=(33.0, 28.0, 7.60), lens=16)
sc.render.resolution_x = 900
sc.render.resolution_y = 582
sc.render.resolution_percentage = 100
sc.view_settings.exposure = 1.5
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = str(out / "candidate_254.png")
bpy.ops.render.render(write_still=True)
r.add_ground(sc)
r.camera(sc, (63.2, -12.4, 1.75), target=(53.7, -1.0, 4.3), lens=23)
sc.view_settings.exposure = 0
sc.render.filepath = str(out / "candidate_se.png")
bpy.ops.render.render(write_still=True)
