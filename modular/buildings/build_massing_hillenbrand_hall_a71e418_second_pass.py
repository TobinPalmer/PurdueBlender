"""Second-Pass Exterior + Interior Builder for Rank 185: Hillenbrand Hall
(`massing_hillenbrand_hall_a71e418`, `kind = massing`, world campus coordinates).

Imports modular sub-builders from:
  audit/massing_hillenbrand_hall_a71e418/second_pass/scripts/
    - hill_core.py
    - hill_mats.py
    - hill_exterior.py
    - hill_site_ext.py
    - hill_interior_dining_lobby.py
    - hill_interior_towers.py
"""
import os
import sys
import bpy

BASE = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
if not os.path.exists(BASE):
    BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"

SCRIPTS_DIR = os.path.join(BASE, "audit", "massing_hillenbrand_hall_a71e418", "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from hill_core import MeshBuilder
from hill_mats import build_all_materials
from hill_exterior import build_exterior_architecture
from hill_site_ext import build_exterior_site
from hill_interior_dining_lobby import build_interior_dining_and_lobby
from hill_interior_towers import build_interior_towers

ASSET_ID = "massing_hillenbrand_hall_a71e418"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join(BASE, "modular", "buildings", f"{ASSET_ID}.blend")


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = sc
    for s in list(bpy.data.scenes):
        if s != sc:
            bpy.data.scenes.remove(s)
    # Remove any default orphan collections/cameras/lights
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    coll = bpy.data.collections.new(COLL_NAME)
    sc.collection.children.link(coll)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.view_settings.view_transform = "AgX"
    return sc, coll


def build():
    sc, coll = reset_scene()
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    mats = build_all_materials()

    # 1. Exterior Architectural Shell (Twin 8-story L-Towers, 4 Octagonal Pavilions, NE Connector, SW Diagonal Bar)
    mb_ext = MeshBuilder("HILL_Exterior_Shell", mats)
    build_exterior_architecture(mb_ext)
    mb_ext.finalize(coll, root)

    # 2. Exterior 3D Signage, Circular Courtyard Plazas, Bollards, Benches, Organic Shrubs & Birch Trees
    mb_site = MeshBuilder("HILL_Site_Plazas_Foliage", mats)
    build_exterior_site(mb_site)
    mb_site.finalize(coll, root)

    # 3. 1F Interior: Hillenbrand Dining Court (3 Octagons + Servery + Kitchen) + South Rotunda + 45-deg Diagonal Gallery
    mb_dl = MeshBuilder("HILL_Interior_Dining_Lobby", mats)
    build_interior_dining_and_lobby(mb_dl, coll, root)
    mb_dl.finalize(coll, root)

    # 4. Twin 8-Story Tower Interiors (1F Fireplace Living Room & Billiards, Kitchenette, 2F Showcase Suites + Bath, 3F-8F)
    mb_tw = MeshBuilder("HILL_Interior_Towers", mats)
    build_interior_towers(mb_tw, coll, root)
    mb_tw.finalize(coll, root)

    # Pack all RGBA textures into .blend & purge unused orphan data
    bpy.ops.file.pack_all()
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for item in list(block):
            if item.users == 0:
                block.remove(item)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    # Summary stats
    meshes = [o for o in coll.objects if o.type == "MESH"]
    lights = [o for o in coll.objects if o.type == "LIGHT"]
    v_cnt = sum(len(o.data.vertices) for o in meshes)
    f_cnt = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {OUT_BLEND}")
    print(f"SUMMARY: meshes={len(meshes)} verts={v_cnt} faces={f_cnt} lights={len(lights)} images={len(bpy.data.images)}")


if __name__ == "__main__":
    build()
