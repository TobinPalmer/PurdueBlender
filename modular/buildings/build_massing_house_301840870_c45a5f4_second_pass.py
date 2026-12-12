"""Second-Pass Modular Builder Orchestrator for Rank 104: Alpha Tau Omega — Gamma Omicron Chapter (Maltese Manor, 314 N. Russell St., NRHP #02000197)."""
from __future__ import annotations

import sys
from pathlib import Path
import bpy

REPO = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO / "audit/massing_house_301840870_c45a5f4/second_pass/scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ato_core import MeshBuilder
from ato_exterior import build_exterior
from ato_addition import build_addition, outline_with_holes, INNER, ZB, Z1, Z2, Z3, Z4, ZR
from ato_interior_f1 import build_interior_f1
from ato_interior_upper import add_interior_lights, build_interior_f2, build_interior_f3
from ato_mats import build_materials
from ato_site import build_site

ASSET_ID = "massing_house_301840870_c45a5f4"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = REPO / f"modular/buildings/{ASSET_ID}.blend"


def clear_scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)
    return scene


def main() -> None:
    scene = clear_scene()
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    mats = build_materials()

    mb_ext = MeshBuilder("ATO_Exterior_Shell", mats)
    mb_trim = MeshBuilder("ATO_Exterior_Trim", mats)
    mb_glass = MeshBuilder("ATO_Exterior_Glass", mats)
    mb_site = MeshBuilder("ATO_Site_Ground", mats)
    mb_foliage = MeshBuilder("ATO_Site_Foliage", mats)
    mb_f1 = MeshBuilder("ATO_Floor1_Main", mats)
    mb_c1 = MeshBuilder("ATO_Floor1_Ceil", mats)
    mb_f2 = MeshBuilder("ATO_Floor2_Main", mats)
    mb_c2 = MeshBuilder("ATO_Floor2_Ceil", mats)
    mb_f3 = MeshBuilder("ATO_Floor3_Main", mats)
    mb_c3 = MeshBuilder("ATO_Floor3_Ceil", mats)

    levels = [ZB,Z1,Z2,Z3,Z4]
    basement = MeshBuilder("ATO_Revive_GardenLevel", mats)
    fourth = MeshBuilder("ATO_Revive_FourthLevel", mats)
    elements = {"ext":mb_ext,"trim":mb_trim,"glass":mb_glass,
                "fB":basement,"f1":mb_f1,"f2":mb_f2,"f3":mb_f3,"f4":fourth}
    build_exterior(elements)
    build_addition(elements)
    for i,(level, floor) in enumerate(zip(levels,(basement,mb_f1,mb_f2,mb_f3,fourth))):
        footprint = INNER if i == 0 else outline_with_holes()
        floor.add_quad_3d_thick([(u,v,level-.19) for u,v in footprint],.19,"paint_white")
        # two stair cores are provisioned in the modeled plates.
        end = next(iter(levels[i+1:]), None)
        if end is not None:
            for left,right,near,far in [(1.45,4.82,-8.66,-5.94),(8.05,11.46,14.8,17.15)]:
                cut=(near+far)/2
                landing_height=(level+end)/2
                for a,b,c,d,lo,hi in [(left+.24,right-.85,near,cut,level,landing_height),
                                      (right-.85,left+.24,cut,far,landing_height,end)]:
                    for j in range(9):
                        x0=a+(b-a)*j/9
                        x1=a+(b-a)*(j+1)/9
                        z=lo+(hi-lo)*(j+1)/9
                        floor.add_box_uv(min(x0,x1),max(x0,x1),c+.035,d-.035,z-.14,z,"oak_dark")
                floor.add_box_uv(right-.85,right,near,far,landing_height-.18,landing_height,"oak_dark")

    build_site(mb_site, mb_foliage)
    historical = MeshBuilder("ATO_Manor_Floor1",mats)
    build_interior_f1(historical, mb_c1)
    from ato_core import ORIGIN_X, ORIGIN_Y, COS_T, SIN_T
    import bmesh
    def in_manor(vertex):
        x,y=vertex.co.x-ORIGIN_X,vertex.co.y-ORIGIN_Y
        u,v=x*COS_T+y*SIN_T,-x*SIN_T+y*COS_T
        return -9.68<=u<=5.65 and -5.54<=v<=18.81
    for builder in (historical,mb_c1):
        bmesh.ops.delete(builder.bm,geom=[face for face in builder.bm.faces if not all(in_manor(v) for v in face.verts)],context="FACES")

    build_interior_f2(mb_f2, mb_c2)
    build_interior_f3(mb_f3, mb_c3)

    for mb in (mb_ext, mb_trim, mb_glass, mb_site, mb_foliage, mb_f1, mb_c1, mb_f2, mb_c2, mb_f3, mb_c3, historical, basement, fourth):
        mb.build_object(coll, root)

    add_interior_lights(coll, root)

    bpy.ops.file.pack_all()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    size_mb = OUT_BLEND.stat().st_size / (1024 * 1024)
    print(f"Saved {OUT_BLEND} ({size_mb:.2f} MB), objects={len(coll.objects)}")


if __name__ == "__main__":
    main()
