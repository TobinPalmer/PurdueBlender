"""Evaluate the exact Mathematical Sciences r03 asset using the independent evidence."""
import hashlib
import json
import math
from pathlib import Path
import sys

review_dir = Path(__file__).resolve().parent
asset = Path(sys.argv[1]) if len(sys.argv)>1 else review_dir.parent / "modular/buildings/math_sciences.blend"
base = Path(sys.argv[2]) if len(sys.argv)>2 else review_dir.parent / "audit/math_sciences/second_pass/r03"
sha = hashlib.sha256(asset.read_bytes()).hexdigest()
saved = json.loads((review_dir/"fresh_open.json").read_text())
inspection = json.loads((base/"inspection.json").read_text())
cut_metadata = json.loads((base/"cutaways/cutaways_meta.json").read_text())
review_metadata = json.loads((base/"inside/render_meta.json").read_text())
shell = json.loads((review_dir/"shell_comparison.json").read_text())
assert shell["r03_sha256"] == sha and len(shell["unchanged"]) == 52
assert set(shell["changed"]) == {"MATH_SP_GlazingSupport_Int_Ceiling_Lit", "MATH_SP_GlazingSupport_Int_Wall_Light"}
assert sha == "5b2fc66c6dacbc0372364236841c4bf06b3faced1d9f030fa14aa4d5e5a8c64a"
assert sha == saved["asset_sha256"] == inspection["asset_sha256"] == cut_metadata["sha256"] == review_metadata["sha256"]
assert saved["root_identity"] and saved["collection"] == "Asset_math_sciences"
assert not any(saved[k] for k in ("unrooted_meshes","linked_libraries","unpacked_images","active_175_objects"))
assert len(saved["active_shell_stairs_or_lifts"]) == 4
slabs = saved["floor_probe_world_z_m"]
assert [r["mid_plate"] for r in slabs.values()] == [4.6,8.156,11.712,15.268,18.824,22.38,25.936,29.492,33.31]
assert all(r[k] is None for r in slabs.values() for k in ("south_stair","north_stair_west","north_stair_east"))
assert [r["passenger_lift"] for r in slabs.values()] == [None]*8+[33.31]
assert not saved["f10_objects"]
flights = saved["stair_tread_probe_runs"]
assert len(flights)==3 and all(len(routes)==9 for routes in flights.values())
treads = [z for routes in flights.values() for route in routes for z in route]
assert len(treads)==558 and all(z is not None for z in treads)
assert all(sorted(route)==route and len(set(route))==len(route) for routes in flights.values() for route in routes)
assert [len(xs) for xs in saved["lecture_175_seat_centres_by_row"].values()] == [9,9,12,12,14,15,15,16,16,18,18,19,8]

audit = "audit/math_sciences/second_pass/"
src, ext, close, cuts, own = audit+"sources/",audit+"r03/",audit+"r02/closeups/",audit+"r03/cutaways/",audit+"review_r03/"
prev = audit+"review_r02/"
inside = ext+"inside/"
e = src+"purdue_events_math_east_facade.jpg"
w = "https://www.flickr.com/photos/ataindy/4062109632/"
s = src+"earchives_2616_2007_se_aerial_crop.jpg"
sw = src+"brng_dji_0529_math_sw_crop.jpg"
n = src+"wikimedia_hawkins_hall_2019_nw_crop.jpg"
ortho = src+"indiana_gio_2023_ortho_6in.jpg"
seats = src+"int_math_175_registrar_seating_chart.jpg"
lib = src+"int_f03_library_reopening_2025.jpg"
cad = src+"bot_2022_exhibit_b_f3_plan.jpg"
cad_s = src+"int_f03_cad_plan_south_zoom.jpg"
layout = "research/second_pass/buildings/math_sciences/interior_layout.md"

def criterion(maximum, refs, deductions):
    return {
        "max":maximum,"awarded":round(maximum-math.fsum(d[0] for d in deductions),2),"citations":refs,
        "deductions":[{"points":p,"reason":why,"citations":sources,"reviewed_views":views} for p,why,sources,views in deductions],
    }

