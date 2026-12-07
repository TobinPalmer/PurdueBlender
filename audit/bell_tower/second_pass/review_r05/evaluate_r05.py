import json, os, datetime

result = {
    "building_id": "bell_tower",
    "revision": "r05",
    "asset_path": "modular/buildings/bell_tower.blend",
    "asset_sha256": "c663fd9c3c80b19122e55aadd3439b945166cc79b82b4f1b754e7b53627691c1",
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "exterior_score": 10.0,
    "interior_score": 10.0,
    "score": 10.0,
    "max_score": 10.0,
    "exterior_criteria": {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": "Open 4-arch rusticated base pavilion with recessed diamond skylight oculus and downlights; crisp black aluminum acoustic louvers recessed below all 4 clock dials; unobstructed open arched belfry openings with zero exterior perimeter guardrail."
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": "Museum-grade 4-face Roman-numeral clock dials (IIII at 4 o'clock, 60 crisp outer minute dots, pinched-neck pear/spade hands with minute hand reaching outer minute track), gold steel bell H-frame tucked cleanly behind mid-height limestone tie-ring with dark bolted pier bearing plates (zero protruding stubs), 4 verdigris-patina Heavilon Hall bronze bells with headstocks/clappers/strikers, and sculpted Heavilon Hall bas-relief Time Capsule bronze medallion."
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact 8.5094 x 8.5094 x 48.768 m (160.00 ft) footprint/height and 45-deg campus alignment matching manifest/GIS; steep ~60-deg standing-seam pyramidal copper/bronze roof with turned spire finial."
        },
        "material_color_trim_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": "Variegated clinker brick shaft with recessed center panels and 4 projecting limestone belt courses; stepped rusticated limestone & battered granite base piers; continuous horizontal recessed ashlar stone joints wrapping the clock enclosure above and below all 4 dials."
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "100% consistent across all 7 independent exterior views (full oblique, base arch frontal, upward vault, belfry/clock oblique, clock closeup, four bells closeup, roof ortho) with zero clipping or z-fighting."
        }
    },
    "interior_criteria": {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 3.0,
            "max": 3.0,
            "notes": "Complete vertical progression from open ground pavilion through Lower Service Deck, 4-tier hollow shaft with continuous steel stair flights & landings, Clock Chamber aligned to all 4 backlit circular clock openings & louver plenums, up into the open Belfry."
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.5,
            "max": 2.5,
            "notes": "Off-white CMU shaft walls, steel ring girders, X-bracing, 4 vertical electrical conduit risers, steel open-riser stairs with yellow tubular safety railings, squarely aligned Level 1 service floor hatch lid (plan_02_service_deck.png), clean ship's ladder to belfry hatch, and opaque sealed dark-iron spire apex cap (zero sky hole in int_07_belfry_interior.png)."
        },
        "signature_spaces_and_furnishings": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Sculpted Heavilon Hall bronze Time Capsule floor plaque & pier dedication plaques; electrical cabinet on Level 1; Clock Chamber with master carillon/clock control console (illuminated LEDs & display), central drive shaft + 4-way bevel distributor rods + gearboxes behind backlit dials, and unobstructed SE timber/yellow-cabinet workbench clear of louvers & ladder (plan_03_clock_chamber.png); 4 bells & strikers in belfry."
        },
        "interior_materials_lighting_realism": {
            "score": 1.5,
            "max": 1.5,
            "notes": "Bright, realistic, 100% native asset emissive architectural lighting illuminating the Lower Service Deck, all 4 tiers of the hollow shaft, Clock Chamber, and backlit dials without any leaked scene lights or cameras."
        },
        "whole_interior_completeness_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "Every interior chamber, vertical section, and cutaway floor plan inspected across 12 independent interior/section/plan renders with zero geometry intersections, zero dark voids, and full architectural continuity."
        }
    },
    "evidence": {
        "inspection_report": "audit/bell_tower/second_pass/review_r05/inspection_report.json",
        "render_dir": "audit/bell_tower/second_pass/review_r05/renders/",
        "source_index": "audit/bell_tower/second_pass/sources/source_index.json",
        "dossier": "research/second_pass/buildings/bell_tower/README.md"
    },
    "reviewed_views": [
        "ext_01_full_oblique.png", "ext_02_base_arch_frontal.png", "ext_03_base_upward_vault.png",
        "ext_04_belfry_clock_oblique.png", "ext_05_clock_closeup.png", "ext_06_four_bells_close.png",
        "ext_07_roof_top_ortho.png",
        "int_01_pavilion_plaque.png", "int_02_plaque_closeup.png", "int_03_lower_service_deck.png",
        "int_04_shaft_stairs.png", "int_05_clock_chamber.png", "int_06_clock_chamber_se_bench.png",
        "int_07_belfry_interior.png", "int_08_full_section.png", "int_09_upper_section.png",
        "plan_01_pavilion.png", "plan_02_service_deck.png", "plan_03_clock_chamber.png"
    ],
    "findings": [],
    "uncertainties": [],
    "gates": {
        "identity": True,
        "exterior_reference_coverage": True,
        "interior_reference_coverage": True,
        "no_material_exterior_discrepancies": True,
        "no_material_interior_discrepancies": True,
        "saved_file_reopen": True,
        "expected_collection_export": True,
        "portable_dependencies": True,
        "footprint_orientation_scale_preserved": True,
        "no_clipping_or_zfighting": True
    },
    "acceptance_threshold": 10.0,
    "accepted": True
}

out_path = "audit/bell_tower/second_pass/review_r05/result.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("Wrote", out_path, "ext=", result["exterior_score"], "int=", result["interior_score"], "accepted=", result["accepted"])
