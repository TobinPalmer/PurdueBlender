"""Second-Pass Exterior + Interior Builder for Rank 221: Zeta Beta Tau Fraternity (900 David Ross Rd, FID 762, kind=massing)."""
import sys
from pathlib import Path
import bpy

ROOT_DIR = Path(__file__).resolve().parents[2]
SCRIPT_DIR = ROOT_DIR / "audit" / "massing_house_301841332_9b3bd1f" / "second_pass" / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from zbt_core import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_NAME, build_materials
from zbt_exterior import build_exterior
from zbt_int_pavilion import build_int_pavilion
from zbt_int_dorm import build_int_dorm


def build_asset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root_obj = bpy.data.objects.new(ROOT_NAME, None)
    root_obj.empty_display_type = 'PLAIN_AXES'
    root_obj.location = (0.0, 0.0, 0.0)
    coll.objects.link(root_obj)

    mats = build_materials()
    build_exterior(coll, root_obj, mats)
    build_int_pavilion(coll, root_obj, mats)
    build_int_dorm(coll, root_obj, mats)

    # Remove any stray cameras, fonts, worlds or orphan datablocks so saved .blend is 100% pure
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam)
    for fnt in list(bpy.data.fonts):
        if fnt.users == 0:
            bpy.data.fonts.remove(fnt)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    out_blend = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True)
    n_mesh = sum(1 for o in coll.objects if o.type == 'MESH')
    n_lt = sum(1 for o in coll.objects if o.type == 'LIGHT')
    n_img = len(bpy.data.images)
    print(f"[BUILD OK] Saved {out_blend} | meshes={n_mesh} lights={n_lt} packed_images={n_img}")


if __name__ == "__main__":
    build_asset()
