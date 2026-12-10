"""Second-Pass Exterior + Multi-Floor Interior Builder for Rank 96:
Purdue Honors College and Residences North (`massing_honors_college_and_residences_north_3de3b7c`, `HCRN`,
Lees-Such Tower, 1101 Third Street, West Lafayette, IN 47906, Purdue GIS FID 544).
"""
import os
import sys
import bpy

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUDIT_ROOT = os.path.join(REPO_ROOT, "audit", "massing_honors_college_and_residences_north_3de3b7c", "second_pass")
SCRIPTS_DIR = os.path.join(AUDIT_ROOT, "scripts")
TEX_DIR = os.path.join(AUDIT_ROOT, "textures")
BLEND_OUT = os.path.join(REPO_ROOT, "modular", "buildings", "massing_honors_college_and_residences_north_3de3b7c.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from hcrn_core import COL_NAME, ROOT_NAME, SCENE_NAME, build_materials
from hcrn_mesh import MeshBuilder
from hcrn_exterior import build_exterior_and_site
from hcrn_interior_l1 import build_level1_interiors
from hcrn_interior_upper import build_upper_levels


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials(TEX_DIR)

    b_ext = MeshBuilder("HCRN_Exterior_Shell", mats)
    b_roof = MeshBuilder("HCRN_Exterior_Roofs", mats)
    b_glass = MeshBuilder("HCRN_Exterior_Glazing", mats)
    b_site = MeshBuilder("HCRN_Site_Context", mats)
    b_int = MeshBuilder("HCRN_Interior_L1_Core", mats)
    b_ceil = MeshBuilder("HCRN_Interior_L1_Ceilings", mats)
    b_furn = MeshBuilder("HCRN_Interior_L1_Furnishings", mats)
    b_l2 = MeshBuilder("HCRN_Interior_L2_Space", mats)
    b_l2_ceil = MeshBuilder("HCRN_Interior_L2_Ceilings", mats)
    b_l3 = MeshBuilder("HCRN_Interior_L3_Space", mats)
    b_l3_ceil = MeshBuilder("HCRN_Interior_L3_Ceilings", mats)
    b_upper = MeshBuilder("HCRN_Interior_L4_L6_Space", mats)

    build_exterior_and_site(b_ext, b_roof, b_int, b_glass, b_site)
    build_level1_interiors(col, root, b_int, b_ceil, b_furn)
    build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper)

    for mb in (b_ext, b_roof, b_glass, b_site, b_int, b_ceil, b_furn, b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper):
        mb.to_object(col, root)

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT, compress=True)
    n_img = len(bpy.data.images)
    n_pk = sum(1 for im in bpy.data.images if im.packed_file is not None)
    print(f"[HCRN] Saved second-pass asset: {BLEND_OUT}")
    print(f"[HCRN] Objects: {len(bpy.data.objects)} | Images packed: {n_pk}/{n_img}")


if __name__ == "__main__":
    main()
