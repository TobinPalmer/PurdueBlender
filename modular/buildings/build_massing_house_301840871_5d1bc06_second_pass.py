"""Master Second-Pass Builder for Rank 92: Kappa Kappa Gamma — Gamma Delta Chapter (massing_house_301840871_5d1bc06).
Imports modular scripts under audit/massing_house_301840871_5d1bc06/second_pass/scripts/ and saves
modular/buildings/massing_house_301840871_5d1bc06.blend in WORLD campus coordinates (kind = massing).
"""
import os
import sys
from pathlib import Path
import bpy

ROOT = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap") if os.name == "nt" else Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
SCRIPTS_DIR = ROOT / "audit" / "massing_house_301840871_5d1bc06" / "second_pass" / "scripts"
OUT_BLEND = ROOT / "modular" / "buildings" / "massing_house_301840871_5d1bc06.blend"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import kkg_config as cfg
import kkg_mats
import kkg_exterior
import kkg_site
import kkg_interior_f1
import kkg_interior_upper


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = cfg.SCENE_NAME
    sc.render.engine = "CYCLES"
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    return sc


def main():
    sc = clear_scene()
    # Patch TEX_DIR cleanly for Windows Blender!
    kkg_mats.TEX_DIR = ROOT / "audit" / "massing_house_301840871_5d1bc06" / "second_pass" / "textures"

    coll = bpy.data.collections.new(cfg.COLL_NAME)
    sc.collection.children.link(coll)
    root = bpy.data.objects.new(cfg.ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    M = kkg_mats.build_materials()
    kkg_exterior.build_exterior(M, coll, root)
    kkg_site.build_site(M, coll, root)
    kkg_interior_f1.build_interior_f1(M, coll, root)
    kkg_interior_upper.build_interior_upper(M, coll, root)

    # Purge any unused orphan datablocks & verify all images are packed
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    meshes = [o for o in coll.objects if o.type == "MESH"]
    lights = [o for o in coll.objects if o.type == "LIGHT"]
    verts = sum(len(o.data.vertices) for o in meshes)
    polys = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {OUT_BLEND} | meshes={len(meshes)}, lights={len(lights)}, verts={verts}, polys={polys}, images={len(bpy.data.images)}")


if __name__ == "__main__":
    main()
