"""Second-pass master builder for Rank 193: Benjamin Harrison Hall (benjamin_harrison_hall)."""
import sys
from pathlib import Path
import bpy

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "audit" / "benjamin_harrison_hall" / "second_pass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from harr_core import MeshBuilder, build_materials
from harr_exterior import build_exterior
from harr_interior_f1 import build_interior_f1
from harr_interior_towers import build_interior_towers

BLEND_OUT = REPO_ROOT / "modular" / "buildings" / "benjamin_harrison_hall.blend"


def _add_area_light(col, parent, name, loc, energy, size_x, size_y, color=(1.0, 0.96, 0.90)):
    """Add invisible native Cycles AREA ceiling luminaire (visible_camera=False, never renders as floating panel!)."""
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.energy = energy
    ld.size = size_x
    ld.size_y = size_y
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (0.0, 0.0, 0.0)  # points straight -Z downward
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    col.objects.link(lo)
    lo.parent = parent
    return lo


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new("Building_benjamin_harrison_hall")
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    col = bpy.data.collections.new("Asset_benjamin_harrison_hall")
    scene.collection.children.link(col)

    root = bpy.data.objects.new("AssetRoot_benjamin_harrison_hall", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    mats = build_materials()

    # Build Exterior & Site Mesh
    mb_ext = MeshBuilder("HARR_Exterior_Architecture")
    build_exterior(mb_ext)
    obj_ext = mb_ext.to_object(mats, col, parent=root)

    # Build Interior Commons + 8-Story Towers Mesh
    mb_int = MeshBuilder("HARR_Interior_Architecture")
    build_interior_f1(mb_int)
    build_interior_towers(mb_int)
    obj_int = mb_int.to_object(mats, col, parent=root)

    # Native Invisible Cycles AREA Ceiling Lights across all 1F & Floor 3 Showcase Rooms!
    light_specs = [
        # 1F Main Lobby & NE Vestibule
        ("HARR_L_Lobby_NW",       ( 13.0,  14.5, 5.42), 680, 3.2, 2.2),
        ("HARR_L_Lobby_NE",       ( 22.0,  14.5, 5.42), 680, 3.2, 2.2),
        ("HARR_L_Lobby_S",        ( 20.5,   7.8, 5.42), 680, 3.6, 2.4),
        ("HARR_L_Vestibule_NE",   ( 19.0,  24.5, 4.10), 420, 3.0, 2.2),
        ("HARR_L_NT_GroundFoyer", ( 19.2,  33.2, 2.90), 380, 3.2, 2.0),
        ("HARR_L_ST_GroundFoyer", ( 19.2, -33.2, 2.90), 380, 3.2, 2.0),
        # 1F Harrison Grille Cafe & Dining
        ("HARR_L_Grille_Counter", ( 11.5,  -3.8, 5.42), 650, 3.0, 3.2),
        ("HARR_L_Grille_DiningN", ( 20.5,  -4.5, 5.42), 650, 3.6, 2.6),
        ("HARR_L_Grille_DiningS", ( 20.5, -13.5, 5.42), 650, 3.6, 2.6),
        # 1F Cavalier Club Rec Lounge
        ("HARR_L_Rec_TV",         (  2.5,  -6.5, 5.42), 620, 3.2, 2.4),
        ("HARR_L_Rec_Billiards",  ( -7.8, -11.5, 5.42), 680, 3.8, 3.2),
        # 1F Quiet Study Commons & Music Room
        ("HARR_L_Study_W",        ( -6.5,   8.0, 5.42), 650, 3.6, 3.2),
        ("HARR_L_Study_E",        (  1.5,   8.5, 5.42), 650, 3.6, 3.2),
        # 1F Central Laundry, Kitchenette & ADA Restroom
        ("HARR_L_Laundry",        (-18.5,   2.2, 5.42), 620, 3.2, 3.0),
        ("HARR_L_Kitchenette",    (-18.5, -11.5, 5.42), 600, 3.2, 3.0),
        ("HARR_L_Restroom_1F",    (-19.0,  13.8, 5.42), 680, 3.6, 3.0),
        # North Tower Floor 3 Showcase Rooms (Z = 5.75..8.05)
        ("HARR_L_F3_Corridor_W",  ( -6.0,  36.85, 7.98), 260, 4.0, 1.0),
        ("HARR_L_F3_Corridor_C",  (  6.0,  36.85, 7.98), 280, 4.0, 1.0),
        ("HARR_L_F3_Corridor_E",  ( 16.0,  36.85, 7.98), 260, 4.0, 1.0),
        ("HARR_L_F3_Corridor_Far",( 26.0,  36.85, 7.98), 260, 4.0, 1.0),
        ("HARR_L_F3_Stair_E",     ( 33.5,  36.85, 7.98), 280, 2.4, 1.8),
        ("HARR_L_F3_Dorm_N314",   (  1.2,  40.40, 7.98), 240, 1.8, 1.8),
        ("HARR_L_F3_Dorm_N316",   (  5.3,  40.40, 7.98), 240, 1.8, 1.8),
        ("HARR_L_F3_Dorm_N318",   (  9.4,  40.40, 7.98), 240, 1.8, 1.8),
        ("HARR_L_F3_Dorm_N313",   (  1.2,  33.30, 7.98), 240, 1.8, 1.8),
        ("HARR_L_F3_Dorm_N315",   (  5.3,  33.30, 7.98), 240, 1.8, 1.8),
        ("HARR_L_F3_Lounge",      ( 19.8,  33.30, 7.98), 360, 3.2, 1.8),
        ("HARR_L_F3_Restroom",    ( -9.0,  40.40, 7.98), 360, 3.0, 1.8),
    ]
    for nm, loc, en, sx, sy in light_specs:
        _add_area_light(col, root, nm, loc, en, sx, sy)

    # Verify zero unpacked images & zero cameras/fonts before save
    bpy.ops.file.pack_all()
    unpacked = [img.name for img in bpy.data.images if img.packed_file is None]
    assert not unpacked, f"Unpacked images: {unpacked}"
    assert len(bpy.data.cameras) == 0, "Cameras leaked!"
    assert len(bpy.data.fonts) == 0, "Fonts leaked!"

    scene.render.engine = "CYCLES"
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT), compress=True)
    verts = len(obj_ext.data.vertices) + len(obj_int.data.vertices)
    faces = len(obj_ext.data.polygons) + len(obj_int.data.polygons)
    print(f"Saved {BLEND_OUT}")
    print(f"  Scene={scene.name} Collection={col.name} Root={root.name}")
    print(f"  Meshes=2 Lights={len(light_specs)} Verts={verts} Faces={faces} Images={len(bpy.data.images)} Unpacked=0")


if __name__ == "__main__":
    main()
