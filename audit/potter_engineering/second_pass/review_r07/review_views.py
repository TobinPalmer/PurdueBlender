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
    "ramp_entry": ((25.8, -10.6, 2.45), (27.6, -6.55, 0.55), 22, 0.38),
    "ramp_exit": ((34.85, -9.6, 2.6), (31.8, -5.95, 0.75), 23, 0.38),
    "ramp_route": ((29.8, -13.3, 5.5), (29.85, -6.6, 0.4), 27, 0.38),
    "stair_4s04_arrival": ((20.7, 35.65, 14.98), (16.25, 33.9, 13.2), 18, 2.7),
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
