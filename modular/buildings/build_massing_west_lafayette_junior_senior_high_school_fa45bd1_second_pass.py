"""Second-Pass Museum-Grade Exterior + Interior Modular Builder for
Rank 183: West Lafayette Junior-Senior High School
(`massing_west_lafayette_junior_senior_high_school_fa45bd1`).

Manifest contract:
- file:       modular/buildings/massing_west_lafayette_junior_senior_high_school_fa45bd1.blend
- scene:      Building_massing_west_lafayette_junior_senior_high_school_fa45bd1
- collection: Asset_massing_west_lafayette_junior_senior_high_school_fa45bd1
- root:       AssetRoot_massing_west_lafayette_junior_senior_high_school_fa45bd1 at (0, 0, 0)
- kind:       massing (WORLD campus coordinates locked to OSM way 283537867)
"""

import os
import sys
import bpy

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))
ASSET_ID = "massing_west_lafayette_junior_senior_high_school_fa45bd1"
SCRIPTS_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "scripts")
TEX_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "textures")
OUT_BLEND = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from wl_core import COLL_NAME, ROOT_NAME, SCENE_NAME, build_materials, load_osm_footprint
from wl_exterior import build_exterior_shell
from wl_interior_east import build_east_academic_interiors
from wl_interior_nw import build_nw_and_central_interiors
from wl_interior_west import build_west_athletic_pac_dining
from wl_mesh import MeshBucket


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
    pts = load_osm_footprint(ROOT_DIR)
    mats = build_materials(TEX_DIR)

    b_ext = MeshBucket("WLJSHS_Exterior_Shell", mats)
    b_roof = MeshBucket("WLJSHS_Exterior_Roofs", mats)
    b_int = MeshBucket("WLJSHS_Interior_Structure", mats)
    b_ceil = MeshBucket("WLJSHS_Interior_Ceilings", mats)
    b_furn = MeshBucket("WLJSHS_Interior_Furnishings", mats)
    b_l2 = MeshBucket("WLJSHS_Upper_Floors_L2", mats)
    b_glass = MeshBucket("WLJSHS_Exterior_Glazing", mats)
    b_iglass = MeshBucket("WLJSHS_Interior_Glazing", mats)
    b_site = MeshBucket("WLJSHS_Site_Landscaping", mats)

    build_exterior_shell(pts, b_ext, b_roof, b_int, b_glass, b_site)
    build_east_academic_interiors(col, root, b_int, b_ceil, b_furn, b_iglass)
    build_nw_and_central_interiors(col, root, b_int, b_ceil, b_furn, b_l2)
    build_west_athletic_pac_dining(col, root, b_int, b_ceil, b_furn, b_iglass)

    for bucket in (b_ext, b_roof, b_int, b_ceil, b_furn, b_l2, b_glass, b_iglass, b_site):
        bucket.to_object(col, root)

    # Configure clean Cycles CPU defaults (zero cameras/strays saved in asset!)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[WLJSHS] Saved second-pass asset: {OUT_BLEND}")
    print(f"[WLJSHS] Objects: {len(col.objects)} | Images packed: {sum(1 for im in bpy.data.images if im.packed_file)}/{len(bpy.data.images)}")


if __name__ == "__main__":
    main()
