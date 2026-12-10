"""Second-pass museum-grade Exterior + Interior builder for Jerry S. Rawls Hall
(rawls_hall, RAWL, Mitchell E. Daniels, Jr. School of Business, kind = detailed LOCAL coords)."""

import json
import os
import sys
import bpy

SCRIPTS_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\rawls_hall\second_pass\scripts"
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import rawls_core as rc
from rawls_exterior import build_exterior
from rawls_interior import build_interior

OUT_BLEND = r"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\rawls_hall.blend"
GLAZING_JSON = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\rawls_hall\second_pass\r02\glazing_manifest.json"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(rc.SCENE_NAME)
    bpy.context.window.scene = scene
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)
    coll = bpy.data.collections.new(rc.COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(rc.ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)
    rc.ROOT_OBJ = root
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.view_settings.view_transform = 'AgX'
    return scene, coll, root


def purge_unused():
    for block_coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images,
                       bpy.data.lights, bpy.data.cameras, bpy.data.fonts):
        for b in list(block_coll):
            if b.users == 0:
                block_coll.remove(b)


def main():
    scene, coll, root = reset_scene()
    rc.build_materials()
    build_exterior(coll)
    build_interior(coll)

    bpy.ops.file.pack_all()
    purge_unused()

    os.makedirs(os.path.dirname(GLAZING_JSON), exist_ok=True)
    with open(GLAZING_JSON, "w", encoding="utf-8") as f:
        json.dump(rc.GLAZING_RECORDS, f, indent=2)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    mesh_objs = [o for o in coll.objects if o.type == 'MESH']
    light_objs = [o for o in coll.objects if o.type == 'LIGHT']
    print(f"SAVED {OUT_BLEND}")
    print(f"Scene={scene.name} Collection={coll.name} Root={root.name} Meshes={len(mesh_objs)} Lights={len(light_objs)} Glazing={len(rc.GLAZING_RECORDS)} Images={len(bpy.data.images)}")


if __name__ == "__main__":
    main()
