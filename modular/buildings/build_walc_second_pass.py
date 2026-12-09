"""Wilmeth Active Learning Center (WALC) second-pass rebuild: exterior shell AND interior (r02 modular).

Run headless on the saved library, which it edits in place and saves:
    blender -b modular/buildings/walc.blend --python modular/buildings/build_walc_second_pass.py

Preserves Asset_walc / AssetRoot_walc and manifest local origin (Placement_walc = [28.930, -1.220, 0.0]).
Modular implementation lives in audit/walc/second_pass/walc_pkg/.
"""
import os
import sys
import bpy

# Ensure audit/walc/second_pass is on sys.path regardless of CWD
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_SCRIPT_DIR, "..", ".."))
_PKG_PARENT = os.path.join(_REPO_ROOT, "audit", "walc", "second_pass")
if _PKG_PARENT not in sys.path:
    sys.path.insert(0, _PKG_PARENT)

from walc_pkg.walc_geom import COLL, ROOT, MB
from walc_pkg.walc_materials import build_materials
from walc_pkg.walc_exterior import exterior_walls, west_range, name_letters
from walc_pkg.walc_roof import roofs
from walc_pkg.walc_interior_atrium import (
    build_floors_and_columns,
    build_atrium_features,
    build_reading_room,
    build_west_commons_l1,
    build_l3_walkway,
)
from walc_pkg.walc_interior_rooms import build_rooms_and_stairs


def main():
    root = bpy.data.objects[ROOT]
    for ob in list(bpy.data.objects):
        if ob.name != ROOT:
            bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name != COLL and not c.all_objects:
            bpy.data.collections.remove(c)
    for coll in (bpy.data.curves, bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.node_groups):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)

    M = build_materials()
    print("[WALC] Materials built", flush=True)
    mb = MB()

    # Exterior shell, west reading-room range, and watertight roofs
    exterior_walls(mb)
    mb.build("WALC_SP_Walls", M, root)
    print("[WALC] Exterior walls built", flush=True)

    west_range(mb)
    mb.build("WALC_SP_WestRange", M, root)
    print("[WALC] West range built", flush=True)

    roofs(mb)
    mb.build("WALC_SP_Roofs", M, root)
    print("[WALC] Roofs built", flush=True)

    # Interior structural slabs, columns, signature spaces, and floor-plan rooms
    build_floors_and_columns(mb)
    build_atrium_features(mb)
    build_reading_room(mb)
    build_west_commons_l1(mb)
    build_l3_walkway(mb)
    build_rooms_and_stairs(mb)
    print("[WALC] Interior geometry accumulated, building meshes...", flush=True)
    mb.build("WALC_SP_Interior", M, root)
    print("[WALC] Interior meshes built", flush=True)

    name_letters(M, root)

    # Purge unused orphan datablocks and verify all packed image filepaths remain project-relative
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    for img in bpy.data.images:
        if img.packed_file and not img.filepath.startswith("//"):
            img.filepath = f"//../../audit/walc/second_pass/textures/{os.path.basename(img.filepath)}"

    bpy.ops.wm.save_mainfile()
    print("WALC_SP_DONE", len(bpy.data.collections[COLL].objects), "objects,", len(bpy.data.images), "packed images")


if __name__ == "__main__":
    main()
