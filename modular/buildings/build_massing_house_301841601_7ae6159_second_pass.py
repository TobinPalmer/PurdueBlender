"""Second-Pass Exterior + Interior Builder for Rank 195: Delta Zeta (massing_house_301841601_7ae6159)."""
import hashlib
import pathlib
import sys
import bpy

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "audit" / "massing_house_301841601_7ae6159" / "second_pass" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from dz_core import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_NAME, build_materials
from dz_exterior import build_exterior
from dz_int_l1 import build_interior_l1
from dz_int_upper import build_interior_upper

OUT_BLEND = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Exact manifest scene, collection & world-origin AssetRoot
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s.name != SCENE_NAME:
            bpy.data.scenes.remove(s)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    mats = build_materials()
    build_exterior(coll, root, mats)
    build_interior_l1(coll, root, mats)
    build_interior_upper(coll, root, mats)

    # Pack all images, purge orphans & save clean .blend (0 cameras, 0 fonts, 0 strays!)
    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    sha = hashlib.sha256(OUT_BLEND.read_bytes()).hexdigest()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    imgs = list(bpy.data.images)
    print(f"[DZ BUILD OK] {OUT_BLEND.name} | {OUT_BLEND.stat().st_size:,} bytes | SHA256={sha}")
    print(f"  Scene={scene.name} | Coll={coll.name} | Root={root.name}")
    print(f"  Meshes={len(meshes)} ({sum(len(o.data.vertices) for o in meshes):,} verts, "
          f"{sum(len(o.data.polygons) for o in meshes):,} polys) | Lights={len(lights)} | "
          f"Images={len(imgs)} (packed={sum(1 for i in imgs if i.packed_file)})")


if __name__ == "__main__":
    build()
