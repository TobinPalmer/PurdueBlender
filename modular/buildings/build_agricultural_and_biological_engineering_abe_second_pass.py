"""Second-Pass Architectural Builder Orchestrator for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`, 225 S. University St.).
Preserves exact manifest contract (`kind = detailed`, LOCAL coords `(0,0,0)`, `scene = Scene`,
`collection = Asset_agricultural_and_biological_engineering_abe`, `root = AssetRoot_agricultural_and_biological_engineering_abe`).
"""

import os, sys
import bpy

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUDIT_DIR = os.path.join(REPO_ROOT, "audit", "agricultural_and_biological_engineering_abe", "second_pass")
SCRIPTS_DIR = os.path.join(AUDIT_DIR, "scripts")
TEX_DIR = os.path.join(AUDIT_DIR, "textures")
SRC_DIR = os.path.join(AUDIT_DIR, "sources")
OUT_BLEND = os.path.join(REPO_ROOT, "modular", "buildings", "agricultural_and_biological_engineering_abe.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from abe_core import ASSET_ID, COL_NAME, ROOT_NAME, SCENE_NAME, build_materials, load_footprint_uv
from abe_mesh import MeshBuilder
from abe_exterior import build_exterior_and_site
from abe_interior_l1 import build_level1_interiors
from abe_interior_upper import build_upper_levels


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials(TEX_DIR)
    pts_uv = load_footprint_uv(os.path.join(SRC_DIR, "baseline_footprint_local.json"))

    b_ext = MeshBuilder("ABE_Exterior_Shell", mats)
    b_roof = MeshBuilder("ABE_Exterior_Roofs", mats)
    b_glass = MeshBuilder("ABE_Exterior_Glazing", mats)
    b_site = MeshBuilder("ABE_Site_Context", mats)
    b_int_l1 = MeshBuilder("ABE_Interior_L1_Walls", mats)
    b_ceil_l1 = MeshBuilder("ABE_Interior_L1_Ceilings", mats)
    b_furn_l1 = MeshBuilder("ABE_Interior_L1_Furnishings", mats)
    b_l2 = MeshBuilder("ABE_Interior_L2_Space", mats)
    b_l2_ceil = MeshBuilder("ABE_Interior_L2_Ceilings", mats)
    b_l3 = MeshBuilder("ABE_Interior_L3_Space", mats)
    b_l3_ceil = MeshBuilder("ABE_Interior_L3_Ceilings", mats)
    b_upper = MeshBuilder("ABE_Interior_L4_L5_Space", mats)

    build_exterior_and_site(pts_uv, b_ext, b_roof, b_int_l1, b_glass, b_site)
    build_level1_interiors(col, root, b_int_l1, b_ceil_l1, b_furn_l1)
    build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper)

    for b in (b_ext, b_roof, b_glass, b_site, b_int_l1, b_ceil_l1, b_furn_l1,
              b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper):
        b.to_object(col, root)

    for img in bpy.data.images:
        if img.packed_file is None:
            img.pack()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    n_img = len(bpy.data.images)
    n_pk = sum(1 for im in bpy.data.images if im.packed_file is not None)
    print(f"[ABE] Saved second-pass asset: {OUT_BLEND}")
    print(f"[ABE] Objects: {len(bpy.data.objects)} | Images packed: {n_pk}/{n_img}")


if __name__ == "__main__":
    main()
