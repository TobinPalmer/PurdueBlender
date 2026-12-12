"""Independently render selected interior views from the saved Peirce Hall asset."""

from pathlib import Path
import sys

import bpy
from mathutils import Vector

VIEWS = {
    "room_171": ((8.82, -1.15, 1.55), (9.60, 3.18, 1.55), 19.0),
    "room_277": ((5.18, 11.45, 5.10), (15.0, 8.82, 4.39), 22.0),
    "lounge_north": ((5.25, 1.84, 9.32), (4.48, 5.72, 9.03), 22.0),
    "lounge_south": ((6.85, 5.36, 9.30), (4.02, 1.27, 9.10), 23.0),
    "central_stair": ((-0.77, 9.53, 1.44), (-0.46, 11.81, 2.17), 20.0),
}


def main():
    output_arg, *requested = sys.argv[sys.argv.index("--") + 1:]
    output = Path(output_arg).resolve()
    output.mkdir(exist_ok=True, parents=True)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 9
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 720, 570
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    for name in requested or VIEWS:
        location, target, lens = VIEWS[name]
        camera.location = location
        camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera.data.lens = lens
        scene.render.filepath = str(output / f"{name}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
