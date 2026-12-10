"""Second-Pass Museum-Grade Modular Builder for Rank 108: Pi Kappa Alpha — Beta Phi Chapter
(massing_house_301841252_e4f8f05, SOPKA, 629 N. University St., Purdue GIS FID 790).
"""
import os
import sys
from pathlib import Path
import bpy

ROOT = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap") if os.name == "nt" else Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
SCRIPTS_DIR = ROOT / "audit" / "massing_house_301841252_e4f8f05" / "second_pass" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from pike_config import BLEND_OUT, SCENE_NAME, COLL_NAME, ROOT_NAME, build_materials
from pike_exterior import build_exterior
from pike_interior_f1 import build_interior_f1
from pike_interior_upper import build_interior_upper


def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0

    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    M = build_materials()
    build_exterior(M, coll, root)
    build_interior_f1(M, coll, root)
    build_interior_upper(M, coll, root)

    # Purge any orphan data blocks & pack all images cleanly
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)

    meshes = [o for o in coll.objects if o.type == "MESH"]
    lights = [o for o in coll.objects if o.type == "LIGHT"]
    verts = sum(len(o.data.vertices) for o in meshes)
    polys = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {BLEND_OUT} | meshes={len(meshes)}, lights={len(lights)}, verts={verts}, polys={polys}, images={len(bpy.data.images)}")


if __name__ == "__main__":
    build_all()
