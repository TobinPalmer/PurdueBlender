"""Render independent Lawson review cameras without saving scene changes."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import bpy


HERE = Path(__file__).parent
VIEWS = {
    "east_commons": ((59, -13, 7.8), (12, -9, 7.7), 43, 0.35),
    "south_entrance": ((33.3, -66.8, 2.35), (10.4, -38.3, 6.8), 35, 0.35),
    "south_wing": ((-6.2, -76, 7.4), (-5.3, -41.5, 7.45), 48, 0.35),
    "west_porches": ((-93, -7.6, 28.8), (-12, -2, 7.25), 39, 0.35),
    "north_entrance": ((11.1, 66, 3.8), (0.1, 39.6, 5.3), 34, 0.35),
    "commons_floor": ((13.15, -6.0, 2.5), (1.2, -13.7, 4.1), 17, 1.1),
    "commons_stair": ((11.1, -18.15, 2.52), (2.2, -15.4, 4.0), 17, 1.10),
    "commons_balcony": ((0.1, -4.5, 7.06), (9.4, -13.6, 4.9), 19, 1.05),
    "lobby_oculus": ((8.55, -34.5, 2.51), (2.7, -24.0, 3.2), 17, 1.05),
    "lecture_1142": ((3.67, 14.2, 3.26), (10.5, 0.58, 2.17), 17, 1.05),
    "commons_floor_unobstructed": ((9.4, -7.5, 2.45), (0.6, -11.75, 4.4), 17, 1.10),
    "bow_3102_diagnostic": ((-8.3, -37.1, 11.48), (-6.2, -41.75, 11.50), 19, 1.02),
    "conference_3102": ((-10.65, -38.55, 11.56), (-1.40, -34.0, 11.66), 18, 1.0),
}


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    renderer = runpy.run_path(args[0])
    asset = Path(bpy.data.filepath)
    collection = bpy.data.collections["Asset_lawson_hall"]
    minimum, maximum = renderer["world_bounds"](list(collection.all_objects))
    scene = renderer["setup_scene"](820)
    scene.cycles.samples = 5
    scene.render.resolution_x = 820
    scene.render.resolution_y = 560
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 91
    scene.view_settings.view_transform = "AgX"
    renderer["add_ground"](minimum, maximum)
    selected = args[1].split(",") if len(args) > 1 else list(VIEWS)
    out = HERE / (args[2] if len(args) > 2 else "independent_renders")
    out.mkdir(parents=True, exist_ok=True)
    metadata = {"sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
                "blender": bpy.app.version_string, "samples": scene.cycles.samples, "views": {}}
    for name in selected:
        location, target, lens, exposure = VIEWS[name]
        camera = renderer["cam_at"](scene, location, target, lens=lens)
        fill = None
        if name == "bow_3102_diagnostic":
            lamp = bpy.data.lights.new("Independent diagnostic point", "POINT")
            lamp.energy = 540.0
            lamp.shadow_soft_size = 0.42
            fill = bpy.data.objects.new(lamp.name, lamp)
            scene.collection.objects.link(fill)
            fill.location = (location[0], location[1], location[2] + 0.35)
        scene.view_settings.exposure = exposure
        scene.render.filepath = str(out / (name + ".jpg"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(camera, do_unlink=True)
        if fill:
            bpy.data.objects.remove(fill, do_unlink=True)
        metadata["views"][name] = {"location": location, "target": target, "lens_mm": lens,
                                   "exposure": exposure, "name": name + ".jpg",
                                   "diagnostic_fill_used": fill is not None}
        (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
