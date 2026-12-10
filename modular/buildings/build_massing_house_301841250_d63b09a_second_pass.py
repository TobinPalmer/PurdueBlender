"""Entry second-pass builder for Rank 112: Sigma Phi Epsilon (massing_house_301841250_d63b09a,
690 Waldron St., West Lafayette, IN 47906 — kind = massing, WORLD campus coordinates!)."""

import json
import os
import sys
import bpy

SCRIPT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_house_301841250_d63b09a\second_pass\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import sigep_core as core
from sigep_exterior import build_exterior
from sigep_interior import build_interior

BLEND_OUT = r"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\massing_house_301841250_d63b09a.blend"
MANIFEST_OUT = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_house_301841250_d63b09a\second_pass\r01\glazing_manifest.json"


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = core.SCENE_NAME
    scene.render.engine = 'CYCLES'
    scene.view_settings.view_transform = 'AgX'

    coll = bpy.data.collections.new(core.COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(core.ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)
    core.ROOT_OBJ = root
    core.GLAZING_RECORDS.clear()

    core.build_materials()
    build_exterior(coll)
    build_interior(coll)

    bpy.ops.file.pack_all()
    for img in bpy.data.images:
        if not img.packed_file:
            img.pack()

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    os.makedirs(os.path.dirname(MANIFEST_OUT), exist_ok=True)
    with open(MANIFEST_OUT, "w", encoding="utf-8") as f:
        json.dump(core.GLAZING_RECORDS, f, indent=2)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"SAVED {BLEND_OUT} | objects={len(coll.objects)} | images={len(bpy.data.images)} | glazing={len(core.GLAZING_RECORDS)}")


if __name__ == "__main__":
    main()
