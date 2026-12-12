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

    # Photo-derived Revive units in the south/east wings. Unit demising lines
    # and circulation dimensions are representative pending the actual plans.
    from ato_furn_revive import kitchen_run, track_sofa, accent_chair, coffee_table
    from ato_furn_revive import tv_console, dresser, tub_bath, round_table, stacked_wd
    from ato_core import uv_to_world
    modern = MeshBuilder("ATO_Revive_Units",mats)

    for floor in (Z1,Z2,Z3,Z4):
        top=floor+2.67
        def box(a,b,c,d,z0,z1,m):
            modern.add_box_uv(a,b,c,d,floor+z0,floor+z1,m)
        def wall_with_door(x0,x1,y,u):
            box(x0,u-.47,y-.075,y+.075,0,2.67,"paint_white")
            box(u+.47,x1,y-.075,y+.075,0,2.67,"paint_white")
            box(u-.47,u+.47,y-.075,y+.075,2.12,2.67,"paint_white")
            box(u-.47,u+.47,y+.04,y+.077,0,2.10,"oak_dark")
            box(u+.22,u+.38,y-.01,y+.13,1.01,1.04,"stainless_brushed")

        for left,right,door in ((-21.93,-14.8,-19.15),(-14.8,-8.1,-12.45),(-8.1,-1.6,-6.5),
                                 (-1.6,4.2,-.22),(4.2,11.48,7.1)):
            w=right-left
            box(left,right,-18.25,-11.3,.001,.018,"lvp_grey")
            # The first unit meets the existing west façade, which already
            # has a shaped internal liner around every window.
            if left>-21.9:
                box(left,left+.12,-17.85,-11.38,.001,2.67,"paint_white")
            wall_with_door(left,right,-11.32,door)
            box(left,right,-18.25,-11.37,2.67,2.74,"paint_white")
            corner=right>11
            living=left+1.4 if not corner else 8.74
            kitchen=left+.38 if not corner else 7.19
            kitchen_run(modern,kitchen,-12.0,floor+.018,0,length=min(3.6,w-1.2))
            track_sofa(modern,living,-17.55,floor+.018,0,length=1.80)
            coffee_table(modern,living,-16.15,floor+.018,0)
            tv_console(modern,living,-14.9,floor+.018,2,width=1.20)
            round_table(modern,living+1.15,-13.9,floor+.018,chairs=3)
            # The corner apartment's bathroom belongs inside the unit so
            # the east windows remain clear. Exact plans are unavailable.
            bath_left,bath_right=(left+.11,left+2.86) if corner else (right-2.84,right-.10)
            for x in (bath_left,bath_right):
                box(x-.05,x+.05,-18.22,-15.08,0,2.67,"paint_grey")
            box(bath_left,bath_right,-15.10,-15.01,2.12,2.67,"paint_white")
            box(bath_left,bath_left+.44,-15.1,-15.01,0,2.12,"paint_white")
            box(bath_left+1.45,bath_right,-15.1,-15.01,0,2.12,"paint_white")
            box(bath_left+.45,bath_left+1.43,-15.084,-15.037,0,2.1,"oak_dark")
            tub_bath(modern,bath_left+.06,bath_right-.05,-18.16,-15.19,floor+.018)
        box(-21.93,11.48,-11.24,-9.10,.001,.017,"carpet_tile")
        box(-21.93,11.48,-11.25,-9.08,2.67,2.74,"paint_white")
        for y0,y1 in ((-6.25,0.0),(0.0,6.7),(6.7,13.95)):
            box(8.05,11.43,y0,y1,.001,.016,"lvp_grey")
            box(8.05,11.02,y0,y0+.12,.001,2.67,"paint_white")
            box(8.01,8.13,y0,y0+1.11,2.11,2.67,"paint_white")
            box(8.01,8.13,y0+1.11,y1,.001,2.67,"paint_white")
            box(8.07,8.117,y0+.13,y0+1.1,0,2.1,"oak_dark")
            u,v=9.83,y1-1.77
            box(u-.74,u+.74,v-.99,v+.99,.14,.40,"walnut_furn")
            box(u-.70,u+.70,v-.95,v+.95,.40,.56,"paint_white")
            box(u-.70,u+.70,v-.44,v+.93,.56,.60,"fabric_grey")
            box(u-.67,u-.05,v-.91,v-.48,.58,.685,"porcelain_white")
            box(u+.05,u+.67,v-.91,v-.48,.58,.685,"porcelain_white")
            dresser(modern,11.10,y0+2.03,floor+.018,1,width=1.0)
        for u,v,energy in [(-18.7,-15.3,95),(-12.4,-15.3,95),(-5.1,-15.3,95),(1.1,-15.3,95),
                           (8.1,-15.3,95),(-17,-10.2,65),(-6,-10.2,65),(4.8,-10.2,65),
                           (9.9,-3.05,66),(9.9,3.45,66),(9.9,10.12,66)]:
            panel=bpy.data.lights.new("ATO_Revive_Ceiling_Panel","AREA")
            panel.energy,panel.size,panel.color=energy,1.03,(1,.94,.85)
            lamp=bpy.data.objects.new(panel.name,panel)
            coll.objects.link(lamp)
            lamp.parent=root
            lamp.location=uv_to_world(u,v,top-.065)
            lamp.visible_camera=False
            lamp.visible_glossy=False
            lamp.visible_transmission=False
    modern.build_object(coll,root)

    bpy.ops.file.pack_all()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    size_mb = OUT_BLEND.stat().st_size / (1024 * 1024)
    print(f"Saved {OUT_BLEND} ({size_mb:.2f} MB), objects={len(coll.objects)}")


if __name__ == "__main__":
    main()
