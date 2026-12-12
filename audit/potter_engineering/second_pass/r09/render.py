import bpy
from pathlib import Path
import sys

p = Path(__file__).resolve().parent
sys.path.insert(0, str(p.parent / "tools"))
import render_details as r

sc = r.setup(16)
r.camera(sc, (37.6, 30.6, 6.50), target=(33.0, 28.0, 7.60), lens=16)
sc.render.resolution_x = 900
sc.render.resolution_y = 582
sc.render.resolution_percentage = 100
sc.view_settings.exposure = 1.5
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = str(p / "room254.png")
bpy.ops.render.render(write_still=True)
