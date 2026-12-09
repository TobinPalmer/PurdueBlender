"""Second-pass Exterior + Walkable 3-Story Interior Builder for Alpha Sigma Phi — Alpha Pi Chapter (951 David Ross Rd, FID 763)."""
import hashlib
import sys
from pathlib import Path
import bpy

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = REPO_ROOT / "audit" / "massing_house_301841603_654031c" / "second_pass" / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from asp_core import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_NAME, build_materials
from asp_exterior import build_exterior_and_site
from asp_int_l1 import build_interior_l1
from asp_int_upper import build_interior_upper

OUT_BLEND = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"


def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'None'

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root_obj = bpy.data.objects.new(ROOT_NAME, None)
    root_obj.empty_display_type = 'PLAIN_AXES'
    root_obj.location = (0.0, 0.0, 0.0)
    coll.objects.link(root_obj)

    mats = build_materials()
    ext_objs = build_exterior_and_site(coll, root_obj, mats)
    l1_objs  = build_interior_l1(coll, root_obj, mats)
    up_objs  = build_interior_upper(coll, root_obj, mats)

    for img in bpy.data.images:
        if not img.packed_file and img.filepath:
            img.pack()

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    sha = hashlib.sha256(OUT_BLEND.read_bytes()).hexdigest()
    meshes = [o for o in coll.objects if o.type == 'MESH']
    lights = [o for o in coll.objects if o.type == 'LIGHT']
    n_verts = sum(len(o.data.vertices) for o in meshes)
    n_polys = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED: {OUT_BLEND}")
    print(f"SHA256: {sha}")
    print(f"OBJECTS: total={len(coll.objects)} meshes={len(meshes)} lights={len(lights)} "
          f"verts={n_verts} polys={n_polys} images={len(bpy.data.images)}")
    print(f"GROUPS: ext={len(ext_objs)} l1={len(l1_objs)} upper={len(up_objs)}")


if __name__ == "__main__":
    build_all()
