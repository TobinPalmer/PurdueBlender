"""Modular Second-Pass Exterior + Multi-Floor Interior Builder for Rank 227:
Provenance Apartments 005 — Building F / 143 (`massing_provenance_apartments_005_960f6b0`, GIS FID 506).
"""

import os, sys
import bpy

THIS_FILE = os.path.abspath(__file__)
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(THIS_FILE)))
SECOND_PASS_DIR = os.path.join(ROOT_DIR, "audit", "massing_provenance_apartments_005_960f6b0", "second_pass")
SCRIPTS_DIR = os.path.join(SECOND_PASS_DIR, "scripts")
TEX_DIR = os.path.join(SECOND_PASS_DIR, "textures")
BASELINE_JSON = os.path.join(SECOND_PASS_DIR, "sources", "baseline_blend_info.json")
OUT_BLEND = os.path.join(ROOT_DIR, "modular", "buildings", "massing_provenance_apartments_005_960f6b0.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from p05_core import (
    ASSET_ID, COL_NAME, ROOT_NAME, SCENE_NAME, build_materials, load_fid506_ring_uv,
)
from p05_mesh import MeshBucketUV
from p05_exterior import build_exterior_and_site
from p05_interior_l1 import build_level1_interiors
from p05_interior_upper import build_upper_levels


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return scene, col, root


def main():
    scene, col, root = clear_scene()
    mats = build_materials(TEX_DIR)
    pts_uv = load_fid506_ring_uv(BASELINE_JSON)

    b_ext = MeshBucketUV("P05_Exterior_Shell", mats)
    b_roof = MeshBucketUV("P05_Exterior_Roofs", mats)
    b_glass = MeshBucketUV("P05_Exterior_Glazing", mats)
    b_site = MeshBucketUV("P05_Site_Hardscape", mats)
    b_int = MeshBucketUV("P05_Interior_L1_Structure", mats)
    b_ceil = MeshBucketUV("P05_Interior_L1_Ceilings", mats)
    b_furn = MeshBucketUV("P05_Interior_L1_Furnishings", mats)
    b_l2 = MeshBucketUV("P05_Interior_L2_Floors", mats)
    b_l2_ceil = MeshBucketUV("P05_Interior_L2_Ceilings", mats)
    b_l3 = MeshBucketUV("P05_Interior_L3_Floors", mats)
    b_l3_ceil = MeshBucketUV("P05_Interior_L3_Ceilings", mats)

    build_exterior_and_site(pts_uv, b_ext, b_roof, b_int, b_glass, b_site)
    build_level1_interiors(col, root, b_int, b_ceil, b_furn)
    build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil)

    for bucket in (b_ext, b_roof, b_glass, b_site, b_int, b_ceil, b_furn, b_l2, b_l2_ceil, b_l3, b_l3_ceil):
        bucket.to_object(col, root)

    bpy.ops.file.pack_all()
    scene.render.engine = "CYCLES"
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    n_packed = sum(1 for im in bpy.data.images if im.packed_file is not None)
    print(f"[P05] Saved second-pass asset: {OUT_BLEND}")
    print(f"[P05] Objects: {len(bpy.data.objects)} | Images packed: {n_packed}/{len(bpy.data.images)}")


if __name__ == "__main__":
    main()
