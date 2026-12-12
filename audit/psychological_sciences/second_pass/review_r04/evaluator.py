"""Record the independent Psychological Sciences r04 assessment of the frozen asset."""
import hashlib
import json
import math
from pathlib import Path
import sys

review_dir = Path(__file__).resolve().parent
asset = Path(sys.argv[1]) if len(sys.argv)>1 else review_dir.parent / "modular/buildings/psychological_sciences.blend"
base = Path(sys.argv[2]) if len(sys.argv)>2 else review_dir.parent / "audit/psychological_sciences/second_pass/r04"
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
saved = json.loads((review_dir / "fresh_open.json").read_text())
inspection = json.loads((base / "inspection.json").read_text())
matched = json.loads((base / "matched/render_meta_matched.json").read_text())
own = json.loads((review_dir / "render_meta.json").read_text())
rooms = json.loads((base / "inside/render_meta.json").read_text())
assert rooms["sha256"] == "23ed03716dbf23ffcd236b83c64579ab5221ad16015bb99672017d5468ed1e43"
assert digest == "23ed03716dbf23ffcd236b83c64579ab5221ad16015bb99672017d5468ed1e43"
assert all(m["asset_sha256"] == digest for m in (saved, inspection, matched)) and own["sha256"] == digest
assert saved["collection"] == "Asset_psychological_sciences" and saved["root_identity"]
assert saved["active_bounds"][0][2] == 0
assert not any(saved[k] for k in ("linked_libraries", "unpacked_images", "unrooted_meshes"))
assert len(saved["active_lights"]) == 73
# Previous independent r03 fresh-open bounds in asset-local metres.
assert saved["active_bounds"] == [[-38.918, -24.397, 0.0], [38.908, 24.841, 20.31]]
levels = saved["floor_probe_world_z_m"]
assert [v["main"] for v in levels.values()] == [.15,4.16,8.33,12.60]
assert [v["west_wing"] for v in levels.values()] == [.15,None,None,None]
assert [v["south_stem"] for v in levels.values()] == [.15,4.16,8.33,None]
assert saved["font_count"] == 0 and saved["physical_stair_or_elevator_meshes"] == []

audit = "audit/psychological_sciences/second_pass/"
src, ext, match, review = audit+"sources/", audit+"r04/", audit+"r04/matched/", audit+"review_r04/"
inside = ext+"inside/"
e = src+"EVENTS-PSYC-2022_east_face_750px.jpg"
n = src+"wayback_2001_psych_dept_building2_w004_x3.jpg"
s = src+"EARCH-2617_psyc_south_courtyard_crop_x3.jpg"
aerial = src+"EARCH-2621_psyc_ne_crop_x2.jpg"
ortho = src+"IND-ORT-2023_psyc_crop.jpg"
west = src+"CAPS-NW-2024_west_wing_leafoff.jpg"
stem = src+"CAPS-BANNER-2024_stem_west_vestibule_passthrough.jpg"
front = src+"CAPS-FRONT-2013_north_entrance_through_glass.jpg"
sign = src+"PSYC-V1_door_lettering_2014_1600.jpg"
aed = src+"OEP-2026_psyc_2f_corridor_aed_1600.jpg"
clinic = src+"CLINIC-70TH-2018_psyc_1f_corridor_doors.jpg"
corr = src+"DEBRIS-2003_psyc_1120_sign_and_corridor.jpg"
layout = "research/second_pass/buildings/psychological_sciences/interior_layout.md"

def criterion(maximum, citations, deductions):
    return {
        "max":maximum, "awarded":round(maximum - math.fsum(d[0] for d in deductions),2),
        "citations":citations,
        "deductions":[{"points":points,"reason":reason,"citations":refs,"reviewed_views":views}
                      for points,reason,refs,views in deductions],
    }

