"""Second-pass museum-grade builder for Rank 213: Phi Kappa Tau (massing_phi_kappa_tau_139b9d7)."""
import os
import sys
import time
import bpy

REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPTS_DIR = os.path.join(REPO, "audit", "massing_phi_kappa_tau_139b9d7", "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from pkt_mats import build_materials
from pkt_exterior import build_exterior
from pkt_site import build_site
from pkt_interior_f1 import build_interior_f1
from pkt_interior_upper import build_interior_upper

ASSET_ID = "massing_phi_kappa_tau_139b9d7"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join(REPO, "modular", "buildings", f"{ASSET_ID}.blend")


def main():
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'None'

    col = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()
    build_exterior(col, root, mats)
    build_site(col, root, mats)
    build_interior_f1(col, root, mats)
    build_interior_upper(col, root, mats)

    # Pack every external texture cleanly & remove any orphaned datablocks
    bpy.ops.file.pack_all()
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for item in list(block):
            if item.users == 0:
                block.remove(item)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"BUILT {OUT_BLEND} in {time.time() - t0:.2f}s | objs={len(col.objects)} | mats={len(bpy.data.materials)} | imgs={len(bpy.data.images)}")


if __name__ == "__main__":
    main()
