import json, os, datetime

OUT = "audit/bell_tower/second_pass/review_r03/result.json"
insp = json.load(open("audit/bell_tower/second_pass/review_r03/inspection_report.json"))

exterior_criteria = {
    "windows_and_openings": {
        "max": 3.0,
        "awarded": 2.65,
        "citations": [
            "modular/bell_tower_work/reference_clock.jpg",
            "audit/bell_tower/second_pass/sources/crops/ref2016_belfry_crop.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_04_belfry_clock_oblique.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_05_clock_closeup.png"
        ],
        "deductions": [
            "-0.20: Clock minute hand stops short of the outer minute dots and both hands have chunky diamond tips rather than the slender pinched-neck pear/spade silhouette + spear pointers in reference_clock.jpg.",
            "-0.15: Clock enclosure lacks continuous horizontal recessed ashlar course joints wrapping all 4 faces above and below the clock panel (separating parapet and louver/hood courses) and lacks the subtle recessed frame border around the rectangular below-clock louver (ref2016_belfry_crop.png)."
        ]
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.00,
        "citations": [
            "audit/bell_tower/second_pass/sources/crops/commons_belfry_crop.png",
            "audit/bell_tower/second_pass/sources/crops/ref2016_belfry_crop.png",
            "research/second_pass/buildings/bell_tower/sources/alumnus_four_bells.jpg",
            "research/second_pass/buildings/bell_tower/sources/purdue_base_plaque.webp",
            "audit/bell_tower/second_pass/review_r03/renders/ext_04_belfry_clock_oblique.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_06_four_bells_close.png",
            "audit/bell_tower/second_pass/review_r03/renders/int_02_plaque_closeup.png"
        ],
        "deductions": [
            "-0.25: Overhead gold steel bell-frame I-beams protrude above the horizontal stone tie-ring with open cantilevered ends visible through the semicircular belfry arches (ext_04, ext_06); in commons_belfry_crop.png and alumnus_four_bells.jpg the gold steel frame sits tucked cleanly inside/behind the inner stone tie-ring.",
            "-0.15: Dark perimeter metal guardrail rises visibly across the open belfry base silhouette in ext_01 and ext_04; absent on the real open belfry (ref2016_belfry_crop.png, commons_belfry_crop.png).",
            "-0.10: Time Capsule bronze floor plaque Heavilon Hall relief is a crude 2-box inverted T rather than a sculpted Gothic tower/gable relief (purdue_base_plaque.webp)."
        ]
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 1.70,
        "citations": [
            "audit/bell_tower/second_pass/sources/crops/ref2016_belfry_crop.png",
            "audit/bell_tower/second_pass/sources/crops/commons_belfry_crop.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_01_full_oblique.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_04_belfry_clock_oblique.png",
            "audit/bell_tower/second_pass/review_r03/renders/int_09_upper_section.png"
        ],
        "deductions": [
            "-0.30: Pyramidal metal roof is slightly too shallow/squat relative to belfry height (~0.63x belfry height in int_09_upper_section.png vs ~0.85x / ~60 deg pitch in ref2016_belfry_crop.png and commons_belfry_crop.png); lowering the belfry roof cornice ~0.8-1.0 m while keeping total height 48.768 m will match the real steep pyramid."
        ]
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.40,
        "citations": [
            "audit/bell_tower/second_pass/sources/crops/official_shaft_crop.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_01_full_oblique.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_03_base_upward_vault.png"
        ],
        "deductions": [
            "-0.10: Brick shaft reads slightly uniform maroon at medium distance compared to the high-contrast variegated red/terracotta/charcoal clinker brick with pale mortar in official_shaft_crop.png."
        ]
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 0.90,
        "citations": [
            "audit/bell_tower/second_pass/review_r03/renders/ext_01_full_oblique.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_04_belfry_clock_oblique.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_07_roof_top_ortho.png"
        ],
        "deductions": [
            "-0.10: Protruding gold I-beam stubs and exterior-visible belfry guardrail detract from upper-tower silhouette accuracy."
        ]
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 2.85,
        "citations": [
            "audit/bell_tower/second_pass/review_r03/renders/plan_02_service_deck.png",
            "audit/bell_tower/second_pass/review_r03/renders/int_08_full_section.png",
            "audit/bell_tower/second_pass/review_r03/renders/int_09_upper_section.png"
        ],
        "deductions": [
            "-0.15: Level 1 lower service deck floor hatch lid sits slightly offset over the central square hatch opening (plan_02_service_deck.png); adjust belfry cornice elevation ~0.8-1.0 m alongside exterior roof pitch."
        ]
    },
    "architectural_structure_walls_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 2.05,
        "citations": [
            "audit/bell_tower/second_pass/review_r03/renders/int_07_belfry_interior.png",
            "audit/bell_tower/second_pass/review_r03/renders/ext_06_four_bells_close.png"
        ],
        "deductions": [
            "-0.25: Overhead gold steel bell-frame I-beams float in empty air at all 8 ends with no physical bearing into the stone belfry piers/tie-ring (int_07_belfry_interior.png).",
            "-0.20: Open octagonal bright sky hole is visible at the apex of the interior spire roof (int_07_belfry_interior.png); seal cleanly with an opaque dark steel apex cap plate."
        ]
    },
    "signature_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 1.75,
        "citations": [
            "audit/bell_tower/second_pass/review_r03/renders/int_05_clock_chamber.png",
            "audit/bell_tower/second_pass/review_r03/renders/plan_03_clock_chamber.png",
            "audit/bell_tower/second_pass/review_r03/renders/int_02_plaque_closeup.png"
        ],
        "deductions": [
            "-0.15: Clock Chamber workbench clips directly into the gray intake louver plenum box on the wall and crowds the ship's ladder base (int_05_clock_chamber.png, plan_03_clock_chamber.png).",
            "-0.10: Floor Time Capsule plaque Heavilon Hall relief is 2 plain rectangles instead of sculpted Gothic tower relief."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 0.90,
        "citations": [
            "audit/bell_tower/second_pass/review_r03/renders/int_03_lower_service_deck.png",
            "audit/bell_tower/second_pass/review_r03/renders/int_04_shaft_stairs.png",
            "audit/bell_tower/second_pass/review_r03/renders/int_08_full_section.png"
        ],
        "deductions": [
            "-0.60: Under native asset lighting alone (without temporary render-script studio fill lights), the 4-tier hollow brick shaft and Lower Service Deck render nearly pitch-black (int_03, int_04, int_08). Boost native bulkhead sconce emission and add realistic industrial LED utility fixtures at every stair tier & lower service deck."
        ]
    },
    "whole_interior_completeness_consistency": {
        "max": 1.0,
        "awarded": 0.85,
        "citations": [
            "audit/bell_tower/second_pass/review_r03/renders/int_08_full_section.png",
            "audit/bell_tower/second_pass/review_r03/renders/plan_03_clock_chamber.png"
        ],
        "deductions": [
            "-0.15: Clock Chamber workbench/plenum collision, dark unlit stair shaft natively, and spire apex daylight leak prevent 10/10 walkthrough polish."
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
    "building_id": "bell_tower",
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
        "inspection_report": "audit/bell_tower/second_pass/review_r03/inspection_report.json",
        "render_script": "audit/bell_tower/second_pass/review_r03/render_verify.py",
        "sha256_matches_builder": insp["asset_sha256"] == "6164e4861934f0c9306ce69efd8a014472251fc5219d017880763547ee9f57a2",
        "gis_rotation_and_height_verified": True
    },
    "reviewed_views": sorted(os.listdir("audit/bell_tower/second_pass/review_r03/renders")),
    "findings": [
        "EXT+INT-1 (Belfry Gold H-Frame): Eliminate the 8 floating cantilevered gold I-beam ends protruding through the open belfry arches (ext_04, ext_06, int_07). Mount the gold steel H-frame cleanly inside/flush with the inner horizontal stone tie-ring with solid steel bearing plates bolted directly into the inner limestone pier faces (commons_belfry_crop.png, alumnus_four_bells.jpg).",
        "EXT-2 (Pyramidal Roof Pitch): Lower the belfry roof cornice ~0.8-1.0 m (keeping total finial height 48.768 m) so the steep pyramidal roof slope reaches ~0.82-0.85x belfry height (~60 deg pitch) matching ref2016_belfry_crop.png and commons_belfry_crop.png.",
        "EXT-3 (Belfry Guardrail Silhouette): Remove the exterior-visible metal guardrail spanning the outer belfry arch base (ext_01, ext_04); keep fall-arrest railing strictly recessed tightly around the interior roof hatch curb so the open belfry silhouette matches ref2016_belfry_crop.png.",
        "EXT-4 (Clock Box Joints & Hands): Add continuous recessed horizontal ashlar course joints wrapping all 4 faces above and below the clock panel + recessed stone border around the below-clock louver (ref2016_belfry_crop.png). Lengthen the minute hand to reach the outer minute dots and sculpt both hands with graceful pinched-neck pear/spade tips & slender pointer/counterweight spears (reference_clock.jpg).",
        "EXT-5 (Brick & Plaque Relief): Increase brick clinker variegation/contrast slightly toward official_shaft_crop.png; replace the 2-box inverted-T Heavilon Hall relief on the Time Capsule floor plaque with a sculpted Gothic tower/gable relief (purdue_base_plaque.webp).",
        "INT-1 (Spire Apex Seal): Close the visible bright octagonal daylight hole at the interior spire roof peak (int_07_belfry_interior.png) cleanly with an opaque dark steel apex cap plate.",
        "INT-2 (Clock Chamber Collision & Level 1 Hatch): Move/narrow the Clock Chamber workbench clear of the gray intake louver plenum box and ship's ladder base (int_05, plan_03); align the Level 1 floor hatch lid squarely over its hatch opening (plan_02).",
        "INT-3 (Native Shaft Lighting): Boost native emissive lighting / add industrial caged LED fixtures across the Lower Service Deck and all 4 brick shaft stair tiers so the walkable shaft is well-illuminated natively without temporary render-script studio fill lights (int_03, int_04, int_08)."
    ],
    "uncertainties": [
        "Internal maintenance stair/platform layout inside the restricted-access 1995 steel-frame shaft is architecturally reconstructed (no public Physical Facilities blueprints); published overall height 160 ft (48.768 m) preserved over conflicting 165 ft timeline entry for manifest/LiDAR consistency."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Wrote {OUT}: ext={ext_score}/10 int={int_score}/10 score={overall}/10 accepted={accepted}")