exterior = {
    "windows_and_openings":criterion(3,[e,w,cad],[
        (.15,"The paired strips now show differing pane heights and sashes. White aluminum bars read comparably heavy between units, and lighter vision panes and sky reflections are less differentiated than in the photographs.",[e,w],[close+"cu_west_strips.png",ext+"eye_east.png"]),
        (.08,"The north and south window rhythm is credible. Door pocket and core opening depth near the NW vestibule and north connector remain simplified, and the tower north east side-zone return has limited direct photography.",[w,n,e],[close+"cu_north_neck.png",close+"cu_vestibule.png"]),
    ]),
    "signature_architecture":criterion(2.5,[e,w,sw],[
        (.14,"The open breezeway, split north doors and precast columns are now legible. Ground paving seams, canopy edges and the wall and door hardware are reduced compared with the photographed approach.",[e],[prev+"east_breezeway.jpg",close+"cu_east_ground.png"]),
        (.10,"The solid crown and projecting paired pilasters are restored. The close crown still misses the visibly fine vertical screen finish and some coping articulation on the source.",[w,e],[close+"cu_top_west.png",prev+"west_crown.jpg"]),
        (.07,"South service projections gain access detail. Stair, landing and frame hardware remain schematic where visible, with incomplete direct coverage on the dock returns.",[sw,s],[close+"cu_south_base.png",ext+"southwest.png"]),
    ]),
    "proportions_and_roof":criterion(2,[ortho,w,s],[
        (.15,"The roof bands, central screened strip and side setbacks broadly align. Groups of fans and service elements remain idealized repeated boxes and the roof cut reads more orderly than the orthophoto.",[ortho,w],[close+"cu_roof.png",ext+"roof.png"]),
        (.06,"The canopy outer projection remains limited to the saved placement envelope.",[e,ortho],[ext+"eye_east.png",close+"cu_east_ground.png"]),
    ]),
    "materials_colour_and_depth":criterion(1.5,[w,e],[
        (.18,"Brick repeats strongly with lighter and more uniform mortar than the sources. Cool crown color, very dark vision glass and neutral precast flatten surface variation.",[e,w],[close+"cu_west_strips.png",close+"cu_top_east.png",close+"cu_east_ground.png"]),
    ]),
    "whole_building_consistency":criterion(1,[w,e,n,ortho],[
        (.09,"The principal orientations agree on the corrected breezeway, twin long elevations and stepped crown. Minor north wing and service-side details are not verified at comparable ground resolution.",[n,sw],[ext+"northwest.png",ext+"southwest.png"]),
    ]),
}
interior = {
    "floor_levels_and_slabs":criterion(3,[layout,cad],[
        (.22,"The nine slab heights, rising tread probes and F10 lift termination now match the key documented conditions. Guards and landings still read schematic, and four inherited F03-only lift and stair objects remain active alongside the new core geometry.",[layout,cad],[inside+"stair.jpg",inside+"lifts.jpg",own+"fresh_open.json"]),
    ]),
    "layout_follows_evidence":criterion(3,[cad,cad_s,layout],[
        (.68,"Core locations and F10 are substantially improved. F02 and F04–F09 still largely lack the documented typical racetrack corridors, stacked service subdivisions and representative typical rooms.",[cad,cad_s,layout],[cuts+"cut_x_section_looking_east.jpg",cuts+"cut_z_plan_F03_library_z9.6.jpg",inside+"office_hall.jpg"]),
        (.20,"The modeled distribution of desks and office partitions on F10 is estimated. F03 room/core transitions still simplify the documented library, testing room, lounge and lobbies.",[cad,cad_s,layout],[cuts+"cut_z_plan_F03_library_z9.6.jpg",inside+"office_hall.jpg"]),
    ]),
    "signature_spaces":criterion(2,[seats,cad,lib],[
        (.16,"The model has 181 seats in 13 correct row totals with three banks and the stage wall. Dedicated wheelchair positions and strip tables, handed writing surfaces and the documented large AV screen are not identifiable from the saved room.",[seats,"https://roomsupport.it.purdue.edu/room/math/math-175"],[inside+"lecture_rear.jpg",inside+"lecture_stage.jpg",own+"fresh_open.json"]),
        (.12,"The modeled library preserves stacks and carrels but still does not match the photographed west aisle and full documented perimeter layout.",[cad,lib],[cuts+"cut_z_plan_F03_library_z9.6.jpg",cuts+"cut_x_section_looking_east.jpg"]),
    ]),
    "materials_ceilings_and_lighting":criterion(2,[lib,layout,seats],[
        (.26,"The new stair, lift, office corridor and lecture hall are lit. The library area remains comparatively dark and its documented white acoustic ceiling and repeated troffer pattern still need detail.",[lib],[cuts+"cut_x_section_looking_east.jpg",inside+"office_hall.jpg",inside+"stair.jpg",prev+"library_aisle.jpg"]),
        (.20,"Lecture finishes and stair surface materials are largely unphotographed. The new office corridor and lift faces have simplified texture and hardware.",[seats,layout],[inside+"lecture_stage.jpg",inside+"lifts.jpg",inside+"office_hall.jpg"]),
    ]),
}
def total(group):
    assert math.isclose(sum(x["max"] for x in group.values()),10)
    return round(math.fsum(x["awarded"] for x in group.values()),2)

