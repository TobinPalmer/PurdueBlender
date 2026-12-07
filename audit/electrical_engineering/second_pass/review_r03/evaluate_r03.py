import json, os, datetime

OUT = "audit/electrical_engineering/second_pass/review_r03/result.json"
insp = json.load(open("audit/electrical_engineering/second_pass/review_r03/inspection_report.json"))

exterior_criteria = {
    "windows_and_openings": {
        "max": 3.0,
        "awarded": 2.40,
        "citations": [
            "research/second_pass/buildings/electrical_engineering/sources/purdue_front_2025.jpg",
            "audit/electrical_engineering/second_pass/sources/msktd/msktd_2019_10.jpg",
            "research/second_pass/buildings/electrical_engineering/sources/streetview_south_service_2017.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_02_ne_portal_closeup.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_05_duncan_se.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_06_sw_service.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_08_sw_campus_bar.png"
        ],
        "deductions": [
            "-0.25: NE 1st-floor louver inserts are mirrored to the SE (left) side of the 3 portals instead of the NW (right) bays +2/+3 shown in purdue_front_2025.jpg.",
            "-0.20: Duncan SE central upper window has 2 columns instead of 3 columns, and the two attic vents above DUNCAN HIGH VOLTAGE LABORATORY are flat light-gray rectangles instead of dark louvered grilles (msktd_2019_10.jpg).",
            "-0.15: SW service doors (SE dock door, Duncan SW service double door, NW wing ground entrance) are featureless flat dark/gray slabs lacking frames, vision lites, and hardware."
        ]
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 1.70,
        "citations": [
            "audit/electrical_engineering/second_pass/sources/msktd/msktd_2019_10.jpg",
            "audit/electrical_engineering/second_pass/sources/msktd/msktd_2019_09.jpg",
            "research/second_pass/buildings/electrical_engineering/sources/purdue_front_2025.jpg",
            "research/second_pass/buildings/electrical_engineering/sources/streetview_northwest_corner_2025.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_02_ne_portal_closeup.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_04_conn_duncan_nw.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_05_duncan_se.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_07_nw_corner.png"
        ],
        "deductions": [
            "-0.35: Duncan SE facade has 6 single pilasters (including erroneous outer pilasters outside the 2-story windows) instead of 8 coupled pilasters in 4 pairs with fluted capitals flanking the center portal and inner brick bays; pediment is a bare flat triangle lacking broken/stepped crest, ornate geometric transom grille, and brick-faced stair cheek walls (msktd_2019_10.jpg).",
            "-0.20: 3-Arch Connector NE arches are missing their prominent projecting stepped limestone keystones rising above the archivolts, and the center arch entrance lacks the recessed dark-framed double-door + sidelights + semicircular transom assembly (msktd_2019_09.jpg).",
            "-0.15: NE raised 'MAX W AND MAILEEN BROWN FAMILY HALL' lettering is thin/gray instead of bold bright white spanning full D1-D3 width; D1-D3 doors lack solid ~30% lower kickplates and have oversized transoms (purdue_front_2025.jpg).",
            "-0.10: NW elevated skybridge stub is a flat-roofed glass box lacking pitched dark metal roof cap, solid lower fascia, and interior diagonal steel truss bracing (streetview_northwest_corner_2025.png)."
        ]
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 1.60,
        "citations": [
            "research/second_pass/buildings/electrical_engineering/sources/aerial_world_imagery.png",
            "research/second_pass/buildings/electrical_engineering/sources/streetview_south_service_2017.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_06_sw_service.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_09_hero_oblique_ne.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_10_hero_oblique_sw.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_11_roof_ortho.png"
        ],
        "deductions": [
            "-0.25: FID 109 SW connector canopy is too narrow with a bulky square brick pier dead-center in front of the entry, leaving the leftmost connector glazing bay hanging past the canopy edge (streetview_south_service_2017.png shows the canopy spanning across all 4 connector bays on recessed slender piers).",
            "-0.15: Visible dark corner pinhole gaps at the 4 hipped-roof inner well miters (NW wing, SE wing, Duncan); 3-arch connector flat roof is light gray instead of dark charcoal; SW lab bar lacks dark perimeter membrane border (aerial_world_imagery.png)."
        ]
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.30,
        "citations": [
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_04_conn_duncan_nw.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_08_sw_campus_bar.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_09_hero_oblique_ne.png"
        ],
        "deductions": [
            "-0.20: NE brick entrance plaza and connector concrete walkway sit thick/proud above grade like floating slabs; SW Elec Support alcove vent is a flat gray square without louver depth."
        ]
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 0.85,
        "citations": [
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_01_ne_front_full.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_03_se_flank_connector.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_09_hero_oblique_ne.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/ext_10_hero_oblique_sw.png"
        ],
        "deductions": [
            "-0.15: Cross-facade discrepancies (mirrored NE louvers, Duncan SE pilaster mismatch, abrupt connector walkway slab) reduce whole-building visual consistency."
        ]
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 2.35,
        "citations": [
            "audit/electrical_engineering/second_pass/sources/study_extracts/sheet_existing_plans.jpg",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_07_connector_lobby.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_08_duncan_atrium.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/plan_01_ground.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/plan_02_first.png"
        ],
        "deductions": [
            "-0.25: Duncan 2F floor slab and an interior white partition end clip/press visibly across the tall Duncan NW vertical glazing slot (int_08_duncan_atrium.png).",
            "-0.25: Un-ramped ~0.35 m vertical floor drop-off at the Ground floor transition from Main Block into the 3-arch Connector Lobby (int_07_connector_lobby.png); EE 129 perimeter walls lack clear walkable corridor doorways on Ground/1F cutaways.",
            "-0.15: Duncan Ground and 1F east half are sparse open shells rather than partitioned rooms/labs matching p020_img03.jpg / p020_img05.jpg."
        ]
    },
    "architectural_structure_walls_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 1.35,
        "citations": [
            "audit/electrical_engineering/second_pass/review_r03/renders/int_01_grand_lobby.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_04_1f_ece_lab.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_06_1f_corridor_display.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_09_g_brick_corridor.png",
            "audit/electrical_engineering/second_pass/revision_r03/renders_interior/int_01_grand_lobby_stairs.png",
            "audit/electrical_engineering/second_pass/revision_r03/renders_interior/int_08_duncan_2f_atrium_overlook.png"
        ],
        "deductions": [
            "-0.40: Duncan 2F atrium back-left staircase is a floating white sawtooth with no mid-landing, no support stringers, and terminates directly into a solid blank brick wall.",
            "-0.35: Grand Stairwell balustrade wall floats ~25 cm above the Ground floor with a visible bottom gap (int_01_grand_lobby.png); two orphaned dark vertical rods hang in midair from the 1F stairwell ceiling; stair flight underside is jagged/unclosed; no center handrail.",
            "-0.25: Classroom/office corridor doors stand open 90 degrees into hallways as featureless handle-less brown planks; ECE instructional labs have flat white ceilings lacking exposed white spiral HVAC ducts/open beams (msktd_2025_05/06.jpg); Duncan 2F teal ceiling soffit corner has visible black Z-fighting.",
            "-0.15: EE 129 cream acoustic wall panels float across an open doorway gap (int_09_g_brick_corridor.png)."
        ]
    },
    "signature_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 0.95,
        "citations": [
            "audit/electrical_engineering/second_pass/sources/msktd/sheet_2019.jpg",
            "audit/electrical_engineering/second_pass/sources/msktd/sheet_2025.jpg",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_04_1f_ece_lab.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_06_1f_corridor_display.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_09_g_brick_corridor.png",
            "audit/electrical_engineering/second_pass/revision_r03/renders_interior/int_02_1f_gold_teaming_lounge.png",
            "audit/electrical_engineering/second_pass/revision_r03/renders_interior/int_05_ee129_lecture_hall.png"
        ],
        "deductions": [
            "-0.30: ECE lab end stools STILL clip directly into both the magenta and navy structural columns (int_04_1f_ece_lab.png).",
            "-0.20: 1F corridor recessed historical display case renders pitch black through dark mirror-like glass with trophies/equipment invisible (int_06_1f_corridor_display.png).",
            "-0.35: Furniture & equipment are overly blocky primitives (Minecraft-box blue armchairs, stacked-box leather sofa, boxy corridor booths, flat-box lab oscilloscopes/monitors, bare box EE 129 podium, straight instead of curved amphitheater EE 129 rows with floating inner seat bottoms lacking pedestals per msktd_2019_04.jpg).",
            "-0.20: 1F gold-origami ceiling is a grid of identical floating V-triangles rather than the sculptural folded acoustic canopy with suspended linear LEDs (msktd_2025_02/10.jpg); Alumni Wall is a blown-out featureless yellow rectangle."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.00,
        "citations": [
            "audit/electrical_engineering/second_pass/review_r03/renders/int_03_g_green_lounge.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/int_06_1f_corridor_display.png",
            "audit/electrical_engineering/second_pass/revision_r03/renders_interior/int_05_ee129_lecture_hall.png",
            "audit/electrical_engineering/second_pass/revision_r03/renders_interior/int_08_duncan_2f_atrium_overlook.png"
        ],
        "deductions": [
            "-0.50: Interior storefront glass acts like a dark opaque mirror instead of clear architectural glass; Duncan glass guardrail is cloudy without stainless posts; EE 129 projection screens are flat solid cyan rectangles; floors lack wood-plank and patterned carpet-tile material fidelity matching MSKTD 2025 photos."
        ]
    },
    "whole_interior_completeness_consistency": {
        "max": 1.0,
        "awarded": 0.75,
        "citations": [
            "audit/electrical_engineering/second_pass/review_r03/renders/plan_01_ground.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/plan_02_first.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/plan_03_second.png",
            "audit/electrical_engineering/second_pass/review_r03/renders/plan_04_third.png"
        ],
        "deductions": [
            "-0.25: Large empty corner zones (SE Ground/1F, Duncan Ground/1F), un-ramped Ground connector threshold, and un-landed Duncan atrium staircase break whole-interior walkthrough consistency."
        ]
    }
}

