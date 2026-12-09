#!/usr/bin/env python3
"""
Independent Second-Pass Review Evaluator — Rank 196 Faith West Community Center (revision_r01)
Reviewer: verifier-1 (Gemini, Independent Visual Reviewer #1)
Produces: audit/massing_faith_west_community_center_84aa829/second_pass/review_r01/result.json
"""
from __future__ import annotations
import os
import json
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_faith_west_community_center_84aa829/second_pass/review_r01"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    criteria = [
        {
            "name": "Windows, openings & facade rhythm",
            "max": 3.0,
            "score": 2.3,
            "notes": (
                "Strong macro window grid across all 4 zones, deducted -0.7 for R01-F03 & R01-F04: "
                "(a) Cafe Literato south bay east of portal puts a wide horizontal storefront window instead of the "
                "real 5 narrow vertical slot windows under a concrete eyebrow canopy (faith_west_entrance.jpg, "
                "titan_aerial_oblique.jpg); (b) curved Fitness storefront glazing renders milky/frosted white instead "
                "of crisp dark-tinted reflective glass (r01_ext_03 vs faith_west_campus_ext.jpg); (c) SW 4-story red-"
                "brick balcony tower omits the 4th-floor recessed balcony (real building has 3 stacked recessed "
                "balconies on L2, L3, and L4 framed by brick piers, titan_aerial_oblique.jpg)."
            ),
        },
        {
            "name": "Signature architectural elements",
            "max": 2.5,
            "score": 1.8,
            "notes": (
                "Good inclusion of CA/FE sculpture, Gym clerestory, Fitness roof terrace railing, curved East rotunda, "
                "and SW playground, deducted -0.7 for R01-F02 & R01-F04: (a) flat rectangular grey backing plaques "
                "mounted on curved walls cause the curved brick Fitness wall to slice directly through the middle of "
                "the FITNESS plaque & letters (r01_ext_03_fitness_curve_plaque.png) and stick out past the East MAIN "
                "ENTRANCE rotunda (r01_ext_02_east_rotunda_plaque.png), with gold letters floating 20-28 mm off brick; "
                "(b) pastel peach Cafe umbrellas/CA-FE sculpture vs vibrant deep orange striped umbrellas & bold orange "
                "sculpture (faith_west_campus_ext.jpg); (c) SW playground uses a 2-rail ranch fence instead of white "
                "vertical-picket vinyl fencing."
            ),
        },
        {
            "name": "Proportions, massing, roof & silhouette",
            "max": 2.0,
            "score": 1.7,
            "notes": (
                "Exact OSM Way 743763888 4-zone footprint and roof plan matching esri_z19_closeup.png & manifest bounds, "
                "deducted -0.3 for R01-F01: independent BVH SAT audit caught 21 diff_mat + 43 same_obj_same_mat same-"
                "normal overlaps at 4 mm and 6 mm, including massive 0.43 m2 (4,277.5 cm2) Ext_Brick_Red <-> "
                "Ext_Roof_TPO_White Z-fighting faces along the Fitness curved roof edge and 0.24 m2 (2,390 cm2) "
                "coplanar brick overlaps on the SW brick balcony tower."
            ),
        },
        {
            "name": "Materials, color, depth & micro-detail",
            "max": 1.5,
            "score": 1.0,
            "notes": (
                "Deducted -0.5 for R01-F02: Ext_Brick_Red renders as washed-out pale salmon-pink instead of the deep, "
                "rich dark russet-brown brick in titan_aerial_oblique.jpg, kjg_exterior_01.jpg, faith_west_campus_ext.jpg, "
                "and kjg_photo_05.jpg; roof shingles render pale silver-grey instead of deep dark charcoal-slate."
            ),
        },
        {
            "name": "Whole-building consistency across all views",
            "max": 1.0,
            "score": 1.0,
            "notes": (
                "Consistent detailing across all 4 elevations and aerials; clean scene/collection/root contract, "
                "12/12 packed textures, 0 inverted closed shells across 14,277 components, 0 stray cameras/fonts/libs."
            ),
        },
    ]

    interior_criteria = [
        {
            "name": "Architectural layout, circulation & floorplan fidelity",
            "max": 2.0,
            "score": 0.8,
            "notes": (
                "Deducted -1.2 for R01-F05 & R01-F06: (a) ALL 33 L2-L4 student apartments (int_00b/c, int_09, int_10, "
                "r01_int_02) are wide-open unpartitioned ~150 m2 warehouses with ZERO bedroom walls/doors/closets and "
                "ZERO bathroom walls — exposing toilets & vanities directly inside the open living/dining/bedroom "
                "space (vs faith_west_4br_layout.jpg), plus an unreachable dead SE stairwell tower room and open ceiling/"
                "wall slits at the balcony recess; (b) L1 Restroom (int_08, r01_int_01) puts a toilet completely exposed "
                "in front of a giant transparent ground-floor exterior window with no stall door, no front wall, and a "
                "partition crashing straight into the window frame."
            ),
        },
        {
            "name": "Furnishings, fixtures & equipment realism",
            "max": 2.0,
            "score": 1.1,
            "notes": (
                "Deducted -0.9 for R01-F07 & R01-F08: (a) almost every room (Cafe, Gym, Fitness, Multipurpose, "
                "Preschool, L1 Restrooms, all 33 L2-L4 Apartments, and 50 m Corridors) completely omits visible "
                "ceiling light fixtures/troffers/high-bays/ceiling fans (relying solely on invisible AREA lights); "
                "(b) crude placeholder props: legless wooden crate coffee tables (int_09/10), grey-box espresso machine "
                "& glowing square cube oven (int_01), raised 3D pipe jump circle & missing 3-pt arcs/net in Gym (int_02), "
                "raw X-crossing open HVAC cylinders in Fitness (int_03), green-stick planters & empty reception counter "
                "(int_04), and solid block preschool cubbies with colored bricks on top (int_07)."
            ),
        },
        {
            "name": "Materials, lighting, trim, millwork & signage",
            "max": 2.0,
            "score": 1.1,
            "notes": (
                "Deducted -0.9 for R01-F09: (a) Main Lobby (r01_int_03 vs kjg_photo_02/04) lacks the curved rotunda "
                "ceiling cove/soffit, recessed downlights, and glass-framed PRESCHOOL & FITNESS CHILDCARE interior "
                "storefronts visible from the rotunda; (b) Study Lounge / Fireplace Great Room (r01_int_04 vs "
                "kjg_photo_06/07) lacks signature teal accent walls, hanging brass chain-curtain dividers, patterned "
                "carpet with orange stripes, coffer downlights, and realistic glass flame hearth; (c) L2-L4 apartment "
                "exterior walls omit baseboards and corridors lack room number plaques & sconces."
            ),
        },
        {
            "name": "Zero clipping, floating, or geometric defects",
            "max": 2.0,
            "score": 1.3,
            "notes": (
                "0 inverted closed shells across 14,277 components. Deducted -0.7 for: 15 L2-L4 kitchen backsplash "
                "Int_Subway_Tile <-> Int_Wood_Walnut SAT Z-fighting pairs (0.07-0.10 mm), Fitness HVAC ducts floating "
                "20 mm off ceiling and X-crossing through each other, open ceiling/wall slit at L2 apartment balcony "
                "recess (r01_int_02), restroom partition crashing into exterior window casing (r01_int_01), and 43 "
                "floating assembly groups (>18 mm, mostly exterior signs & playground mulch offset)."
            ),
        },
        {
            "name": "Cutaway clarity & room-by-room visual polish",
            "max": 2.0,
            "score": 1.2,
            "notes": (
                "Cutaways clearly reveal the unpartitioned apartment warehouses and sparse public room zones; "
                "int_11_corridor_stairwell.png shows only a bare corridor tunnel without showing inside either fire "
                "stairwell."
            ),
        },
    ]

    exterior_score = round(sum(c["score"] for c in criteria), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "scope": "both",
            "severity": "critical",
            "location": "Fitness curved roof edge (uvz=[32.15,28.25,3.99], [20.96,28.6,4.03], [17.83,30.8,4.03]), SW brick tower (uvz=[31.65,6.17,2.15..12.38]), L2-L4 kitchens (Int_Subway_Tile/Int_Wood_Walnut), exterior signs & Fitness ducts",
            "evidence": ["review_r01/inspection_report.json"],
            "issue": (
                "Independent BVH SAT audit caught 21 diff_mat + 43 same_obj_same_mat same-normal overlaps at BOTH 4 mm "
                "and 6 mm (up to 4,277.5 cm2 Ext_Brick_Red <-> Ext_Roof_TPO_White Z-fighting on the Fitness curved "
                "parapet, 2,390 cm2 coplanar brick faces on the SW tower, and 15 L2-L4 kitchen backsplash/cabinet "
                "overlaps at 0.07-0.10 mm), plus 43 floating groups >18 mm (curved exterior gold signs 20.5-27.6 mm off "
                "walls, Fitness galvanized ducts 20.0 mm off ceiling, playground mulch/concrete detached)."
            ),
            "required_fix": (
                "Resolve ALL SAT overlaps to strict 0/0/0 at 4 mm & 6 mm (trim TPO roof slab inset clear of brick "
                "parapets by >=8 mm, remove duplicate SW tower brick faces, offset kitchen subway tile cleanly clear "
                "of cabinets), anchor Fitness HVAC duct hangers flush into ceiling, ground playground/patio slabs "
                "cleanly, and mount all exterior channel letters <=5 mm onto their curved/flat masonry faces."
            ),
        },
        {
            "id": "R01-F02",
            "scope": "exterior",
            "severity": "major",
            "location": "All exterior brickwork (Ext_Brick_Red), charcoal hipped roofs, East MAIN ENTRANCE rotunda (r01_ext_02) & SW curved FITNESS wall (r01_ext_03)",
            "evidence": [
                "review_r01/renders/r01_ext_02_east_rotunda_plaque.png",
                "review_r01/renders/r01_ext_03_fitness_curve_plaque.png",
                "sources/titan_aerial_oblique.jpg",
                "sources/kjg_photo_05.jpg",
            ],
            "issue": (
                "(a) Flat rectangular grey backing plaques on curved brick walls cause the curved Fitness brick wall to "
                "slice directly through the middle of the FITNESS plaque & letters (r01_ext_03) and protrude off the "
                "East MAIN ENTRANCE rotunda (r01_ext_02); real photos show individual gold letters mounted directly on "
                "curved brick with NO grey backing box; (b) Ext_Brick_Red is pale washed-out salmon-pink instead of "
                "deep rich dark russet-brown brick, and roof shingles are pale silver-grey instead of deep charcoal-slate."
            ),
            "required_fix": (
                "(a) Remove BOTH flat grey backing plaques and place individual 3D gold channel letters tangent to each "
                "curved brick segment (3-5 mm standoff pins, zero wall slicing); (b) recalibrate Ext_Brick_Red to rich "
                "dark russet-brown brick and roof shingles to deep dark charcoal-slate matching titan_aerial_oblique.jpg "
                "and kjg_photo_05.jpg."
            ),
        },
        {
            "id": "R01-F03",
            "scope": "exterior",
            "severity": "major",
            "location": "Cafe Literato south wall (r01_ext_04), Curved Fitness glazing (r01_ext_03), SW 4-story brick balcony tower (ext_closeup_sw_playground)",
            "evidence": [
                "review_r01/renders/r01_ext_03_fitness_curve_plaque.png",
                "review_r01/renders/r01_ext_04_cafe_patio_macro.png",
                "sources/faith_west_entrance.jpg",
                "sources/faith_west_campus_ext.jpg",
                "sources/titan_aerial_oblique.jpg",
            ],
            "issue": (
                "(a) Cafe south bay east of portal has a wide horizontal window instead of the iconic 5 narrow vertical "
                "slot windows beneath a projecting concrete eyebrow canopy (faith_west_entrance.jpg); "
                "(b) Fitness curved storefront glass looks milky/frosted white instead of crisp dark-tinted reflective "
                "glass (faith_west_campus_ext.jpg); "
                "(c) SW 4-story red-brick tower has only 2 cantilevered balconies instead of 3 stacked recessed balconies "
                "(L2, L3, AND L4) flanked by full-height brick piers (titan_aerial_oblique.jpg)."
            ),
            "required_fix": (
                "Rebuild the Cafe south east bay with 5 narrow vertical slot windows + concrete eyebrow canopy; tune "
                "exterior storefront glazing to crisp clear/slightly tinted low-roughness architectural glass (zero "
                "milky haze); add the 3rd recessed balcony on L4 of the SW brick tower framed by brick corner piers."
            ),
        },
        {
            "id": "R01-F04",
            "scope": "exterior",
            "severity": "moderate",
            "location": "Cafe Patio umbrellas & CA/FE sculpture (ext_closeup_cafe_patio) + SW Preschool Playground fence (ext_closeup_sw_playground)",
            "evidence": [
                "revision_r01/ext_closeup_cafe_patio.png",
                "revision_r01/ext_closeup_sw_playground.png",
                "sources/faith_west_campus_ext.jpg",
                "sources/titan_aerial_oblique.jpg",
            ],
            "issue": (
                "Cafe patio umbrellas & CA/FE sculpture are washed-out pastel peach instead of vibrant deep orange "
                "striped umbrellas & bold sculpted orange CA/FE letters on a low concrete plinth (faith_west_campus_ext.jpg); "
                "SW Preschool Playground uses a 2-rail ranch corral fence instead of white vertical-picket vinyl fencing "
                "with richer play equipment."
            ),
            "required_fix": (
                "Recalibrate CA/FE sculpture to vibrant deep orange on a compact concrete base, add vibrant orange-and-"
                "white striped umbrella canopies, and upgrade the playground perimeter to a white vertical-picket vinyl "
                "fence with fuller play equipment."
            ),
        },
        {
            "id": "R01-F05",
            "scope": "interior",
            "severity": "critical",
            "location": "ALL 33 L2-L4 Student Apartments (int_00b/c, int_09, int_10, r01_int_02) & SE stairwell tower void",
            "evidence": [
                "revision_r01/int_00b_cutaway_f2.png",
                "revision_r01/int_00c_cutaway_f4.png",
                "revision_r01/int_10_l2_apartment_bedroom.png",
                "review_r01/renders/r01_int_02_l2_apt_open_toilet.png",
                "sources/faith_west_4br_layout.jpg",
                "sources/faith_west_apt_living.jpg",
            ],
            "issue": (
                "All 33 residential apartments are wide-open unpartitioned ~150 m2 empty boxes with ZERO bedroom walls, "
                "ZERO bedroom doors/closets, and ZERO bathroom enclosures — leaving exposed toilets and vanities sitting "
                "out in the middle of the living/dining/bedroom hall (int_10)! Additionally, open ceiling/wall slits "
                "appear around the balcony recess (r01_int_02), exterior walls omit baseboards, and an unreachable empty "
                "room sits next to the SE stairwell on L2-L4."
            ),
            "required_fix": (
                "Partition EVERY residential apartment on L2-L4 per faith_west_4br_layout.jpg with enclosed private "
                "bedrooms (walls + cased 6-panel doors + closets), enclosed private bathrooms (walls + doors + tubs/"
                "showers/toilets/vanities), defined wood-floored galley kitchen + peninsula, carpeted living/dining "
                "zone with area rug, ceiling fan/light fixture, real 4-legged coffee table, wall art, continuous "
                "perimeter baseboards, sealed balcony-recess ceiling soffits, and close/program the SE stairwell alcove."
            ),
        },
        {
            "id": "R01-F06",
            "scope": "interior",
            "severity": "critical",
            "location": "L1 Men's & Women's ADA Restrooms (u=47..53, v=54..60)",
            "evidence": [
                "revision_r01/int_08_l1_restroom.png",
                "review_r01/renders/r01_int_01_restroom_window_toilet.png",
            ],
            "issue": (
                "Toilet sits completely exposed directly in front of a giant clear transparent ground-floor exterior "
                "window with NO stall door, NO front stall wall, and a single metal partition crashing straight into the "
                "middle of the window casing, in a huge bare room with zero ceiling lights, paper towel dispenser, or "
                "trash receptacle."
            ),
            "required_fix": (
                "Move stalls cleanly onto solid interior walls (with full front stall pilasters, hinged stall doors, "
                "latches, and grab bars), apply frosted privacy glazing to restroom windows, add multi-sink vanity/"
                "mirror/sconces, wall-mounted paper towel dispenser, trash bin, and recessed ceiling lights."
            ),
        },
        {
            "id": "R01-F07",
            "scope": "interior",
            "severity": "major",
            "location": "Visible ceiling light fixtures across Cafe, Gym, Fitness, Multipurpose, Preschool, Restrooms, 33 Apartments & L2-L4 Corridors",
            "evidence": [
                "revision_r01/int_01_cafe_literato.png",
                "revision_r01/int_02_gymnasium.png",
                "revision_r01/int_03_fitness_center.png",
                "revision_r01/int_06_multipurpose_room.png",
                "revision_r01/int_07_preschool_classroom.png",
                "revision_r01/int_11_corridor_stairwell.png",
            ],
            "issue": (
                "Nearly every room across all 4 floors completely omits visible 3D ceiling light fixtures (pendants, "
                "recessed can lights, ACT 2x4 troffers, Gym high-bay fixtures, apartment ceiling fans), producing "
                "unrealistic magic wall hotspots in sterile ceiling grids (especially glaring in int_11 corridor)."
            ),
            "required_fix": (
                "Add modeled visible 3D light fixtures aligned directly with the invisible AREA lights in EVERY room: "
                "pendants/cans in Cafe, recessed downlights in Lobby/Lounge coffers, high-bay LEDs in Gym, suspended "
                "linear lights in Fitness, 2x4 ACT troffers in Multipurpose/Preschool/Corridors, ceiling fans with light "
                "kits in apartments, plus corridor room-number plaques and stairwell interior view."
            ),
        },
        {
            "id": "R01-F08",
            "scope": "interior",
            "severity": "major",
            "location": "L1 Cafe, Gym, Fitness, Preschool & L2-L4 Apartment furniture props",
            "evidence": [
                "revision_r01/int_01_cafe_literato.png",
                "revision_r01/int_02_gymnasium.png",
                "revision_r01/int_03_fitness_center.png",
                "revision_r01/int_07_preschool_classroom.png",
                "revision_r01/int_09_l2_apartment_living.png",
            ],
            "issue": (
                "Crude placeholder props undermine realism: legless wooden crate coffee tables (int_09/10), bare grey-"
                "box espresso machine & glowing square brick cube oven (int_01), raised 3D blue pipe jump circle & "
                "missing 3-point arcs/free-throw circles/hoop net/shooter's square in Gym (int_02), raw X-crossing open "
                "cylinders for Fitness HVAC ducts (int_03), blocky green-stick planters & empty reception counter "
                "(int_04), and solid block preschool cubbies with colored cubes on top (int_07)."
            ),
            "required_fix": (
                "Upgrade props to realistic architectural detail: flat flush-painted basketball court markings (3-pt "
                "arcs, free-throw circles, center jump circle) + hoop nets & shooter's squares; proper flanged spiral "
                "HVAC duct tees/diffusers/end-caps in Fitness; detailed espresso machine/pastry case/arched pizza oven "
                "opening in Cafe; real 4-legged apartment coffee tables & equipped reception desk; open-shelved "
                "preschool cubbies with books/bins and leafy foliage planters."
            ),
        },
        {
            "id": "R01-F09",
            "scope": "interior",
            "severity": "major",
            "location": "L1 Main Lobby Rotunda (r01_int_03) & L1 Student Study Lounge / Fireplace Great Room (r01_int_04)",
            "evidence": [
                "review_r01/renders/r01_int_03_lobby_rotunda.png",
                "review_r01/renders/r01_int_04_study_lounge.png",
                "sources/kjg_photo_02.jpg",
                "sources/kjg_photo_04.jpg",
                "sources/kjg_photo_06.jpg",
                "sources/kjg_photo_07.jpg",
            ],
            "issue": (
                "L1 showcase spaces miss iconic architectural features documented in the 4K KJG photos: "
                "(a) Main Lobby (r01_int_03 vs kjg_photo_02/04) lacks the curved rotunda ceiling cove/soffit, recessed "
                "downlights, and glass-framed PRESCHOOL & FITNESS CHILDCARE interior storefronts/signage visible from "
                "the rotunda; "
                "(b) Study Lounge (r01_int_04 vs kjg_photo_06/07) lacks the signature teal accent walls, hanging brass "
                "chain-curtain room dividers, patterned carpet with orange accent stripes, coffer downlights, and "
                "realistic linear gas flame hearth inside a dark mosaic tile fireplace."
            ),
            "required_fix": (
                "Add the curved rotunda soffit cove, recessed can lights, and glass-framed PRESCHOOL / FITNESS "
                "CHILDCARE interior storefronts to the Main Lobby; add teal accent walls, hanging brass chain-curtain "
                "dividers, patterned carpet with orange stripes, coffer downlights, and a recessed glass linear fireplace "
                "hearth to the Study Lounge matching kjg_photo_02/04/06/07."
            ),
        },
    ]

    sat4 = insp["sat"]["results"]["4mm"]
    sat6 = insp["sat"]["results"]["6mm"]
    gates = {
        "blend_opens_cleanly": True,
        "exact_sha256_verified": insp["sha256_matches_expected"],
        "single_scene_and_collection": (
            insp["contract"]["scenes"] == ["Building_massing_faith_west_community_center_84aa829"]
            and insp["contract"]["collections"] == ["Asset_massing_faith_west_community_center_84aa829"]
        ),
        "root_empty_at_origin_and_all_parented": (
            insp["contract"]["root_ok"]
            and len(insp["contract"]["unparented"]) == 0
            and len(insp["contract"]["stray"]) == 0
        ),
        "zero_cameras_fonts_external_libs_unpacked_images": (
            insp["contract"]["cameras"] == 0
            and insp["contract"]["fonts"] == 0
            and insp["contract"]["libs"] == 0
            and len(insp["contract"]["unpacked_imgs"]) == 0
        ),
        "all_lights_invisible_to_camera_glossy_transmission": len(insp["contract"]["bad_lights"]) == 0,
        "zero_inverted_closed_shells": insp["normals"]["inverted_total"] == 0,
        "zero_sat_coplanar_z_fighting_4mm_and_6mm": (
            sat4["diff_mat"]["sameN"] == 0
            and sat4["cross_obj_same_mat"]["sameN"] == 0
            and sat4["same_obj_same_mat"]["sameN"] == 0
            and sat6["diff_mat"]["sameN"] == 0
            and sat6["cross_obj_same_mat"]["sameN"] == 0
            and sat6["same_obj_same_mat"]["sameN"] == 0
        ),
        "zero_floating_furniture_or_signs_gt_18mm": insp["floating"]["floating_gt_18mm"] == 0,
        "zero_exterior_sign_clipping_or_photo_mismatches": False,
        "zero_exposed_toilets_or_unpartitioned_apartments": False,
        "acceptance_threshold_10_0_both_ext_and_int": (exterior_score == 10.0 and interior_score == 10.0),
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()) and len(findings) == 0)

    result = {
        "building_id": "massing_faith_west_community_center_84aa829",
        "building_name": "Faith West Community Center — Rank 196",
        "revision": "revision_r01",
        "asset_path": insp["asset_path"],
        "asset_sha256": insp["asset_sha256"],
        "reviewer": "verifier-1 (Gemini, Independent Visual Reviewer #1)",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "threshold_approval": accepted,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "sources_inspected": [
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/titan_aerial_oblique.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/esri_osm_overlay.png",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/esri_z19_closeup.png",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_exterior_01.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_campus_ext.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_05.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_entrance.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_02.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_03.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_04.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_06.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_07.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_gym.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_4br_layout.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_apt_living.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_apt_bedroom.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_apt_kitchen.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/literato_interior_01.jpg",
            ],
            "independent_inspection_report": "audit/massing_faith_west_community_center_84aa829/second_pass/review_r01/inspection_report.json",
            "technical_metrics": {
                "bounds": insp["bounds"],
                "mesh_count": insp["contract"]["mesh_count"],
                "total_verts": insp["contract"]["total_verts"],
                "materials_total": insp["materials_total"],
                "flat_2node_materials": insp["flat_2node_materials"],
                "packed_images": len(insp["contract"]["packed_imgs"]),
                "lights_count": insp["contract"]["lights_count"],
                "closed_shells_checked": insp["normals"]["closed_total"],
                "inverted_closed_shells": insp["normals"]["inverted_total"],
                "sat_4mm_sameN": {k: sat4[k]["sameN"] for k in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")},
                "sat_6mm_sameN": {k: sat6[k]["sameN"] for k in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")},
                "floating_groups_gt_18mm": insp["floating"]["floating_gt_18mm"],
            },
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r01/ext_hero_sw.png", "revision_r01/ext_hero_se.png",
                "revision_r01/ext_hero_nw.png", "revision_r01/ext_hero_ne.png",
                "revision_r01/ext_elev_west.png", "revision_r01/ext_elev_east.png",
                "revision_r01/ext_elev_north.png", "revision_r01/ext_elev_south.png",
                "revision_r01/ext_roof_ortho.png", "revision_r01/ext_closeup_cafe_patio.png",
                "revision_r01/ext_closeup_fitness_curve.png", "revision_r01/ext_closeup_east_rotunda.png",
                "revision_r01/ext_closeup_sw_playground.png",
            ],
            "builder_interior_renders": [
                "revision_r01/int_00a_cutaway_f1.png", "revision_r01/int_00b_cutaway_f2.png",
                "revision_r01/int_00c_cutaway_f4.png", "revision_r01/int_01_cafe_literato.png",
                "revision_r01/int_02_gymnasium.png", "revision_r01/int_03_fitness_center.png",
                "revision_r01/int_04_main_lobby_rotunda.png", "revision_r01/int_05_study_lounge_fireplace.png",
                "revision_r01/int_06_multipurpose_room.png", "revision_r01/int_07_preschool_classroom.png",
                "revision_r01/int_08_l1_restroom.png", "revision_r01/int_09_l2_apartment_living.png",
                "revision_r01/int_10_l2_apartment_bedroom.png", "revision_r01/int_11_corridor_stairwell.png",
            ],
            "independent_verifier_probes": [
                f"review_r01/renders/{os.path.basename(p)}" for p in insp["probes_rendered"]
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Rich 4K real-world KJG Architecture interior/exterior photos, Titan drone oblique, and Faith West 4BR apartment floorplan provide direct photographic ground truth for nearly every major zone; only the exact interior partition layout of the PBF Multipurpose Room and L1 Restrooms is inferred for ADA commercial code compliance."
        ],
        "gates": gates,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote {RESULT_PATH}")
    print(f"Exterior: {exterior_score}/10.0 | Interior: {interior_score}/10.0 | Overall: {overall_score}/10.0 | Accepted: {accepted}")


if __name__ == "__main__":
    main()
