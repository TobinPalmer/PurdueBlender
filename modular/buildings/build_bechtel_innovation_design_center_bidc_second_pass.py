"""Second-pass master builder for Rank 84: Bechtel Innovation Design Center (bechtel_innovation_design_center_bidc).

STRICT MANIFEST CONTRACT:
- id = bechtel_innovation_design_center_bidc
- kind = detailed (LOCAL coordinates around (0, 0, 0))
- scene = Scene (preserved exact baseline scene name!)
- collection = Asset_bechtel_innovation_design_center_bidc
- root_empty = AssetRoot_bechtel_innovation_design_center_bidc at (0.0, 0.0, 0.0)
"""
import os, sys, math
import bpy

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", "bechtel_innovation_design_center_bidc", "second_pass", "scripts")
OUT_BLEND = os.path.join(ROOT_WIN, "modular", "buildings", "bechtel_innovation_design_center_bidc.blend")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from bidc_core import MeshBuilder, build_materials
from bidc_exterior import build_exterior_shell, build_roof_assembly
from bidc_interior_f1 import build_interior_f1
from bidc_interior_f2 import build_interior_f2


def add_interior_area_light(col, root, name, loc, size_x, size_y, energy, color=(1.0, 0.96, 0.90), rot=(0.0, 0.0, 0.0)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_x
    ld.size_y = size_y
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = loc
    lo.rotation_euler = rot
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    col.objects.link(lo)
    lo.parent = root
    return lo


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Scene"  # Preserve exact manifest baseline scene name!
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    col = bpy.data.collections.new("Asset_bechtel_innovation_design_center_bidc")
    scene.collection.children.link(col)
    root = bpy.data.objects.new("AssetRoot_bechtel_innovation_design_center_bidc", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    # 4 Clean Semantic Meshes enabling crisp F1, F2 & Section architectural cutaways!
    mb_ext  = MeshBuilder("BIDC_Exterior_Shell", mats)
    mb_roof = MeshBuilder("BIDC_Roof", mats)
    mb_f1   = MeshBuilder("BIDC_Interior_F1", mats)
    mb_f2   = MeshBuilder("BIDC_Interior_F2_And_Ceils", mats)

    build_exterior_shell(mb_ext)
    build_roof_assembly(mb_roof)
    build_interior_f1(mb_f1, mb_f2)
    build_interior_f2(mb_f2, mb_roof)

    objs = [
        mb_ext.finalize(col, root),
        mb_roof.finalize(col, root),
        mb_f1.finalize(col, root),
        mb_f2.finalize(col, root),
    ]

    # 22 Native Camera-, Glossy- & Transmission-Invisible Cycles AREA Interior Lights
    lights = [
        # Floor 1
        ("BIDC_Light_F1_Vestibule", (-14.6, -14.6, 3.40), 2.4, 2.4, 160, (1.0, 0.96, 0.90)),
        ("BIDC_Light_F1_GalleryW",  ( -7.8, -12.8, 3.85), 5.0, 2.4, 340, (1.0, 0.96, 0.90)),
        ("BIDC_Light_F1_GalleryE",  (  4.0, -12.8, 3.85), 5.0, 2.4, 340, (1.0, 0.96, 0.90)),
        ("BIDC_Light_F1_ShopSW",    (-12.2,  -4.2, 3.85), 5.0, 4.5, 420, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F1_ShopNW",    (-12.2,   2.2, 3.85), 5.0, 4.0, 440, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F1_OpsDesk",   (  2.2,  -0.2, 3.85), 3.4, 3.2, 300, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F1_HotWork",   (  7.6,   6.2, 3.85), 4.2, 3.8, 360, (1.0, 0.97, 0.92)),
        ("BIDC_Light_F1_HighBayW",  (-11.5,  10.8, 8.60), 5.5, 4.5, 680, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F1_HighBayE",  ( -3.5,  10.8, 8.60), 5.5, 4.5, 640, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F1_Receiving", ( 13.8,  12.2, 3.85), 3.6, 3.6, 280, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F1_Conf122",   ( 14.3,  -9.0, 3.85), 3.6, 5.2, 360, (1.0, 0.96, 0.90)),
        ("BIDC_Light_F1_Restroom",  ( 14.2,  -0.5, 3.85), 3.4, 3.8, 300, (0.98, 0.99, 1.0)),
        # Floor 2 & Central Skylight Atrium
        ("BIDC_Light_F2_Atrium",    ( -0.8,  -5.2, 8.90), 6.2, 4.4, 620, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F2_GalleryW",  (-11.4, -12.4, 7.80), 5.4, 2.8, 380, (1.0, 0.96, 0.90)),
        ("BIDC_Light_F2_GalleryE",  (  1.2, -12.4, 7.80), 5.8, 2.8, 380, (1.0, 0.96, 0.90)),
        ("BIDC_Light_F2_StudioS",   (-11.8,  -4.6, 7.80), 5.2, 4.0, 480, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F2_StudioN",   (-11.8,   1.6, 7.80), 5.2, 4.0, 480, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F2_Bridge",    ( -1.2,   2.2, 8.20), 4.8, 3.4, 380, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F2_Cafe221",   (  8.0,  -5.0, 8.10), 4.4, 4.0, 380, (1.0, 0.95, 0.88)),
        ("BIDC_Light_F2_Lab229",    (  7.9,   8.6, 8.10), 4.4, 6.2, 460, (0.98, 0.98, 1.0)),
        ("BIDC_Light_F2_Ops222",    ( 14.3,  -9.2, 8.10), 3.8, 5.2, 360, (1.0, 0.96, 0.90)),
        ("BIDC_Light_F2_Restroom",  ( 14.2,  -0.5, 8.10), 3.4, 3.8, 300, (0.98, 0.99, 1.0)),
    ]
    for nm, loc, sx, sy, en, col_rgb in lights:
        add_interior_area_light(col, root, nm, loc, sx, sy, en, col_rgb)

    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    total_v = sum(len(o.data.vertices) for o in objs)
    total_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND} | Meshes={len(objs)} | Verts={total_v} | Faces={total_f} | Lights={len(lights)} | Images={len(bpy.data.images)}", flush=True)


if __name__ == "__main__":
    main()
