"""Render the requested four focus flights from the saved source assets.

Each flight is rendered as a short, self-contained H.264 clip.  The source
blends are opened read-only and the camera is created in memory, so this script
does not rewrite the building assets.  It is intentionally conservative about
resolution and bitrate because the repository contains many large source
files.
"""

from __future__ import annotations

import argparse
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]


def look_at(camera, point: Vector) -> None:
    direction = point - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_camera(name: str, lens: float) -> bpy.types.Object:
    data = bpy.data.cameras.new(name + "_Data")
    camera = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(camera)
    data.lens = lens
    data.sensor_width = 36.0
    bpy.context.scene.camera = camera
    return camera


def key_camera(camera, keys: list[tuple[int, tuple[float, float, float], tuple[float, float, float]]]) -> None:
    for frame, loc, target in keys:
        camera.location = loc
        look_at(camera, Vector(target))
        camera.keyframe_insert(data_path="location", frame=frame)
        camera.keyframe_insert(data_path="rotation_euler", frame=frame)
    # Blender 5.3's layered Action API already defaults inserted keys to
    # Bezier interpolation.  Avoid reaching into the old pre-5.0 fcurves API.


def set_render(scene, out_path: Path, frames: int, motion_blur: bool = False) -> None:
    if os.environ.get("FOCUS_FAST") == "1":
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "STUDIO"
        scene.display.shading.studio_light = "paint.sl"
        scene.display.shading.color_type = "SINGLE" if os.environ.get("BELL_SINGLE") == "1" else "MATERIAL"
        scene.display.shading.show_shadows = os.environ.get("BELL_CLEAN") != "1"
        scene.display.shading.show_cavity = os.environ.get("BELL_CLEAN") != "1"
        scene.display.shading.cavity_type = "WORLD"
    else:
        try:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        except (TypeError, ValueError):
            scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 320
    scene.render.resolution_y = 180
    scene.render.resolution_percentage = 100
    # This Blender build exposes image outputs only.  Render numbered PNGs and
    # encode them with ffmpeg after Blender exits.
    scene.render.image_settings.file_format = "PNG"
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = frames
    # Blender appends the frame number and extension when animation rendering
    # uses a basename ending in an underscore.
    scene.render.filepath = str(out_path.parent / (out_path.stem + "_"))
    scene.view_settings.look = "AgX - Medium High Contrast"
    if hasattr(scene.render, "use_motion_blur"):
        scene.render.use_motion_blur = motion_blur
    if hasattr(scene.render, "motion_blur_shutter"):
        scene.render.motion_blur_shutter = 0.42 if motion_blur else 0.20
    # Keep animation renders tractable while retaining Eevee shading.
    if hasattr(scene, "eevee"):
        for attr in ("taa_render_samples", "taa_samples"):
            if hasattr(scene.eevee, attr):
                setattr(scene.eevee, attr, 16)


def add_area(name: str, location: tuple[float, float, float], energy: float, size: float, color=(1.0, 1.0, 1.0)):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    look_at(obj, Vector((0.0, 0.0, 3.0)))
    return obj