ext_score = round(sum(v["awarded"] for v in exterior_criteria.values()), 2)
int_score = round(sum(v["awarded"] for v in interior_criteria.values()), 2)
overall = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": False,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": insp["expected_collection_present"],
    "portable_dependencies": (len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["text_scripts"]) == 0),
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": False
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "electrical_engineering",
    "revision": "r03",
    "asset_path": insp["asset_path"],
    "asset_sha256": insp["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": overall,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": "audit/electrical_engineering/second_pass/review_r03/inspection_report.json",
        "render_script": "audit/electrical_engineering/second_pass/review_r03/render_verify.py",
        "sha256_matches_builder": insp["asset_sha256"] == "e636fa078705a7e19abd303936321691ef8fd666357a212025b3082bfc2d7ae4",
        "gis_fid292_and_fid109_verified": True
    },
    "reviewed_views": sorted(os.listdir("audit/electrical_engineering/second_pass/review_r03/renders")),
    "findings": [
        "EXT-1 (NE Front): Move the two 1st-floor louver inserts from the SE (left) side to the NW (right) bays +2/+3 matching purdue_front_2025.jpg; enlarge & brighten 'MAX W AND MAILEEN BROWN FAMILY HALL' to bold bright white spanning D1-D3; add ~30% solid kickplates and realistic compact transoms to D1-D3 doors.",
        "EXT-2 (Duncan SE): Replace 6 single pilasters with 8 coupled pilasters in 4 pairs with fluted capitals (zero pilasters outside the two huge 2-story windows per msktd_2019_10.jpg); upgrade central upper window to 3 columns; replace flat gray attic vents with dark slatted louvers; upgrade classical pediment (broken/stepped crest + geometric grille transom) and brick-faced stair cheeks.",
        "EXT-3 (3-Arch Connector NE): Add prominent projecting stepped limestone keystones at the crown of all 3 semicircular arches and refine center arch double-door + sidelights + arched transom (msktd_2019_09.jpg); make concrete walkway flush (~2-3 cm) rather than floating thick slab.",
        "EXT-4 (SW Service & FID 109 Canopy): Widen FID 109 canopy to span cleanly across all 4 SW connector glazing bays on slender recessed piers (removing bulky center brick column per streetview_south_service_2017.png); add framed doors/vision lites to SE dock, Duncan SW service double door, and NW accessible ground entry; add louver slats to SW alcove vent.",
        "EXT-5 (NW Skybridge & Roof): Add pitched dark-metal roof cap, solid lower fascia, and interior diagonal steel truss bracing to NW skybridge stub (streetview_northwest_corner_2025.png); close dark corner pinhole gaps at hipped-roof inner well miters; make 3-arch connector flat roof dark charcoal and add dark perimeter border on SW 2-story lab bar roof (aerial_world_imagery.png); lower NE brick plaza flush to grade.",
        "INT-1 (Clipping & Structure): Fix lab stool collisions into both magenta and navy structural columns in 1F SW ECE lab; eliminate Duncan 2F floor slab & partition clipping across the tall Duncan NW glazing slot; fix black Z-fighting on Duncan 2F teal soffit corner.",
        "INT-2 (Stairs & Walkthrough): Rebuild Duncan 2F atrium staircase so it has real stringers, a mid-landing, and connects cleanly to the 2F floor (not floating into a solid brick wall); ground the Grand Stairwell balustrade wall flush to Ground floor, remove the 2 floating vertical ceiling rods, close the jagged stair underside soffit, and add center handrail; add ramp/steps across the ~0.35 m Ground floor drop into the 3-arch Connector; add walkable doorway openings into EE 129.",
        "INT-3 (Signature Interiors & Furniture): Make 1F corridor historical display case brightly lit with clear non-mirror glass so shelves/trophies are clearly visible; fix interior storefront glass shader across lounges/corridors/Duncan guardrail (clear architectural glass + stainless guardrail posts); curve EE 129 amphitheater rows with grounded chair pedestals, detailed AV lectern, warm cream acoustic walls (no panel overhanging doorway), and framed screens (not flat cyan); upgrade 1F gold-origami ceiling canopy, exposed white spiral HVAC ducts in ECE labs, Alumni Wall graphics, closed/partially-open corridor doors with handles, and sculpted furniture + floor plank/carpet textures."
    ],
    "uncertainties": [
        "SW service-side street view (2017) predates the 2024 interior renovation; post-2024 exterior preservation is supported by MSKTD 2025 journal and aerial imagery, with minor service-door hardware details remaining photo-estimated."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Wrote {OUT}: ext={ext_score}/10 int={int_score}/10 score={overall}/10 accepted={accepted}")
