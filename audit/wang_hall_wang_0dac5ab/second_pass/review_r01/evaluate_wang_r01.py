import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01"
GI = json.loads((REV_DIR / "geometry_inspection.json").read_text())

exterior_criteria = {
    "windows_and_openings": {
        "score": 2.50,
        "max": 3.0,
        "notes": (
            "Exact 4/6/6/2 brick bay counts, double-height L2-L3 limestone-mullion windows with L3 spandrel bar, "
            "L4 paired windows, ground-floor limestone colonnade, 3x(2x6) Atrium curtain wall, and SE clear-glass stairwell. "
            "Deductions (-0.50): SE metal tower vertical slot window is an opaque charcoal strip with white bars instead of a recessed glazed vertical window + ground-level canopy (cso_wang_photo_08.jpg); "
            "interior vertical slats press 0.008-0.03 m behind the 4-story recessed glass hyphens (ext_match_sw_atrium.png vs purdue_wang_dedication_2014.jpg); "
            "4 large L3/L4 SW exterior panes (WANG_ExtTrim_Glass f=177,189,213,231) are blocked 0.248 m behind glazing by interior partitions."
        ),
    },
    "signature_architecture": {
        "score": 2.00,
        "max": 2.5,
        "notes": (
            "Strong Atrium brick pavilion, arched crown massing, SE metal tower, and rooftop white spherical XTRRA weather radome. "
            "Deductions (-0.50): Arched silver-aluminum Atrium crown lacks projecting curved coping lip, standing-seam vertical ribs on the lunette, and horizontal pale limestone cornice separating brick spandrel from arched lunette (purdue_wang_dedication_2014.jpg); "
            "SW canopy piers lack dark upper collars under canopy soffit, bare brick sliver awkwardly juts beside left limestone pier, and 'Seng-Liang Wang Hall' text is undersized/low-contrast; "
            "SE metal tower lacks its cantilevered metallic ground-level entrance canopy at the base of the vertical glass slot (cso_wang_photo_08.jpg)."
        ),
    },
    "proportions_wings_roof_silhouette": {
        "score": 1.45,
        "max": 2.0,
        "notes": (
            "Elongated 4-story massing, manifest local footprint/orientation (-50.58 deg), and 25.23 m XTRRA radome height are accurate. "
            "Deduction (-0.55): Major roof layout discrepancy vs Esri aerial (wang_hall_esri_aerial_2026-10-26.jpg) and cso_wang_photo_08.jpg: "
            "in reality, the SW and NE atrium arched crowns are TWO separate projecting pavilions flanking a SINGLE continuous longitudinal mechanical penthouse/equipment screen (~55 m long along the NE-center roof spine with NW cooling fans, stacks, and SE AHUs); "
            "r01 runs one unbroken atrium barrel vault straight from SW to NE, slicing the mechanical screen into two disconnected boxes."
        ),
    },
    "material_color_trim_depth": {
        "score": 1.20,
        "max": 1.5,
        "notes": (
            "Good limestone coping/sills and reflective blue-grey glazing. "
            "Deductions (-0.30): Procedural brick reads slightly too pale/chalky-pink with overly bright mortar vs warm medium-dark brown/reddish-tan brick in cso_wang_photo_01.jpg & purdue_wang_dedication_2014.jpg; "
            "ground-floor limestone piers are smooth monolithic slabs lacking 4-5 horizontal ashlar stone joints and recessed base plinth course; "
            "SE metal tower has heavy dark-black square grid lines instead of sleek brushed silver-grey horizontal metal composite panels (cso_wang_photo_08.jpg)."
        ),
    },
    "whole_building_consistency": {
        "score": 0.85,
        "max": 1.0,
        "notes": (
            "Deduction (-0.15): 786 different-material coplanar face overlaps including 132 WANG_ExtWall_Brick vs WANG_IntWall_WhiteWall and 34 WANG_ExtTrim_ChampagneMetal vs WANG_ExtTrim_DarkBronze, "
            "plus roof mechanical/vault inconsistency vs aerial."
        ),
    },
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.25,
        "max": 3.0,
        "notes": (
            "Accurate 4-story stack aligned with exterior windows, central 4-story Atrium with NE skybridges, L1 retail/power lab split, and L2-L4 wing zoning. "
            "Deductions (-0.75): Visible diagonal stair/wall slab clipping directly into L2 Open Neighborhood and across corner glazing (int_L2_open_neighborhood.png); "
            "large barren/under-programmed floor areas across all 4 cutaways vs Wang_plans4/6/7/8.jpg (L1 bare PEFCU/Coffee Shop/Bookstore & undivided NE labs; L2 missing VLSI/Testing & NE Microgrids/Simulation labs plus empty NW right half; L3 missing MEMS/Clean/Instruction/NE Grad labs; L4 >70% empty floor); "
            "4 L3/L4 SW exterior windows blocked at 0.248 m by interior partitions."
        ),
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 1.85,
        "max": 2.5,
        "notes": (
            "ACT ceiling grids with troffers, arched atrium ceiling ribs, glass-fronted faculty offices, and core restrooms/stairs present. "
            "Deductions (-0.65): Atrium elevator core (int_atrium_4story.png left) sits in awkward open-sided recesses with missing return glass guardrails and plain dark grey slab doors (no frames/indicators/buttons), right L1 wall is bare blank drywall, and NE skybridges lack structural steel edge trim/handrail posts; "
            "MediaScape alcove lacks aluminum structural portal frame, white demountable walls with glass clerestory transoms, and adjacent glazed corridor (cso_wang_photo_03.jpg); "
            "IDEAS Makerspace is a sealed box missing its left full-height glass corridor wall and right dark-framed observation window in the green wall (cso_wang_photo_04.jpg); "
            "Seminar Classroom lacks wood entry doors with vision lites/panic hardware, green EXIT signs, full-perimeter chair rail, and rear AV booth window (cso_wang_photo_07.jpg)."
        ),
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 1.35,
        "max": 2.0,
        "notes": (
            "Recognizable thematic nods to all 6 CSO interior photos (02-07). "
            "Deductions (-0.65): Blocky/low-poly furnishings and sparse props across signature rooms: "
            "Open Neighborhood missing adjacent glass-fronted faculty offices w/ frosted stripes & bookshelves, desktop white/blue power organizer boxes, and side tables for chartreuse lounge chairs (cso_wang_photo_02.jpg); "
            "MediaScape stools have pointy polygonal kite backs, shelving has solid red cubes w/ zero books/magazines/aluminum posts (cso_wang_photo_03.jpg); "
            "IDEAS Makerspace has only 2 bare benches, clunky vertical cylinder reels instead of round retractable cord reels, and missing pegboard shelving/tools/3D printers/upper cabinet pulls/stools (cso_wang_photo_04.jpg); "
            "Red-Soffit Kitchenette has hollow-bottom featureless fridge box, missing orange return wall behind fridge, zero sink/faucet/coffee makers/cabinet doors/fire extinguisher/EXIT signs (cso_wang_photo_05.jpg); "
            "Prof Ed corridor has coarse 12-gon octagonal discs behind a grainless flat tan plaque (missing standoffs & secondary text) and blank white slabs instead of clear stand-off acrylic graphic panels on the navy wall (cso_wang_photo_06.jpg); "
            "Seminar Classroom has very sparse blocky chairs (~5 per 12 m slab vs dense mesh chairs), no ceiling confidence monitors/projectors/lectern (cso_wang_photo_07.jpg); "
            "L1 ECE Power Labs are repetitive dark boxes in a blank white hall."
        ),
    },
    "interior_materials_lighting_realism": {
        "score": 1.10,
        "max": 1.5,
        "notes": (
            "100% native lighting renders cleanly in 7 of 8 views with good daylight + troffer balance. "
            "Deductions (-0.40): Prof Ed Corridor (int_L2_prof_ed_corridor.png) is dark/unlit directly above the oak plaque (missing overhead recessed troffers illuminating the signage wall vs bright cso_wang_photo_06.jpg); "
            "procedural floor carpet reads like blurry mottled grey concrete rather than crisp dark-charcoal/taupe linear architectural carpet tile; "
            "kitchenette red soffit is muted salmon rather than rich crimson red, Mondrian tiles look pastel/matte rather than glossy vibrant primary tiles, Prof Ed oak plaque lacks wood grain, and ceilings lack HVAC supply diffusers & green glowing EXIT signs."
        ),
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 0.60,
        "max": 1.0,
        "notes": (
            "Deductions (-0.40): 786 different-material coplanar face overlaps (224 ceiling/wall, 132 ext/int wall, 82 desk/divider, 60 ceiling/core, 37 stair/wall, plus 30.3 m2 WANG_IntWall_IntGlass self-overlap and troffer/wall overlap at z=4.175), "
            "visible stair clipping in L2 Open Neighborhood, and >60% barren floor area across L1-L4 cutaways."
        ),
    },
}

ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": False,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": True,
    "portable_dependencies": True,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": False,
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "massing_wang_hall_wang_0dac5ab",
    "revision": "r01",
    "asset_path": "modular/buildings/massing_wang_hall_wang_0dac5ab.blend",
    "asset_sha256": GI["asset_sha256"],
    "reviewer": "verifier-3",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/massing_wang_hall_wang_0dac5ab/README.md",
        "source_index": "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/source_index.json",
        "inspected_sources": [
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_01.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_02.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_03.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_04.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_05.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_06.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_07.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_08.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/purdue_wang_dedication_2014.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/wang-hall-finished.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/wang_hall_esri_aerial_2026-10-26.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans4.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans6.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans7.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans8.jpg",
        ],
        "geometry_inspection": "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": GI["object_count"],
        "mesh_count": GI["mesh_count"],
        "light_count": GI["light_count"],
        "leaked_objects": GI["leaked_objects"],
        "diff_material_coplanar_total": GI["diff_material_coplanar_total"],
        "blocked_glazing_count": GI["blocked_glazing_count"],
    },
    "reviewed_views": [
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/ext_match_nw_corner.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/ext_match_sw_atrium.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/ext_match_se_elevated.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/ext_match_ne_parking.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/ext_detail_se_radome.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/ext_roof_ortho.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_atrium_4story.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_L2_open_neighborhood.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_L2_mediascape_alcove.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_L3_ideas_makerspace.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_L2_red_soffit_kitchenette.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_L2_prof_ed_corridor.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_L2_seminar_classroom.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/int_L1_ece_power_labs.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/cutaway_L2.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r01/renders/cutaway_L1.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/revision_r01/renders_interior/plan_L3_cutaway.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/revision_r01/renders_interior/plan_L4_cutaway.png",
    ],
    "findings": [
        "EXT-1 [Roof layout]: Replace full-depth unbroken Atrium roof vault with two separate SW and NE arched projecting pavilions + one continuous longitudinal rooftop mechanical penthouse/equipment well (~55 m long along the center-NE roof spine with NW cooling fans, exhaust stacks, and SE AHUs) matching wang_hall_esri_aerial_2026-10-26.jpg and cso_wang_photo_08.jpg.",
        "EXT-2 [SE Metal Tower]: Convert the opaque dark-charcoal strip on the SE metal tower into a real recessed glazed vertical window slot with internal framing + add the cantilevered metallic ground-level entrance canopy at its base; refine metal tower skin to sleek brushed silver-grey horizontal composite panels instead of heavy black grid tiles (cso_wang_photo_08.jpg).",
        "EXT-3 [SW Atrium Crown & Canopy]: Add curved projecting metal coping lip, vertical standing-seam ribs on the arched lunette, and horizontal pale limestone cornice below the lunette; fix SW canopy piers (add ashlar limestone coursing on lower 2/3 + recessed dark collar under canopy soffit, remove awkward brick sliver beside left pier, enlarge high-contrast white 3D 'Seng-Liang Wang Hall' lettering); remove/recess interior wood fins pressing 0.008-0.03 m behind the 4-story glass hyphens (purdue_wang_dedication_2014.jpg).",
        "EXT-4 [Brick & Limestone Materials]: Warm/deepen brick blend toward medium-dark Purdue brown/red-tan with softer mortar contrast, and add 4-5 horizontal ashlar coursing reveals + recessed plinth base to all ground-floor limestone piers (cso_wang_photo_01.jpg).",
        "EXT-5 [Blocked Glazing]: Clear the 4 large L3/L4 SW exterior panes (WANG_ExtTrim_Glass f=177,189,213,231 at uvz=(-28.09/-24.30, -16.60, 9.77/13.72)) blocked 0.248 m behind glass by interior partitions.",
        "INT-1 [Clipping & Coplanar Overlaps]: Fix the visible diagonal staircase/wall slab clipping directly into L2 Open Neighborhood and its corner window (int_L2_open_neighborhood.png), and eliminate all 786 different-material coplanar face overlaps (224 ceiling/wall, 132 ext/int wall, 82 desk/divider, 60 ceiling/core, 37 stair/wall, troffer/wall at z=4.175, and 30.3 m2 WANG_IntWall_IntGlass self-overlap).",
        "INT-2 [Prof Ed Corridor Lighting & Finish]: Add recessed LED troffers directly above the L2 Prof Ed oak plaque corridor so it is brightly illuminated like cso_wang_photo_06.jpg; replace 12-gon white relief discs with smooth 32-segment cylinders; add oak wood grain, brushed-metal corner standoffs, and secondary body text on plaque; replace blank white slabs on navy wall with clear stand-off acrylic graphic panels.",
        "INT-3 [Atrium Core & Balconies]: Clean up L1-L4 elevator lobby recesses with continuous glass guardrails + handrails along all balcony returns, framed brushed-metal elevator doors with floor indicators/call buttons, glazed L1 retail/cafe storefronts on the right ground wall, and structural steel edge beams + posts on the NE skybridges.",
        "INT-4 [MediaScape & Open Neighborhood vs CSO 02/03]: Frame MediaScape alcove with its anodized-aluminum overhead portal frame, white demountable walls with clear glass clerestory transoms, adjacent glass-fronted office corridor + green EXIT signs, ergonomic curved-back orange stools, and books/magazines on red-backed shelving; add adjacent glass-fronted faculty offices w/ frosted stripes & bookshelves beside L2 Open Neighborhood, white/cobalt desktop power organizer trays on benches, round side tables by chartreuse chairs, and populate the empty right half of the floor.",
        "INT-5 [IDEAS Makerspace vs CSO 04]: Add full-height glazed aluminum left corridor wall and dark-framed interior observation window in the lime-green right wall; upgrade overhead orange reels to realistic round retractable housings w/ coiled orange cords; add pegboard wall shelving w/ bins, 3D printers, lab stools, tools/project mats on benches, upper cabinet pulls, and rolling storage carts.",
        "INT-6 [Red-Soffit Kitchenette vs CSO 05]: Deepen red soffit to rich crimson and Mondrian tiles to glossy vibrant primary colors; add burnt-orange return wall behind fridge; detail fridge (door split, handles, base kickplate), sink/faucet, coffee/espresso machines, toaster oven, lower cabinet doors/pulls, red fire extinguisher cabinet, and green glowing EXIT signs.",
        "INT-7 [Seminar Classroom & L1-L4 Completeness vs CSO 07 & Plans 4/6/7/8]: Add wood entry doors w/ vision lites & panic bars, full-perimeter wood chair rail, rear AV booth window, ceiling confidence monitors/projectors, instructor lectern, and denser ergonomic chairs in Seminar Classroom; fill out barren quadrants on L1 (PEFCU tellers/waiting, Coffee Shop espresso bar/menu/seating, Bookstore shelves w/ books & checkout, partitioned NE ECE labs w/ lab racks/oscilloscopes/whiteboards), L2 (VLSI/Testing & NE Microgrids/Simulation labs), L3 (MEMS/Clean/Instruction/NE Grad labs & foam wedges in Anechoic Chamber), and L4 (glass-walled suites/conference/research hubs); upgrade floor carpet from mottled grey noise to crisp linear dark-charcoal architectural carpet tile + add HVAC ceiling diffusers.",
    ],
    "uncertainties": [
        "NE parking facade ground-level loading/service bay door locations rely on Wang_plans4.jpg and aerial context since no ground-level NE photo exists in sources/."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

out_path = REV_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n")
print(f"Saved {out_path}: ext={ext_score}/10.0 int={int_score}/10.0 score={score}/10.0 accepted={accepted}")
