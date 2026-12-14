"""Second-pass master builder for Rank 94: Honors College and Residences South (massing_honors_college_and_residences_south_c663781, HCRS).

STRICT MANIFEST CONTRACT:
- id = massing_honors_college_and_residences_south_c663781
- kind = massing (WORLD campus coordinates, identity placement transform)
- scene = Building_massing_honors_college_and_residences_south_c663781
- collection = Asset_massing_honors_college_and_residences_south_c663781
- root_empty = AssetRoot_massing_honors_college_and_residences_south_c663781 at (0.0, 0.0, 0.0)
"""
import os, sys
import bpy

ROOT_WIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", "massing_honors_college_and_residences_south_c663781", "second_pass", "scripts")
OUT_BLEND = os.path.join(ROOT_WIN, "modular", "buildings", "massing_honors_college_and_residences_south_c663781.blend")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from hcrs_core import MeshBuilder, build_materials, to_world
from hcrs_exterior import build_exterior_shell, build_roof_assembly, build_site_grounds
from hcrs_interior_l1 import build_interior_l1
from hcrs_interior_upper import build_interior_l2


def add_interior_area_light(col, root, name, u, v, z, sx, sy, energy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = to_world(u, v, z)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    col.objects.link(lo)
    lo.parent = root
    return lo


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Building_massing_honors_college_and_residences_south_c663781"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    col = bpy.data.collections.new("Asset_massing_honors_college_and_residences_south_c663781")
    scene.collection.children.link(col)
    root = bpy.data.objects.new("AssetRoot_massing_honors_college_and_residences_south_c663781", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    # 6 Clean Semantic Meshes enabling crisp L1 Academic, L2 Residential & 3D Oblique Cutaways!
    mb_ext  = MeshBuilder("HCRS_Exterior_Shell", mats)
    mb_roof = MeshBuilder("HCRS_Roof_Assembly", mats)
    mb_site = MeshBuilder("HCRS_Site", mats)
    mb_l1   = MeshBuilder("HCRS_Interior_L1", mats)
    mb_l2   = MeshBuilder("HCRS_Interior_L2", mats)
    mb_up   = MeshBuilder("HCRS_Interior_L3_L6", mats)

    build_exterior_shell(mb_ext)
    build_roof_assembly(mb_roof)
    build_site_grounds(mb_site)
    build_interior_l1(mb_l1, mb_l2)
    build_interior_l2(mb_l2, mb_up)

    objs = [
        mb_ext.finalize(col, root),
        mb_roof.finalize(col, root),
        mb_site.finalize(col, root),
        mb_l1.finalize(col, root),
        mb_l2.finalize(col, root),
        mb_up.finalize(col, root),
    ]

    # 24 Camera-, Glossy- & Transmission-Invisible Native Cycles AREA Lights
    lights = [
        # Floor 1 Academic Podium
        ("HCRS_Light_L1_LobbyN",     -2.4,  41.5, 3.85, 5.0, 4.5, 480, (1.0, 0.96, 0.89)),
        ("HCRS_Light_L1_LobbyS",     -2.0,  34.5, 3.85, 6.0, 4.0, 520, (1.0, 0.96, 0.89)),
        ("HCRS_Light_L1_ReadingW",   -7.5,  24.5, 3.85, 5.5, 5.5, 580, (1.0, 0.92, 0.80)),
        ("HCRS_Light_L1_ReadingE",    3.2,  24.5, 3.85, 5.5, 5.5, 520, (1.0, 0.95, 0.88)),
        ("HCRS_Light_L1_StudyS",      0.0,   6.5, 3.85, 6.0, 4.5, 460, (0.98, 0.98, 1.0)),
        ("HCRS_Light_L1_StudyN",      0.0,  13.2, 3.85, 6.0, 4.5, 460, (0.98, 0.98, 1.0)),
        ("HCRS_Light_L1_Restroom",    9.8,   4.8, 3.85, 3.2, 4.2, 360, (0.98, 0.99, 1.0)),
        ("HCRS_Light_L1_Seminar",    -2.8,  -8.8, 3.85, 5.5, 7.5, 520, (0.99, 0.98, 0.95)),
        ("HCRS_Light_L1_Collab",      6.8,  -7.5, 3.85, 5.0, 7.5, 520, (0.98, 0.98, 1.0)),
        ("HCRS_Light_L1_STEAM",      -2.8, -24.5, 3.85, 5.5, 6.5, 480, (0.98, 0.98, 1.0)),
        ("HCRS_Light_L1_Faculty",     7.2, -24.5, 3.85, 5.5, 6.5, 460, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L1_ClassroomS",  2.4, -40.0, 3.85, 6.5, 5.5, 580, (1.0, 0.95, 0.88)),
        ("HCRS_Light_L1_ClassroomN",  2.4, -34.2, 3.85, 6.5, 4.5, 540, (1.0, 0.95, 0.88)),
        # Floor 2 Showcase Residential Pods & Glazed Lounges
        ("HCRS_Light_L2_MWLounge",   -4.5,  -2.0, 7.25, 5.5, 4.5, 480, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L2_SWLounge",   -4.5, -29.2, 7.25, 5.5, 4.5, 420, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L2_NELounge",    5.2,  14.8, 7.25, 4.2, 4.2, 420, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L2_Kitchen",     6.8, -15.2, 7.25, 4.2, 3.8, 440, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L2_DormEast1",   8.0,  -9.4, 7.25, 4.8, 4.2, 440, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L2_DormEast2",   8.0, -21.5, 7.25, 4.8, 4.2, 380, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L2_DormWest1",  -3.6, -14.8, 7.25, 4.8, 4.2, 380, (1.0, 0.96, 0.90)),
        ("HCRS_Light_L2_CorrS",       2.1, -24.0, 7.25, 2.2, 9.0, 560, (1.0, 0.95, 0.86)),
        ("HCRS_Light_L2_CorrM",       2.1,  -6.0, 7.25, 2.2, 9.0, 560, (1.0, 0.95, 0.86)),
        ("HCRS_Light_L2_CorrN",      -2.4,  28.0, 7.25, 2.2, 9.0, 560, (1.0, 0.95, 0.86)),
        # Upper Glazed Tower Warm Accent Glow (L3-L5 exterior night/day warmth!)
        ("HCRS_Light_L4_MWLounge",   -4.5,  -2.0, 13.8, 5.0, 4.0, 420, (1.0, 0.95, 0.88)),
    ]
    for nm, u, v, z, sx, sy, en, col_rgb in lights:
        add_interior_area_light(col, root, nm, u, v, z, sx, sy, en, col_rgb)

    bpy.ops.file.pack_all()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    total_v = sum(len(o.data.vertices) for o in objs)
    total_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND} | Meshes={len(objs)} | Verts={total_v} | Faces={total_f} | Lights={len(lights)} | Images={len(bpy.data.images)}", flush=True)


if __name__ == "__main__":
    main()
