"""Second-Pass Museum-Grade Builder for Rank 207: Northwest Chiller Plant (northwest_chiller_plant, NWCP, 1254 3rd St)."""
import os, sys
import bpy

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", "northwest_chiller_plant", "second_pass", "scripts")
OUT_BLEND = os.path.join(ROOT_WIN, "modular", "buildings", "northwest_chiller_plant.blend")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from nwcp_core import MeshBuilder, build_materials
from nwcp_exterior import build_exterior_shell, build_curved_roofs
from nwcp_interior_hall import build_chiller_hall
from nwcp_interior_north import build_north_wing_interiors


def add_invisible_area_light(col, root, name, loc, energy, sx, sy, color=(1.0, 0.98, 0.94)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.location = loc
    obj.visible_camera = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    col.objects.link(obj)
    obj.parent = root
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Preserve exact manifest scene name ("Scene") & collection ("Asset_northwest_chiller_plant")
    sc = bpy.context.scene
    sc.name = "Scene"
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"

    col = bpy.data.collections.new("Asset_northwest_chiller_plant")
    sc.collection.children.link(col)
    root = bpy.data.objects.new("AssetRoot_northwest_chiller_plant", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    # 4 clean semantic meshes (NWCP_Roof & NWCP_Interior_Ceilings hidden ONLY in cutaway plans!)
    mb_ext = MeshBuilder("NWCP_Exterior_Shell", mats)
    mb_roof = MeshBuilder("NWCP_Roof", mats)
    mb_int = MeshBuilder("NWCP_Interior_Main", mats)
    mb_ceil = MeshBuilder("NWCP_Interior_Ceilings", mats)

    build_exterior_shell(mb_ext)
    build_curved_roofs(mb_roof)
    build_chiller_hall(mb_int)
    build_north_wing_interiors(mb_int, mb_ceil)

    objs = [
        mb_ext.finalize(col, root),
        mb_roof.finalize(col, root),
        mb_int.finalize(col, root),
        mb_ceil.finalize(col, root),
    ]

    # 26 invisible native Cycles AREA lights cleanly illuminating every bay & room
    lights = [
        # Main High-Bay Chiller Hall (12 high-bay lights matching suspended LED fixtures)
        ("L_Hall_01", (-12.5, -13.5, 6.42), 850, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_02", (-3.5,  -13.5, 6.42), 850, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_03", (5.5,   -13.5, 6.42), 850, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_04", (14.5,  -13.5, 6.42), 850, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_05", (-12.5, -6.5,  6.42), 900, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_06", (-3.5,  -6.5,  6.42), 900, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_07", (5.5,   -6.5,  6.42), 900, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_08", (14.5,  -6.5,  6.42), 900, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_09", (-12.5, 0.5,   6.42), 800, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_10", (-3.5,  0.5,   6.42), 800, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_11", (5.5,   0.5,   6.42), 800, 2.2, 1.4, (0.97, 0.98, 1.0)),
        ("L_Hall_12", (14.5,  0.5,   6.42), 800, 2.2, 1.4, (0.97, 0.98, 1.0)),
        # SCADA Control Room (2), NW Vestibule (1), Restroom & Lockers (2)
        ("L_Ctrl_1",  (-13.8, 14.0,  3.12), 260, 1.8, 1.2, (0.96, 0.98, 1.0)),
        ("L_Ctrl_2",  (-9.8,  14.0,  3.12), 260, 1.8, 1.2, (0.96, 0.98, 1.0)),
        ("L_Vest_1",  (-11.2, 19.6,  3.12), 220, 1.6, 1.0, (1.0, 0.97, 0.92)),
        ("L_Rest_1",  (-14.2, 7.2,   3.12), 250, 1.6, 1.2, (1.0, 0.99, 0.96)),
        ("L_Rest_2",  (-9.8,  7.2,   3.12), 240, 1.6, 1.2, (1.0, 0.99, 0.96)),
        # Switchgear & VFD Room (3), Center Corridor (1)
        ("L_Swgr_1",  (-3.5,  13.2,  3.95), 340, 1.8, 1.2, (0.96, 0.98, 1.0)),
        ("L_Swgr_2",  (-3.5,  17.8,  3.70), 340, 1.8, 1.2, (0.96, 0.98, 1.0)),
        ("L_Corr_1",  (-3.4,  7.2,   4.35), 300, 1.6, 1.2, (0.98, 0.98, 1.0)),
        # Primary/Secondary Pump Bay (4)
        ("L_Pump_1",  (3.2,   7.5,   4.40), 420, 1.8, 1.2, (0.97, 0.99, 1.0)),
        ("L_Pump_2",  (7.8,   7.5,   4.40), 420, 1.8, 1.2, (0.97, 0.99, 1.0)),
        ("L_Pump_3",  (3.2,   11.8,  4.20), 420, 1.8, 1.2, (0.97, 0.99, 1.0)),
        ("L_Pump_4",  (7.8,   11.8,  4.20), 420, 1.8, 1.2, (0.97, 0.99, 1.0)),
        # Maintenance Workshop & Parts Crib (2)
        ("L_Shop_1",  (3.4,   17.6,  3.75), 360, 1.8, 1.2, (0.98, 0.98, 0.95)),
        ("L_Shop_2",  (7.8,   17.6,  3.75), 360, 1.8, 1.2, (0.98, 0.98, 0.95)),
    ]
    for nm, loc, en, sx, sy, col_l in lights:
        add_invisible_area_light(col, root, nm, loc, en, sx, sy, col_l)

    # Pack all 12 TrueType RGBA images and purge any orphans
    bpy.ops.file.pack_all()
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    tv = sum(len(o.data.vertices) for o in objs)
    tf = sum(len(o.data.polygons) for o in objs)
    unp = [i.name for i in bpy.data.images if not i.packed_file]
    print(f"Saved {OUT_BLEND}")
    print(f"  Scene={sc.name} Collection={col.name} Root={root.name}")
    print(f"  Meshes={len(objs)} Lights={len(lights)} Verts={tv} Faces={tf} Images={len(bpy.data.images)} Unpacked={len(unp)}")


if __name__ == "__main__":
    main()
