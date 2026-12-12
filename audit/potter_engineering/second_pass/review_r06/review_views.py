"""Render targeted independent detail views without changing the library."""

import hashlib
import json
from pathlib import Path
from types import ModuleType

import bpy


out = Path(__file__).parent
render_module = out.parent / "tools" / "render_details.py"
render_source = render_module.read_text(encoding="utf-8").rstrip()
render_definitions, separator, _ = render_source.rpartition("\nmain()")
if not separator or not render_source.endswith("\nmain()"):
    raise RuntimeError("Expected an unconditional command-line entry point at the end of render_details.py")
renderer = ModuleType("potter_review_renderer")
exec(compile(render_definitions, str(render_module), "exec"), renderer.__dict__)


asset_hash = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
scene = renderer.setup(5)
renderer.add_ground(scene)
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
cameras = {
    "north_precise": ((58.0, 75.0, 1.85), (40.0, 51.75, 6.15), 42, 0.6),
    "southeast_approach": ((72.0, -18.0, 1.65), (52.5, 0.0, 6.2), 30, 0.4),
    "south_ramp_clearance": ((25.70, -10.45, 2.8), (28.1, -6.15, 0.48), 24, 0.4),
    "south_terrace_oblique": ((21.5, -12.7, 1.7), (29.0, 2.15, 5.6), 25, 0.35),
    "stair_4s04_arrival": ((20.7, 35.65, 14.98), (16.25, 33.9, 13.2), 18, 2.7),
    "lab_256": ((30.5, 32.0, 6.50), (23.0, 27.8, 7.30), 19, 2.25),
    "lab_254": ((37.6, 30.6, 6.50), (33.0, 28.0, 7.60), 16, 2.05),
}
for name, (location, target, lens, exposure) in cameras.items():
    renderer.camera(scene, location, target=target, lens=lens)
    scene.render.resolution_x = 680
    scene.render.resolution_y = 440
    scene.render.resolution_percentage = 100
    scene.view_settings.exposure = exposure
    scene.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)

(out / "review_views.json").write_text(json.dumps({
    "asset_sha256": asset_hash,
    "blender_version": bpy.app.version_string,
    "size_px": [680, 440],
    "samples": scene.cycles.samples,
    "views": {name: {"location_m": loc, "target_m": target, "lens_mm": lens, "exposure": exp}
              for name, (loc, target, lens, exp) in cameras.items()},
}, indent=2) + "\n", encoding="utf-8")
