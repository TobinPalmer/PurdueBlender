"""Second-pass full exterior + multi-level interior builder for
R159 Purdue Police Department / Oliver Perkins Terry House (TERY)
Asset ID: massing_purdue_police_department_19f467e
Address:  205 S. Martin Jischke Dr., West Lafayette, IN 47907 (Purdue GIS FID 275)

Run via Windows Blender 5.3:
  blender.exe -b --factory-startup -t 4 --python-exit-code 1 -P modular/buildings/build_massing_purdue_police_department_19f467e_second_pass.py
"""

import os
import sys
import bpy

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSET_ID = "massing_purdue_police_department_19f467e"
SCRIPTS_DIR = os.path.join(REPO_ROOT, "audit", ASSET_ID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from tery_core import TeryFrame, build_tery_materials, load_and_pack_textures
from tery_exterior import build_exterior
from tery_interior_east import build_east_wing_rooms, build_floor_ceiling_and_partitions
from tery_interior_west import build_west_core_and_basement
from tery_mesh import MeshBucket

OUT_BLEND = os.path.join(REPO_ROOT, "modular", "buildings", f"{ASSET_ID}.blend")
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return scene, col, root


def build_interior(fr, mats, col, root):
    b_wall = MeshBucket("TERY_Interior_Partitions_Floors", fr, mats)
    b_ceil = MeshBucket("TERY_Interior_Ceilings_Lights", fr, mats)
    b_furn = MeshBucket("TERY_Interior_Furniture_Props", fr, mats)
    b_iglass = MeshBucket("TERY_Interior_Glazing", fr, mats)
    b_base = MeshBucket("TERY_Basement_Mechanical", fr, mats)

    build_floor_ceiling_and_partitions(fr, b_wall, b_ceil)
    build_east_wing_rooms(fr, b_furn, b_iglass)
    build_west_core_and_basement(fr, col, root, b_wall, b_ceil, b_furn, b_iglass, b_base)

    for b in (b_wall, b_ceil, b_furn, b_iglass, b_base):
        b.build_object(col, root)


def main():
    scene, col, root = clear_scene()
    fr = TeryFrame()
    images = load_and_pack_textures()
    mats = build_tery_materials(images)

    build_exterior(fr, mats, col, root)
    build_interior(fr, mats, col, root)

    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print(f"[TERY] Saved second-pass asset: {OUT_BLEND}")
    print(f"[TERY] Objects: {len(col.objects)} | Images packed: {len(bpy.data.images)}")


if __name__ == "__main__":
    main()
