"""Second-Pass Modular Builder Orchestrator for Rank 104: Alpha Tau Omega — Gamma Omicron Chapter (Maltese Manor, 314 N. Russell St., NRHP #02000197)."""
from __future__ import annotations

import sys
from pathlib import Path
import bpy

REPO = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO / "audit/massing_house_301840870_c45a5f4/second_pass/scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ato_core import MeshBuilder
from ato_exterior import build_exterior
from ato_interior_f1 import build_interior_f1
from ato_interior_upper import add_interior_lights, build_interior_f2, build_interior_f3
from ato_mats import build_materials
from ato_site import build_site

ASSET_ID = "massing_house_301840870_c45a5f4"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = REPO / f"modular/buildings/{ASSET_ID}.blend"


def clear_scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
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

    mb_ext = MeshBuilder("ATO_Exterior_Shell", mats)
    mb_trim = MeshBuilder("ATO_Exterior_Trim", mats)
    mb_glass = MeshBuilder("ATO_Exterior_Glass", mats)
    mb_site = MeshBuilder("ATO_Site_Ground", mats)
    mb_foliage = MeshBuilder("ATO_Site_Foliage", mats)
    mb_f1 = MeshBuilder("ATO_Floor1_Main", mats)
    mb_c1 = MeshBuilder("ATO_Floor1_Ceil", mats)
    mb_f2 = MeshBuilder("ATO_Floor2_Main", mats)
    mb_c2 = MeshBuilder("ATO_Floor2_Ceil", mats)
    mb_f3 = MeshBuilder("ATO_Floor3_Main", mats)
    mb_c3 = MeshBuilder("ATO_Floor3_Ceil", mats)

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
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    size_mb = OUT_BLEND.stat().st_size / (1024 * 1024)
    print(f"Saved {OUT_BLEND} ({size_mb:.2f} MB), objects={len(coll.objects)}")


if __name__ == "__main__":
    main()
