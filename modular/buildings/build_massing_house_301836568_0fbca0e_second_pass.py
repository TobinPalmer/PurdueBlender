"""Thin Second-Pass Builder Orchestrator for Rank 86: Sigma Pi Fraternity (massing_house_301836568_0fbca0e)."""
from __future__ import annotations

import os
import sys
from pathlib import Path
import bpy

REPO = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO / "audit/massing_house_301836568_0fbca0e/second_pass/scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from sp_core import MeshBuilder
from sp_mats import build_materials
from sp_exterior import build_exterior
from sp_site import build_site
from sp_interior_f1 import build_interior_f1
from sp_interior_upper import build_interior_f2, build_interior_f3, add_interior_lights

ASSET_ID = "massing_house_301836568_0fbca0e"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = REPO / f"modular/buildings/{ASSET_ID}.blend"


def clear_scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def main() -> None:
    scene = clear_scene()
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    mats = build_materials()

    mb_ext = MeshBuilder("SP_Exterior_Shell", mats)
    mb_trim = MeshBuilder("SP_Exterior_Trim", mats)
    mb_glass = MeshBuilder("SP_Exterior_Glass", mats)
    mb_site = MeshBuilder("SP_Site_Ground", mats)
    mb_foliage = MeshBuilder("SP_Site_Foliage", mats)
    mb_f1 = MeshBuilder("SP_Floor1_Main", mats)
    mb_c1 = MeshBuilder("SP_Floor1_Ceil", mats)
    mb_f2 = MeshBuilder("SP_Floor2_Main", mats)
    mb_c2 = MeshBuilder("SP_Floor2_Ceil", mats)
    mb_f3 = MeshBuilder("SP_Floor3_Main", mats)
    mb_c3 = MeshBuilder("SP_Floor3_Ceil", mats)

    build_exterior(mb_ext, mb_trim, mb_glass, mb_f1)
    build_site(mb_site, mb_foliage)
    build_interior_f1(mb_f1, mb_c1)
    build_interior_f2(mb_f2, mb_c2)
    build_interior_f3(mb_f3, mb_c3)

    for mb in (mb_ext, mb_trim, mb_glass, mb_site, mb_foliage, mb_f1, mb_c1, mb_f2, mb_c2, mb_f3, mb_c3):
        mb.build_object(coll, root)

    add_interior_lights(coll, root)

    bpy.ops.file.pack_all()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    size_mb = os.path.getsize(OUT_BLEND) / (1024 * 1024)
    print(f"Saved {OUT_BLEND} ({size_mb:.2f} MB), objects={len(coll.objects)}")


if __name__ == "__main__":
    main()