exterior = {
    "windows_and_openings": criterion(3, [e,n,s,west], [
        (.06,"The upper west southern pier now rises to the fourth-floor cap. Pier proportions and reveals follow the photograph broadly, with the exact lower row and inset depth partly occluded.",[west],[review+"west_upper.jpg",match+"c_nw_corner.png"]),
        (.16,"The eye-level west stem entry is a three-lite screen at the front of a brick rectangle. The camera records a recessed passage and two grouped banks of framed doors separated by a brick pier.",[stem],[review+"west_stem_entry.jpg"]),
        (.10,"East narrow windows and coffer rhythm align. Concrete joint contrast is too high and some lower stem and west-wing slots remain unverified.",[e,west],[ext+"eye_east.png",match+"c_west_wing.png"]),
    ]),
    "signature_architecture": criterion(2.5, [n,sign,front,aerial], [
        (.18,"The recessed north storefront and gold slash are present. The three-line letters read smaller and dimmer than the white reference. Independent rays hit an opaque wall just behind all sampled glazed panes, hiding the new internal frame.",[sign,front],[review+"north_entry.jpg",inside+"north_screen.jpg",review+"fresh_open.json"]),
        (.06,"The recess and wall thickness at the west stem passage still differ visibly.",[west,stem],[review+"west_upper.jpg",review+"west_stem_entry.jpg"]),
    ]),
    "proportions_and_roof": criterion(2, [s,aerial,ortho], [
        (.22,"The split-color fourth floor and north-east roof link align broadly. Groups of photographed vents, curbs and equipment footprints are missing or simplified, and the membranes read uniformly flat.",[aerial,ortho],[ext+"roof.png",ext+"northeast.png",ext+"southeast.png"]),
    ]),
    "materials_colour_and_depth": criterion(1.5, [e,n,stem,sign], [
        (.22,"Principal precast faces are smoother and colder than their buff exposed-aggregate references. The brick bond resolves as bright repetitive mortar and sometimes strong aliasing, and storefront glass loses reflection and visibility.",[e,n,stem,sign],[ext+"eye_east.png",review+"west_upper.jpg",review+"west_stem_entry.jpg",review+"north_entry.jpg"]),
    ]),
    "whole_building_consistency": criterion(1,[aerial,ortho,west], [
        (.12,"Massing reads consistently from all four cardinal directions, with vestibule, areaway and finer ground-level opening details still unresolved.",[aerial,ortho,west],[ext+"north.png",ext+"south.png",ext+"east.png",ext+"west.png"]),
    ]),
}
interior = {
    "floor_levels_and_slabs": criterion(3, [layout,e], [
        (.48,"The four floor plates are now at the expected elevations, without the former west-wing upper floor. Sampled core and NE areas are bridged by continuous floor geometry, and the asset provides no verified stair flights or elevator openings connecting the levels.",[layout,e],[review+"interior_stack.jpg",review+"fresh_open.json"]),
    ]),
    "layout_follows_evidence": criterion(3, [layout,front,stem,aed], [
        (.96,"The new F2/F3 layout places plausible double-loaded corridors, but rays show the north cross-corridor ends at the NE strip wall and the doors at the south stem face a solid party wall. The inner entry frame sits behind the outer wall, and F1 and F4 remain schematic.",[layout,front,stem,aed],[inside+"cross_corridor.jpg",inside+"stem.jpg",inside+"north_screen.jpg",review+"fresh_open.json"]),
    ]),
    "signature_spaces": criterion(2,[aed,clinic,corr,layout],[
        (.90,"The new AED cabinet, beacon and corner guard capture the main photographed features. The cabinet and blade sign lack identifiable AED lettering and hardware, and the exit sign, fire safety fittings, fountain/restroom context and clinical entrances remain incomplete.",[aed,clinic,corr,layout],[inside+"aed_corner.jpg",review+"interior_f2_plan.jpg"]),
    ]),
    "materials_ceilings_and_lighting": criterion(2,[aed,clinic,corr],[
        (.51,"Active area lights, panel diffusers, warm floor finishes and the suspended ceiling grid improve F2/F3. The reference has a lighter, more speckled ceiling and tile with visible surface variation. The stem lights form a single side run, and ground and fourth-floor finishes and illumination remain unresolved.",[aed,clinic,corr],[inside+"cross_corridor.jpg",inside+"aed_corner.jpg",inside+"stem.jpg",review+"fresh_open.json"]),
    ]),
}
def total(items):
    assert math.isclose(sum(v["max"] for v in items.values()),10)
    return round(math.fsum(v["awarded"] for v in items.values()),2)

ext_score, int_score = total(exterior),total(interior)
gates = {
    "identity":{"result":"pass","evidence":"Distinct precast main block, stem, narrow NE tower, west wing and split upper mass."},
    "reference_coverage":{"result":"fail","evidence":"Principal exterior orientations are covered. Upper interior room-by-room plans, central stair flights and locked fourth-floor photos are unavailable, and several exterior small opening details remain occluded."},
    "no_unresolved_material_discrepancy":{"result":"fail","evidence":"West passage arrangement and backed north glazing remain materially discrepant. Upper corridors and lighting improve, with missing core circulation and unfinished ground and fourth levels."},
    "reopen":{"result":"pass","evidence":"Exact SHA independently reopened in Blender 5.3.0."},
    "collection":{"result":"pass","evidence":"Expected scene and Asset collection, identity root, all active meshes root-parented."},
    "portability":{"result":"pass","evidence":"No external libraries or unpacked file images."},
    "no_footprint_regression":{"result":"pass","evidence":"Roof-top orthophoto and current 77.826 m east-west bounds show the principal ring is retained while detail at the north and Peirce boundary differs. No active geometry extends below reference grade."},
}
accepted = ext_score >= 10 and int_score >= 10 and all(g["result"]=="pass" for g in gates.values())
principals = json.loads((base/"render_settings.json").read_text())["cameras"]
assert len(principals)==13 and len(own["views"])==8
paths = [base/(n+".png") for n in principals]+[base/"matched"/(n+".png") for n in matched["cameras"]]+[review_dir/(n+".jpg") for n in own["views"]]+[base/"inside"/(n+".jpg") for n in rooms["views"]]
assert all(p.is_file() and p.stat().st_size>0 for p in paths)
record = {
    "building_id":"psychological_sciences","revision":"r04","asset_path":"modular/buildings/psychological_sciences.blend","asset_sha256":digest,
    "reviewer":"Independent visual reviewer","mode":"exterior_and_interior","score":ext_score,
    "exterior_score":ext_score,"interior_score":int_score,"max_score":10,"criteria":exterior,
    "interior":{"score":int_score,"max_score":10,"criteria":interior,"scope_exclusions":["Below-grade geometry"],"accepted":int_score>=10},
    "evidence":[e,n,s,aerial,ortho,west,stem,front,sign,aed,clinic,corr,layout],
    "reviewed_views":[ext+n+".png" for n in principals]+[match+n+".png" for n in matched["cameras"]]+[review+n+".jpg" for n in own["views"]]+[inside+n+".jpg" for n in rooms["views"]],
    "gates":gates,"acceptance_threshold":10,"threshold_approval":None,"accepted":accepted,"overall_accepted":accepted,"valid":True,
}
(review_dir/"result.json").write_text(json.dumps(record,indent=2)+"\n")
print(f"PSYC r04 exterior {ext_score:.2f}/10, interior {int_score:.2f}/10, accepted {accepted}")
