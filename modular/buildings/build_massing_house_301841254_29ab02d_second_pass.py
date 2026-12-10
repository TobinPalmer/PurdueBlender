"""Second-Pass Exterior + Interior Builder for Rank 90: Beta Sigma Psi Fraternity (massing_house_301841254_29ab02d, 525 University St., WORLD coords)."""
import sys
from pathlib import Path
import bpy

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "audit" / "massing_house_301841254_29ab02d" / "second_pass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from bsp_core import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_NAME, build_materials
from bsp_exterior import build_exterior
from bsp_int_l1 import build_int_l1
from bsp_int_upper import build_int_upper


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "CYCLES"

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root_obj = bpy.data.objects.new(ROOT_NAME, None)
    root_obj.empty_display_type = "PLAIN_AXES"
    root_obj.location = (0.0, 0.0, 0.0)
    coll.objects.link(root_obj)

    mats = build_materials()
    ext_objs = build_exterior(coll, root_obj, mats)
    l1_objs = build_int_l1(coll, root_obj, mats)
    up_objs = build_int_upper(coll, root_obj, mats)

    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_blend = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True)
    print(f"[BSP] Saved {out_blend} ({len(ext_objs)+len(l1_objs)+len(up_objs)} meshes, "
          f"{len([o for o in coll.objects if o.type=='LIGHT'])} lights, {len(bpy.data.images)} packed images)")


if __name__ == "__main__":
    main()
