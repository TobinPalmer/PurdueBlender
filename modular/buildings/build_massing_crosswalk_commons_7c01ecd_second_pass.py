"""Second-Pass Museum-Grade Exterior + Interior Modular Builder for
Rank 205: Crosswalk Commons (`massing_crosswalk_commons_7c01ecd`, 925 Hilltop Dr).

Manifest contract:
- file:       modular/buildings/massing_crosswalk_commons_7c01ecd.blend
- scene:      Building_massing_crosswalk_commons_7c01ecd
- collection: Asset_massing_crosswalk_commons_7c01ecd
- root:       AssetRoot_massing_crosswalk_commons_7c01ecd at (0, 0, 0)
- kind:       massing (WORLD campus coordinates locked to OSM way 231217849 & 2018 3DEP LiDAR)
"""

import os
import sys
import bpy

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))
ASSET_ID = "massing_crosswalk_commons_7c01ecd"
SCRIPTS_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "scripts")
TEX_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "textures")
OUT_BLEND = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from cw_core import COLL_NAME, ROOT_NAME, SCENE_NAME, build_materials, load_footprint
from cw_exterior import build_exterior_and_site
from cw_interior_l1 import build_level1_interiors
from cw_interior_upper import build_upper_levels
from cw_mesh import MeshBucketUV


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
    _, pts_uv = load_footprint(ROOT_DIR)
    mats = build_materials(TEX_DIR)

    b_ext = MeshBucketUV("CW_Exterior_Shell", mats)
    b_roof = MeshBucketUV("CW_Exterior_Roofs", mats)
    b_int = MeshBucketUV("CW_Interior_L1_Structure", mats)
    b_ceil = MeshBucketUV("CW_Interior_L1_Ceilings", mats)
    b_furn = MeshBucketUV("CW_Interior_L1_Furnishings", mats)
    b_l2 = MeshBucketUV("CW_Interior_L2_Floors", mats)
    b_l2_ceil = MeshBucketUV("CW_Interior_L2_Ceilings", mats)
    b_l34 = MeshBucketUV("CW_Upper_Floors_L34", mats)
    b_glass = MeshBucketUV("CW_Exterior_Glazing", mats)
    b_iglass = MeshBucketUV("CW_Interior_Glazing", mats)
    b_site = MeshBucketUV("CW_Site_Landscaping", mats)

    build_exterior_and_site(pts_uv, b_ext, b_roof, b_int, b_glass, b_site)
    build_level1_interiors(col, root, b_int, b_ceil, b_furn, b_iglass)
    build_upper_levels(col, root, b_l2, b_l2_ceil, b_l34)

    for bucket in (b_ext, b_roof, b_int, b_ceil, b_furn, b_l2, b_l2_ceil, b_l34, b_glass, b_iglass, b_site):
        if len(bucket.bm.verts) > 0:
            bucket.to_object(col, root)
        else:
            bucket.bm.free()

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[CW] Saved second-pass asset: {OUT_BLEND}")
    print(f"[CW] Objects: {len(col.objects)} | Images packed: {sum(1 for im in bpy.data.images if im.packed_file)}/{len(bpy.data.images)}")


if __name__ == "__main__":
    main()
