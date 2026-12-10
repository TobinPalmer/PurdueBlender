"""Top-level deterministic Second-Pass Builder for Rank 231: Horizon Bank (massing_horizon_bank_debc8f2, WORLD coords)."""
from __future__ import annotations

import os
import sys
from pathlib import Path
import bpy

REPO = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO / "audit/massing_horizon_bank_debc8f2/second_pass/scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from horizon_core import MeshBuilder
from horizon_exterior import build_exterior
from horizon_interior import add_interior_lights, build_interior
from horizon_mats import build_materials
from horizon_site import build_site

ASSET_ID = "massing_horizon_bank_debc8f2"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = REPO / f"modular/buildings/{ASSET_ID}.blend"


def reset_scene() -> tuple[bpy.types.Scene, bpy.types.Collection, bpy.types.Object]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"
    scene.view_settings.view_transform = "AgX"
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)
    return scene, coll, root


def main() -> None:
    scene, coll, root = reset_scene()
    mats = build_materials()

    mb_ext = MeshBuilder("HB_Exterior_Shell", mats)
    mb_trim = MeshBuilder("HB_Exterior_Trim", mats)
    mb_glass = MeshBuilder("HB_Exterior_Glass", mats)
    mb_int = MeshBuilder("HB_Interior_Main", mats)
    mb_ceil = MeshBuilder("HB_Interior_Ceiling", mats)
    mb_site = MeshBuilder("HB_Site_Ground", mats)
    mb_foliage = MeshBuilder("HB_Site_Foliage", mats)

    build_exterior(mb_ext, mb_trim, mb_glass, mb_int)
    build_interior(mb_int, mb_ceil)
    build_site(mb_site, mb_foliage)

    for mb in (mb_ext, mb_trim, mb_glass, mb_int, mb_ceil, mb_site, mb_foliage):
        mb.build_object(coll, root)

    add_interior_lights(coll, root)

    # Pack all images cleanly & zero external libraries/cameras/fonts
    bpy.ops.file.pack_all()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    sz = os.path.getsize(OUT_BLEND) / (1024 * 1024)
    print(f"Saved {OUT_BLEND} ({sz:.2f} MB), objects={len(coll.objects)}")


if __name__ == "__main__":
    main()
