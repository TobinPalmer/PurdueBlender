"""Render Room 254 from the same camera for r07 and r08."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from render_details import camera, setup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.open_mainfile(filepath=str(args.asset.resolve()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    scene = setup(8)
    location = (37.6, 30.6, 6.50)
    target = (33.0, 28.0, 7.60)
    camera(scene, location, target=target, lens=16)
    scene.render.resolution_x = 760
    scene.render.resolution_y = 491
    scene.render.resolution_percentage = 100
    scene.view_settings.exposure = 2.05
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(args.output.resolve())
    bpy.ops.render.render(write_still=True)

    with args.asset.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    args.output.with_suffix(".json").write_text(json.dumps({
        "asset_sha256": digest,
        "camera": location,
        "target": target,
        "lens_mm": 16,
        "samples": 8,
        "blender": bpy.app.version_string,
    }, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
