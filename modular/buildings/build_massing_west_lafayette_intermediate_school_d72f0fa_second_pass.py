"""Master Second-Pass Exterior + Interior Builder for Rank 229: West Lafayette Intermediate School (massing_west_lafayette_intermediate_school_d72f0fa)."""
import sys
from pathlib import Path
import bpy

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "audit" / "massing_west_lafayette_intermediate_school_d72f0fa" / "second_pass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from wlis_config import ASSET_ID, SCENE_NAME, COLL_NAME, BLEND_PATH
from wlis_mats import build_materials
from wlis_exterior import build_exterior
from wlis_site import build_site
from wlis_interior_wings import build_interior_wings
from wlis_interior_commons import build_interior_commons


def _clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)
    return sc, coll, root


def main():
    sc, coll, root = _clean_scene()
    mats = build_materials()

    # Build exterior, site, and full interior modules
    objs = []
    objs.extend(build_exterior(coll, mats))
    objs.append(build_site(coll, mats))
    objs.append(build_interior_wings(coll, mats))
    objs.append(build_interior_commons(coll, mats))

    # Parent every object in collection cleanly under AssetRoot
    for ob in list(coll.objects):
        if ob != root and ob.parent is None:
            ob.parent = root

    # Pack all external images & purge unused datablocks
    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"SAVED {BLEND_PATH} ({len(coll.objects)} objects, {len(bpy.data.images)} packed images)")


if __name__ == "__main__":
    main()
