"""Second-Pass Museum-Grade Exterior + Interior Modular Builder for
Rank 197: Niswonger Aviation Technology Building (`niswonger_aviation_tech`, NISW).

Manifest contract:
- file:       modular/buildings/niswonger_aviation_tech.blend
- scene:      Building_niswonger_aviation_tech
- collection: Asset_niswonger_aviation_tech
- root:       AssetRoot_niswonger_aviation_tech at (0, 0, 0)
- kind:       detailed (LOCAL meters around (0,0,0); master translates to (-1325.0, -1229.5, 0))
"""

import os
import sys
import bpy

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))
ASSET_ID = "niswonger_aviation_tech"
SCRIPTS_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "scripts")
TEX_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "textures")
OUT_BLEND = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from nisw_core import COLL_NAME, ROOT_NAME, SCENE_NAME, build_materials, load_local_footprint
from nisw_exterior import build_exterior_shell
from nisw_ext_closures import build_r02_exterior_closures
from nisw_interior_atrium import build_atrium_and_north_interiors
from nisw_interior_labs import build_labs_hangar_and_tower
from nisw_mesh import MeshBucket


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    col = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return scene, col, root


def main():
    scene, col, root = reset_scene()
    pts = load_local_footprint(ROOT_DIR)
    mats = build_materials(TEX_DIR)

    b_ext = MeshBucket("NISW_Exterior_Shell", mats)
    b_roof = MeshBucket("NISW_Exterior_Roofs", mats)
    b_int = MeshBucket("NISW_Interior_Structure", mats)
    b_ceil = MeshBucket("NISW_Interior_Ceilings", mats)
    b_furn = MeshBucket("NISW_Interior_Furnishings", mats)
    b_l2 = MeshBucket("NISW_Upper_Floors_L2", mats)
    b_glass = MeshBucket("NISW_Exterior_Glazing", mats)
    b_iglass = MeshBucket("NISW_Interior_Glazing", mats)
    b_site = MeshBucket("NISW_Site_Landscaping", mats)

    build_exterior_shell(pts, b_ext, b_roof, b_int, b_glass, b_site)
    build_r02_exterior_closures(pts, b_ext, b_roof)
    build_atrium_and_north_interiors(col, root, b_int, b_ceil, b_furn, b_iglass)
    build_labs_hangar_and_tower(col, root, b_int, b_ceil, b_furn, b_iglass, b_l2)

    for bucket in (b_ext, b_roof, b_int, b_ceil, b_furn, b_l2, b_glass, b_iglass, b_site):
        bucket.to_object(col, root)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[NISW] Saved second-pass asset: {OUT_BLEND}")
    print(f"[NISW] Objects: {len(col.objects)} | Images packed: {sum(1 for im in bpy.data.images if im.packed_file)}/{len(bpy.data.images)}")


if __name__ == "__main__":
    main()
