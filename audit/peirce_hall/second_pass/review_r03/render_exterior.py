"""Independently render exterior review views from the saved Peirce Hall asset."""

from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

VIEWS = {
    "west_matched": ((-47.3, 3.6, 1.6), (0.0, 3.6, 3.25), 31.18),
    "northeast": ((40.0, 30.0, 2.2), (1.0, 3.0, 6.5), 32.0),
    "northwest": ((-38.0, 30.0, 2.2), (-3.0, 2.0, 6.0), 32.0),
    "south_archival_angle": ((38.0, -66.0, 38.0), (0.0, 0.0, 5.5), 54.0),
    "east_exit": ((27.0, 15.2, 2.1), (19.5, 8.7, 2.35), 34.0),
    "roof": ((24.0, -33.0, 51.0), (0.0, 0.0, 6.25), 48.0),
}


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def main():
    output_arg, *requested = sys.argv[sys.argv.index("--") + 1:]
    output = Path(output_arg).resolve()
    output.mkdir(exist_ok=True, parents=True)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 900, 620
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("Independent exterior review")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.65, 0.85, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    scene.world = world

    bpy.ops.mesh.primitive_plane_add(size=500, location=(0.0, 0.0, -0.01))
    ground = bpy.context.object
    ground_material = bpy.data.materials.new("Independent review ground")
    ground_material.diffuse_color = (0.32, 0.31, 0.28, 1.0)
    ground.data.materials.append(ground_material)

    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    sun_data = bpy.data.lights.new("Independent review sunlight", type="SUN")
    sun_data.energy = 2.2
    sun_data.angle = radians(5)
    sun = bpy.data.objects.new(sun_data.name, sun_data)
    scene.collection.objects.link(sun)

    for name in requested or VIEWS:
        location, target, lens = VIEWS[name]
        camera.location = location
        look_at(camera, target)
        camera.data.lens = lens
        azimuth = radians(225 if location[0] < 0 else 155 if location[1] < 0 else 72)
        elevation = radians(45)
        sun.location = (cos(elevation) * sin(azimuth), cos(elevation) * cos(azimuth), sin(elevation))
        look_at(sun, (0, 0, 0))
        scene.render.filepath = str(output / f"{name}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