def setup_lighting(scene, mode: str) -> None:
    world = scene.world or bpy.data.worlds.new("Focus_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.025, 0.035, 0.055, 1.0) if mode == "bell" else (0.055, 0.065, 0.08, 1.0)
    bg.inputs["Strength"].default_value = 0.50 if mode == "bell" else 0.18
    if mode == "walc":
        for i, loc in enumerate(((-5.0, -10.0, 15.0), (2.0, -1.0, 14.0), (-2.0, 12.0, 15.0))):
            add_area(f"Focus_WALC_Area_{i}", loc, 900.0, 7.0, (1.0, 0.92, 0.82))
    elif mode == "pmu":
        for i, loc in enumerate(((14.0, -22.0, 13.0), (10.0, -32.0, 11.0), (19.0, -32.0, 11.0))):
            add_area(f"Focus_PMU_Area_{i}", loc, 1100.0, 6.0, (1.0, 0.82, 0.58))
    elif mode == "mackey":
        for i, loc in enumerate(((-18.0, -14.0, 18.0), (18.0, -14.0, 18.0), (0.0, 12.0, 16.0))):
            add_area(f"Focus_Mackey_Area_{i}", loc, 1800.0, 10.0, (0.90, 0.95, 1.0))
    else:
        sun_data = bpy.data.lights.new("Focus_Bell_Sun", type="SUN")
        sun_data.energy = 3.0
        sun_data.angle = math.radians(12.0)
        sun = bpy.data.objects.new("Focus_Bell_Sun", sun_data)
        scene.collection.objects.link(sun)
        sun.rotation_euler = (math.radians(28.0), math.radians(-22.0), math.radians(-32.0))
        add_area("Focus_Bell_Fill", (-24.0, -25.0, 24.0), 2200.0, 14.0, (0.72, 0.82, 1.0))


def append_collection(blend_path: Path, collection_name: str):
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        if collection_name not in data_from.collections:
            raise RuntimeError(f"Collection {collection_name!r} not found in {blend_path}")
        data_to.collections = [collection_name]
    collection = data_to.collections[0]
    bpy.context.scene.collection.children.link(collection)
    return collection


def parent_collection(collection, location: tuple[float, float, float], name: str):
    parent = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(parent)
    parent.location = location
    for obj in list(collection.objects):
        mw = obj.matrix_world.copy()
        obj.parent = parent
        obj.matrix_world = mw
    return parent


def remove_extra_cameras() -> None:
    for obj in list(bpy.data.objects):
        if obj.type == "CAMERA":
            bpy.data.objects.remove(obj, do_unlink=True)


def load(path: Path) -> bpy.types.Scene:
    bpy.ops.wm.open_mainfile(filepath=str(path))
    remove_extra_cameras()
    return bpy.context.scene


def walc(out_path: Path, preview: bool) -> dict:
    scene = load(ROOT / "modular/buildings/walc.blend")
    setup_lighting(scene, "walc")
    cam = add_camera("Focus_WALC_StudyRoom", 26)
    keys = [
        (1, (-5.5, -15.5, 8.0), (-5.5, -2.0, 9.0)),
        (110, (-5.5, -7.5, 8.15), (-5.5, 5.0, 9.2)),
        (220, (-5.5, 1.5, 8.35), (-5.0, 11.0, 9.6)),
        (360, (-5.0, 14.5, 8.75), (-3.7, 16.2, 10.8)),
    ]
    key_camera(cam, keys)
    if preview:
        scene.frame_set(45)
        set_render(scene, out_path, 1)
        scene.render.image_settings.file_format = "PNG"
        scene.render.resolution_x, scene.render.resolution_y = 960, 540
        scene.render.filepath = str(out_path.with_suffix(".png"))
        bpy.ops.render.render(write_still=True)
    else:
        set_render(scene, out_path, 360)
        bpy.ops.render.render(animation=True)
    return {"asset": "modular/buildings/walc.blend", "camera": keys}


def pmu(out_path: Path, preview: bool) -> dict:
    scene = load(ROOT / "modular/buildings/purdue_memorial_union.blend")
    setup_lighting(scene, "pmu")
    cam = add_camera("Focus_PMU_GreatHall", 24)
    map_target = (14.15, -32.6, 5.05)
    keys = [
        (1, (14.15, -18.2, 6.4), (14.15, -23.0, 4.8)),
        (88, (14.15, -16.0, 6.0), (14.15, -25.0, 4.9)),
        (168, (14.15, -14.2, 6.2), (14.15, -29.0, 5.1)),
        (228, (14.15, -20.0, 7.0), map_target),
        (290, (17.0, -29.5, 7.0), map_target),
        (360, (18.7, -32.0, 7.5), map_target),
    ]
    key_camera(cam, keys)
    if preview:
        scene.frame_set(85)
        set_render(scene, out_path, 1)
        scene.render.image_settings.file_format = "PNG"
        scene.render.resolution_x, scene.render.resolution_y = 960, 540
        scene.render.filepath = str(out_path.with_suffix(".png"))
        bpy.ops.render.render(write_still=True)
    else:
        set_render(scene, out_path, 360)
        bpy.ops.render.render(animation=True)
    return {"asset": "modular/buildings/purdue_memorial_union.blend", "camera": keys}


def mackey(out_path: Path, preview: bool) -> dict:
    scene = load(ROOT / "modular/buildings/mackey_arena.blend")
    setup_lighting(scene, "mackey")
    cam = add_camera("Focus_Mackey_FPV", 19)
    court = (0.0, -14.1, 0.9)
    keys = [
        (1, (-8.0, 11.0, 6.0), court),
        (88, (-6.5, 7.0, 5.2), court),
        (180, (-4.0, 2.0, 4.2), court),
        (270, (-2.0, -4.0, 3.2), court),
        (360, (0.0, -9.5, 2.4), (0.0, -14.1, 0.8)),
    ]
    key_camera(cam, keys)
    if preview:
        scene.frame_set(55)
        set_render(scene, out_path, 1, motion_blur=True)
        scene.render.image_settings.file_format = "PNG"
        scene.render.resolution_x, scene.render.resolution_y = 960, 540
        scene.render.filepath = str(out_path.with_suffix(".png"))
        bpy.ops.render.render(write_still=True)
    else:
        set_render(scene, out_path, 360, motion_blur=True)
        bpy.ops.render.render(animation=True)
    return {"asset": "modular/buildings/mackey_arena.blend", "camera": keys, "motion_blur": True}


def bell(out_path: Path, preview: bool) -> dict:
    # Use the actual Purdue master scene for this exterior shot.  The master
    # already contains the Bell Tower placement, adjacent WALC/Union precincts,
    # roads, sidewalks, and neighboring building assets at surveyed positions.
    scene = load(ROOT / "purdue_campus_master.blend")
    setup_lighting(scene, "bell")
    # Remove the duplicate broad terrain/road layers that sit directly on top
    # of the Centennial precinct.  Keep the hero plaza sidewalk and the master
    # building placements.  Foliage instances are hidden for render stability,
    # while hardscape and surrounding architecture remain visible.
    for name in ("Site_00_Terrain_Wabash", "Site_01_Roads_Corridors", "Roads_Parking_Service_MasterFit"):
        coll = bpy.data.collections.get(name)
        if coll:
            coll.hide_render = True
    for name in ("OSM_Walkways_And_Cycleways", "OSM_Campus_Turf_Parcels", "Arboretum_MassPlanting_MulchBeds"):
        obj = bpy.data.objects.get(name)
        if obj:
            obj.hide_render = True
            # Debug switches make it possible to isolate the overlapping
            # hardscape layers without changing the source blend.
            if name == "OSM_Walkways_And_Cycleways" and os.environ.get("BELL_SHOW_OSM") == "1":
                obj.hide_render = False
    if os.environ.get("BELL_HIDE_HERO") == "1":
        hero = bpy.data.objects.get("Centennial_WALC_Hero_Plazas_And_Seatwalls")
        if hero:
            hero.hide_render = True
    for obj in bpy.data.objects:
        if obj.type == "EMPTY" and any(k in obj.name for k in ("Tree", "Shrub", "Plant", "Foliage", "Bioswale", "Arb_")):
            obj.hide_render = True
    # Keep the master-file context locally complete while excluding distant
    # campus assets that cannot enter this close Bell Tower composition.  This
    # preserves the adjacent WALC/Union/Engineering buildings and makes the
    # 360-frame export practical.
    for placement in bpy.data.objects:
        if placement.type == "EMPTY" and placement.name.startswith("Placement_") and placement.instance_collection:
            dx = placement.location.x - (-31.12)
            dy = placement.location.y - (-12.98)
            if dx * dx + dy * dy > 360.0 * 360.0:
                placement.instance_collection.hide_render = True
    ox, oy = -31.12, -12.98
    cam = add_camera("Focus_BellTower_Dive", 28)
    target = (ox, oy, 20.0)
    keys = [
        (1, (ox + 24.0, oy - 24.0, 42.0), (ox, oy, 24.0)),
        (88, (ox + 21.0, oy - 20.0, 35.0), (ox, oy, 21.0)),
        (180, (ox + 17.0, oy - 16.0, 27.0), target),
        (270, (ox + 12.0, oy - 10.0, 14.0), target),
        (360, (ox + 8.0, oy - 7.0, 0.90), (ox, oy, 4.5)),
    ]
    key_camera(cam, keys)
    if preview:
        scene.frame_set(65)
        set_render(scene, out_path, 1)
        scene.render.image_settings.file_format = "PNG"
        scene.render.resolution_x, scene.render.resolution_y = 960, 540
        scene.render.filepath = str(out_path.with_suffix(".png"))
        bpy.ops.render.render(write_still=True)
    else:
        set_render(scene, out_path, 360)
        bpy.ops.render.render(animation=True)
    return {"asset": "purdue_campus_master.blend", "site": "Precinct_Centennial_WALC in master", "camera": keys, "sidewalk_fix": "OSM_Walkways_And_Cycleways hidden"}


MODES = {"walc": walc, "pmu": pmu, "mackey": mackey, "bell": bell}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=sorted(MODES))
    parser.add_argument("--out-dir", type=Path, default=ROOT / "renders/focus_20261227")
    parser.add_argument("--preview", action="store_true")
    argv = __import__("sys").argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    args = parser.parse_args(argv)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    output = args.out_dir / f"{args.mode}_focus.mp4"
    result = MODES[args.mode](output, args.preview)
    print(result)


if __name__ == "__main__":
    main()