gates = {
    "identity":{"result":"pass","evidence":"Distinct brick tower, open colonnade, crown and tapered north lecture wing."},
    "reference_coverage":{"result":"fail","evidence":"Principal exterior faces have sources. Typical private floors and portions of service openings and approach finishes remain underdocumented."},
    "no_unresolved_material_discrepancy":{"result":"fail","evidence":"Typical floors, library lighting and lecture-hall fixtures remain materially discrepant. Exterior glass, screen finish and roof details remain approximate."},
    "reopen":{"result":"pass","evidence":"Exact byte SHA independently reopened in Blender 5.3.0."},
    "collection":{"result":"pass","evidence":"Expected scene and collection, identity root and all active asset meshes under root."},
    "portability":{"result":"pass","evidence":"No linked libraries or unpacked file images."},
    "no_footprint_regression":{"result":"pass","evidence":"Active bounds [-18.815,-33.961,0] to [18.580,33.805,40.5], within recorded placement bounds and consistent with orthophoto."},
}
principals = json.loads((base/"render_settings.json").read_text())["cameras"]
closed = sorted(p.name for p in (base/"closeups").glob("*.png"))
recorded_principals = [n for n in principals if (base/(n+".png")).exists()]
assert len(recorded_principals)>=11 and len(review_metadata["views"])==5
paths = [base/(n+".png") for n in recorded_principals]+[base/"closeups"/n for n in closed]+[base/"cutaways"/(n+".jpg") for n in cut_metadata["cuts"]]+[base/"inside"/(n+".jpg") for n in review_metadata["views"]]
assert all(p.is_file() and p.stat().st_size>0 for p in paths)
ex_score,in_score=total(exterior),total(interior)
accepted=ex_score>=10 and in_score>=10 and all(g["result"]=="pass" for g in gates.values())
record={"building_id":"math_sciences","revision":"r03","asset_path":"modular/buildings/math_sciences.blend","asset_sha256":sha,
        "reviewer":"Independent visual reviewer","mode":"exterior_and_interior","score":ex_score,"exterior_score":ex_score,"interior_score":in_score,
        "max_score":10,"criteria":exterior,"interior":{"score":in_score,"max_score":10,"criteria":interior,"scope_exclusions":["Ground and basement levels below grade"],"accepted":in_score>=10},
        "evidence":[e,w,s,sw,n,ortho,seats,lib,cad,cad_s,layout],
        "reviewed_views":[ext+n+".png" for n in recorded_principals]+[ext+"closeups/"+n for n in closed]+[cuts+n+".jpg" for n in cut_metadata["cuts"]]+[inside+n+".jpg" for n in review_metadata["views"]],
        "gates":gates,"acceptance_threshold":10,"threshold_approval":None,"accepted":accepted,"overall_accepted":accepted,"valid":True}
(review_dir/"result.json").write_text(json.dumps(record,indent=2)+"\n")
print(f"Math Sciences r03 exterior {ex_score:.2f}/10, interior {in_score:.2f}/10, accepted {accepted}")
