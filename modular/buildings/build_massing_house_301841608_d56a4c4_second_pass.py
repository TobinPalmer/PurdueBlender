"""Top-level Second-Pass Museum-Grade Exterior + Interior Builder for Rank 203:
Alpha Gamma Delta — Beta Xi Chapter (`massing_house_301841608_d56a4c4`, 1010 David Ross Rd, GIS FID 757).
Manifest contract:
  id = massing_house_301841608_d56a4c4 | kind = massing (WORLD campus coordinates)
  scene = Building_massing_house_301841608_d56a4c4
  collection = Asset_massing_house_301841608_d56a4c4
"""
import os
import sys
import bpy

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BID = "massing_house_301841608_d56a4c4"
SCRIPTS_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from agd_core import BLEND_OUT, F_TH, Z_L2, build_materials, f_xy
from agd_exterior import build_exterior
from agd_interior import build_interior


def _add_area_light(name, loc, sx, sy, energy, color, coll, rz=F_TH):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (0.0, 0.0, rz)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_diffuse = True
    coll.objects.link(lo)
    return lo


def add_interior_lighting(coll):
    WARM = (1.0, 0.93, 0.82)
    NEUT = (1.0, 0.97, 0.92)
    COOL = (0.95, 0.98, 1.0)
    idx = 0

    def put(u, v, z, su, sv, e, c):
        nonlocal idx
        idx += 1
        x, y = f_xy(u, v)
        _add_area_light(f"AGD_Light_{idx:03d}", (x, y, z), su, sv, e, c, coll)

    # Level 1 Rooms (centered strictly clear of all interior walls!)
    z1 = 3.25
    put(10.75, 2.8, 6.20, 3.0, 3.0, 420, WARM)   # 2-Story Grand Foyer & Purpose Mural!
    put(10.75, 6.8, 3.25, 2.8, 2.4, 240, WARM)   # Grand Stairwell Lower Landing
    put(4.2, 4.6, z1, 4.2, 4.4, 380, WARM)       # Formal Fireplace & Grand Piano Parlor
    put(18.3, -1.8, 3.65, 5.2, 2.2, 260, WARM)   # Sunlit SW Red-Chair Parlor
    put(18.3, 4.6, z1, 4.8, 4.2, 340, WARM)      # Second Formal Sitting Lounge
    put(28.2, 2.5, z1, 4.8, 4.8, 360, WARM)      # Chapter Dining Hall South
    put(28.2, 9.8, z1, 4.8, 4.8, 360, WARM)      # Chapter Dining Hall North
    put(19.2, 12.2, z1, 4.2, 3.6, 320, COOL)     # Commercial Sorority Kitchen
    put(17.0, 21.2, z1, 5.2, 4.8, 360, NEUT)     # Academic Study Library
    put(8.8, 19.5, z1, 2.2, 4.0, 220, WARM)      # North Hallway outside Study Library (eliminates dark open doorway!)
    put(25.2, 32.8, z1, 3.6, 3.4, 240, WARM)     # House Director Suite (NE Wing)
    put(7.7, 12.2, z1, 3.2, 3.2, 240, COOL)      # 1F Tiled ADA Guest Restroom

    # Level 2 Suites, Lounge, Corridors & 2F Communal Bath (centered strictly inside room bounds!)
    z2 = Z_L2 + 2.52
    put(2.4, 2.5, z2, 2.0, 2.4, 150, WARM)       # 2F Front Suite West 1
    put(6.2, 2.5, z2, 2.0, 2.4, 150, WARM)       # 2F Front Suite West 2
    put(18.2, 2.5, z2, 4.6, 2.4, 260, WARM)      # 2F Sisterhood TV & Study Lounge
    put(25.6, 1.4, z2, 2.4, 3.0, 170, WARM)      # 2F SE Front Suite 1
    put(30.4, 1.4, z2, 2.4, 3.0, 170, WARM)      # 2F SE Front Suite 2
    put(28.8, 8.6, z2, 3.4, 2.2, 180, WARM)      # 2F SE Rear Suite 1
    put(28.8, 12.8, z2, 3.4, 2.2, 180, WARM)     # 2F SE Rear Suite 2
    put(15.5, 9.0, z2, 2.2, 2.4, 140, WARM)      # 2F Central Suite 1
    put(20.4, 9.0, z2, 2.2, 2.4, 140, WARM)      # 2F Central Suite 2
    put(15.5, 18.4, z2, 2.2, 2.4, 140, WARM)     # 2F North Suite 1
    put(20.4, 18.4, z2, 2.2, 2.4, 140, WARM)     # 2F North Suite 2
    put(17.5, 5.6, z2, 6.0, 1.1, 160, NEUT)      # 2F Main Hallway
    put(11.7, 16.0, z2, 1.2, 6.0, 150, NEUT)     # 2F North Hallway
    put(7.7, 12.2, z2, 3.2, 3.2, 240, COOL)      # 2F Communal Sorority Bathroom (stacked above 1F Bath!)
    put(25.2, 32.8, z2, 3.6, 3.6, 220, WARM)     # 2F NE Quiet Study & Reading Room
    return idx


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"Building_{BID}"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"

    coll = bpy.data.collections.new(f"Asset_{BID}")
    scene.collection.children.link(coll)

    print("STAGE 1: build_materials", flush=True)
    M = build_materials()
    print("STAGE 2: build_exterior", flush=True)
    ext_objs = build_exterior(M, coll)
    print("STAGE 3: build_interior", flush=True)
    int_objs = build_interior(M, coll)
    print("STAGE 4: add_interior_lighting", flush=True)
    n_lights = add_interior_lighting(coll)

    print("STAGE 5: pack_all & save", flush=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"BUILT {BID}.blend: ext={len(ext_objs)} int={len(int_objs)} lights={n_lights} mats={len(bpy.data.materials)} imgs={len(bpy.data.images)}", flush=True)


if __name__ == "__main__":
    main()
