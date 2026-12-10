"""Second-Pass Museum-Grade Exterior + 5-Floor Interior Builder for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, fmr. Third Street Suites / Griffin South,
1196 W. Third Street, West Lafayette, IN 47907, Purdue GIS FID 879).

Exact Manifest Contract (`kind = detailed`, LOCAL coordinates around `(0, 0, 0)`):
- File: `modular/buildings/winifred_parker_hall.blend`
- Scene: `Building_winifred_parker_hall`
- Collection: `Asset_winifred_parker_hall`
- Root Empty: `AssetRoot_winifred_parker_hall` at `(0.0, 0.0, 0.0)`
- Placement Origin in Master: `[-544.25, 42.42499923706055]`
"""
import os
import sys
import bpy

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUDIT_ROOT = os.path.join(REPO_ROOT, "audit", "winifred_parker_hall", "second_pass")
SCRIPTS_DIR = os.path.join(AUDIT_ROOT, "scripts")
TEX_DIR = os.path.join(AUDIT_ROOT, "textures")
BLEND_OUT = os.path.join(REPO_ROOT, "modular", "buildings", "winifred_parker_hall.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from pkrw_core import COL_NAME, ROOT_NAME, SCENE_NAME, create_materials
from pkrw_mesh import MeshBuilder
from pkrw_exterior import build_exterior_and_site
from pkrw_interior_l1 import build_level1_interior
from pkrw_interior_upper import build_upper_levels


def clear_all():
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


def build_asset():
    scene, col, root = clear_all()
    mats = create_materials(TEX_DIR)

    # 12 cleanly isolated semantic meshes (supports clean L1/L2/L3 floorplan cutaways & fast BVH audits!)
    b_ext      = MeshBuilder("PKRW_Exterior_Shell", mats)
    b_roof     = MeshBuilder("PKRW_Exterior_Roofs", mats)
    b_int      = MeshBuilder("PKRW_Interior_Drywall", mats)
    b_glass    = MeshBuilder("PKRW_Exterior_Glazing", mats)
    b_site     = MeshBuilder("PKRW_Site_Context", mats)
    b_l1       = MeshBuilder("PKRW_Interior_L1_Space", mats)
    b_l1_ceil  = MeshBuilder("PKRW_Interior_L1_Ceiling", mats)
    b_l1_furn  = MeshBuilder("PKRW_Interior_L1_Furnishings", mats)
    b_l2       = MeshBuilder("PKRW_Interior_L2_Space", mats)
    b_l2_ceil  = MeshBuilder("PKRW_Interior_L2_Ceiling", mats)
    b_l3       = MeshBuilder("PKRW_Interior_L3_Space", mats)
    b_l3_ceil  = MeshBuilder("PKRW_Interior_L3_Ceiling", mats)
    b_upper    = MeshBuilder("PKRW_Interior_L4_L5_Space", mats)

    build_exterior_and_site(b_ext, b_roof, b_int, b_glass, b_site)
    build_level1_interior(col, root, b_l1, b_l1_ceil, b_l1_furn)
    build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper)

    for b in (b_ext, b_roof, b_int, b_glass, b_site,
              b_l1, b_l1_ceil, b_l1_furn,
              b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper):
        b.to_object(col, root)

    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT, compress=True)
    n_objs = len(col.objects)
    n_packed = sum(1 for im in bpy.data.images if im.packed_file is not None)
    print(f"[PKRW] Saved second-pass asset: {BLEND_OUT}")
    print(f"[PKRW] Objects: {n_objs} | Images packed: {n_packed}/{len(bpy.data.images)}")


if __name__ == "__main__":
    build_asset()
