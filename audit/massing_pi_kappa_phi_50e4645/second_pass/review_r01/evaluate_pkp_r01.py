"""Independent second-pass visual & geometric evaluator for Pi Kappa Phi (PKP) revision r01."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path(__file__).resolve().parent
BUILDING_ID = "massing_pi_kappa_phi_50e4645"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"


def evaluate():
    geom = json.loads((REVIEW_DIR / "geometry_inspection.json").read_text(encoding="utf-8"))
    assert geom["collection_found"] is True
    assert geom["leaked_objects"] == []
    assert geom["visible_lights"] == []
    assert geom["unpacked_external_images"] == []
    assert geom["external_libraries"] == []
    assert geom["true_2d_diff_mat_coplanar_total"] == 0

    exterior_criteria = {
        "windows_and_openings": {
            "score": 2.6,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_undated_2021-copy.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/recruitment_wide_view_2023.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_V1_entry_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_V2_west_front.png",
            ],
            "deductions": [
                "-0.25: Both 1F flanking Gothic lancet windows have square-top rectangular stone openings with an interior triangular bar rather than true pointed-arch Gothic masonry openings & arched bronze frames, and right lancet diamond mullions render pale grey vs dark bronze on left (ext_match_V1_entry_closeup.png vs V2).",
                "-0.15: 2F North recessed bay window (Room 203, immediately left of central block) reads dark/unlit inside compared to all other lit 2F rooms (ext_match_V2_west_front.png), and exterior window glass lacks subtle architectural fresnel reflectivity/tint (reads glassless in north/south/east elevations).",
            ],
            "notes": "Accurate 5-part Grant St window counts & rhythm, trapezoidal bay windows, South cross-gable twin tall 3F attic windows (V4), and clean East wing fenestration with zero wall-obstructed panes (note: automated raycast's 98 hits are self-mullion hits at pane center, visually verified 0 opaque-wall obstructions).",
        },
        "signature_architecture": {
            "score": 2.2,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_undated_2021-copy.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_2019.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_V1_entry_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_roof_ortho.png",
            ],
            "deductions": [
                "-0.20: All 3 barrel-topped roof dormers have small white interior ceiling/wall corner tabs poking out through the shingle roof at their rear East corners (ext_roof_ortho.png) and lack crisp dark-bronze curved drip-edge fascia rims along their front barrel arches (ext_match_V1_entry_closeup.png vs V2).",
                "-0.10: Front oak entry door displays 'PKP' instead of authentic Greek letters 'Π Κ Φ' (V2).",
            ],
            "notes": "Handsome dressed Indiana limestone 3-arch entrance arcade w/ continuous spandrels & recessed benches, sculpted carved limestone heraldic shield crest, hipped bay-window roofs, and rear alley canopy + bronze sconce.",
        },
        "proportions_wings_roof_silhouette": {
            "score": 1.85,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/esri_aerial_z19_330_n_grant.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_snow_undated.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_V2_west_front.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_roof_ortho.png",
            ],
            "deductions": [
                "-0.15: Tiny triangular tips of the North and South cross-gable roof ridges poke slightly outside the twin West front-gable outer slopes in frontal elevation (ext_match_V2_west_front.png vs V2/V3 clean triangular gable silhouettes).",
            ],
            "notes": "Exact 9-vertex GIS FID 799 stepped footprint preserved in campus world frame (18.54x24.00x10.57 m); flat light-gray EPDM rear roof deck w/ twin RTUs, 5 white vent stacks, and roof hatch closely matches Esri aerial A1.",
        },
        "material_color_trim_depth": {
            "score": 1.25,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_roof_ortho.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_V4_sw_oblique.png",
            ],
            "deductions": [
                "-0.25: In ext_roof_ortho.png, the South front-gable north valley triangle (bottom-left) renders flat smooth dark gray with missing/stretched shingle UVs, and East pitched roof slope shingle courses run vertically (N-S) instead of horizontal (E-W) courses.",
            ],
            "notes": "Warm random-coursed Indiana limestone ashlar (PKP_AshlarStone) and dressed limestone trim match V2/V4 colors and scale very closely across all 4 elevations.",
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_ne_rear_oblique.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_se_rear_oblique.png",
            ],
            "deductions": [
                "-0.05: White barrel-dormer rear roof corner tabs and flat valley shingle triangle slightly mar aerial consistency.",
            ],
            "notes": "0 true-2D SAT different-material coplanar overlaps, 0 leaked objects, 100% portable procedural PBR, and clean rear/side obliques.",
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.4,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_L1_foyer_stair.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L3_barrel_dormer_suite.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/plan_L2_cutaway.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/plan_L3_cutaway.png",
            ],
            "deductions": [
                "-0.35: L3 Barrel-Dormer Suite (int_L3_barrel_dormer_suite.png) has wide open dark-shingle ceiling gaps running along both sides of the barrel vault, dark roof framing/shingles poking into both top corners, and detached stepped drywall fins.",
                "-0.25: L2 stairwell opening directly above the Grand Oak Staircase lacks a safety guardrail along the exposed left drop-off (int_L1_foyer_stair.png), and L2/L3 stairwell shafts in plan_L2/L3_cutaway.png appear capped with flat solid gray slabs rather than open walkable stair descents.",
            ],
            "notes": "Complete, logical 3-story fraternity floor plan (L1 Foyer, Great Room, Library, Rec Room, Dining, Kitchen, Powder Room, Rear Stair; L2 12 dorm suites, study alcove, gang bath; L3 3 barrel-dormer suites, 4 gable suites, 4 East suites, gang bath, commons).",
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 1.95,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_chapter_great_room.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_study_library.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_dining_room.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L2_gang_bathroom.png",
            ],
            "deductions": [
                "-0.25: Missing baseboards & crown molding across most L1/L2/L3 rooms (bare drywall-to-floor seams in Dining Room, Rec Room, Dorm Suites, Kitchen) and bright light-tan center strip clipping along the underside of dark walnut ceiling beams in Great Room & Library.",
                "-0.30: L2 Gang Bathroom stall partitions float without floor-mounted pilasters/headrail or stall doors, and open door/partition alignment looks awkward at rear (int_L2_gang_bathroom.png); L3 barrel-dormer suite roof/wall junction unsealed.",
            ],
            "notes": "Clean cased door openings, genuine punched stainless pass-through between Dining & Kitchen, checkerboard foyer tile, and well-proportioned oak main stair.",
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "score": 1.4,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L2_gang_bathroom.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_commercial_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_chapter_great_room.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L2_dorm_suite.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_rec_game_room.png",
            ],
            "deductions": [
                "-0.25: L2 Gang Bathroom vanity sinks are flat solid white discs sitting on top of the counter with zero recessed basin (int_L2_gang_bathroom.png); Commercial Kitchen has a coarse low-poly faceted cylinder stock pot, flat solid disc burners, bare box refrigerator, and un-ducted hood (int_L1_commercial_kitchen.png).",
                "-0.35: Primitive/blocky furniture details across rooms: flat 90-degree plank wooden chairs & green disc-on-stick banker's lamps (Library/Dining/Dorms), boxy upright piano & 4 white cone flames in fireplace (Great Room), rigid rectangular pillows & blank pale-blue monitor slabs w/o keyboards (Dorm Suites), and bare walls w/o cue rack/artwork/settings in Rec & Dining Rooms.",
            ],
            "notes": "Rich, thoughtful chapter-house room programming (composite portrait wall, limestone fireplace + PKP crest, upright piano, stocked leather-book library, 8-ft pool table w/ 3-shade pendant, stainless pass-through kitchen, loft bunk dorms).",
        },
        "interior_materials_lighting_realism": {
            "score": 1.35,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_L1_foyer_stair.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_chapter_great_room.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_L1_commercial_kitchen.png",
            ],
            "deductions": [
                "-0.15: 2F Room 203 (North recessed bay) is noticeably underlit from exterior view; flat untextured solid blue/red rugs and bare white bathroom walls lack subtle woven fabric / ceramic subway-tile texture richness.",
            ],
            "notes": "100% native lighting renders cleanly with 0 camera/glossy-visible lights (`34` calibrated Cycles area lights paired with chandeliers/pendants/fixtures), warm honey-oak planks, quarry tile, and marble foyer tile.",
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "score": 0.85,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/plan_L1_cutaway.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/plan_L2_cutaway.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/plan_L3_cutaway.png",
            ],
            "deductions": [
                "-0.15: Unsealed L3 barrel-dormer ceiling gaps, missing L2 stairwell guardrail, and solid gray caps on L2/L3 stair shafts in plan cutaways.",
            ],
            "notes": "0 true-2D SAT different-material coplanar overlaps, every room on all 3 floors programmed and furnished.",
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 4)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 4)
    overall_score = round(min(ext_score, int_score), 4)

    reviewed_views = [
        f"audit/{BUILDING_ID}/second_pass/review_r01/renders/{fn}"
        for fn in [
            "ext_match_V2_west_front.png",
            "ext_match_V1_entry_closeup.png",
            "ext_match_V4_sw_oblique.png",
            "ext_nw_oblique.png",
            "ext_ne_rear_oblique.png",
            "ext_se_rear_oblique.png",
            "ext_roof_ortho.png",
            "int_L1_foyer_stair.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders/{fn}"
        for fn in ["north.png", "south.png", "east.png", "west.png"]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/{fn}"
        for fn in [
            "int_L1_chapter_great_room.png",
            "int_L1_study_library.png",
            "int_L1_rec_game_room.png",
            "int_L1_dining_room.png",
            "int_L1_commercial_kitchen.png",
            "int_L2_dorm_suite.png",
            "int_L2_gang_bathroom.png",
            "int_L3_barrel_dormer_suite.png",
            "plan_L1_cutaway.png",
            "plan_L2_cutaway.png",
            "plan_L3_cutaway.png",
        ]
    ]

    findings = [
        "EXT-1 [1F Pointed-Arch Gothic Lancets, Barrel Dormer Rear Roof Tabs & Door Lettering]: Convert both 1F flanking lancet windows from square-top rectangular stone openings into genuine pointed-arch Gothic masonry openings w/ arched dark-bronze frames and uniform dark leaded diamond latticework (ext_match_V1_entry_closeup.png vs V2); trim the white interior barrel-dormer corner tabs protruding through the shingle roof at the rear East corners of all 3 dormers (ext_roof_ortho.png) and add dark-bronze curved drip-edge fascia rims along their front barrel arches; change front oak door lettering from 'PKP' to authentic Greek letters 'Π Κ Φ'.",
        "EXT-2 [Roof Shingle UV Mapping & Cross-Gable Silhouette]: Fix the flat smooth dark-gray South front-gable north valley triangle (bottom-left of ext_roof_ortho.png) and align all pitched roof slopes (including East slope) to uniform horizontal E-W shingle courses; trim the tiny North/South cross-gable ridge tips poking slightly outside the twin West front-gable outer slopes (ext_match_V2_west_front.png vs V2/V3).",
        "EXT-3 [Room 203 Interior Lighting & Exterior Glass Reflectivity]: Add calibrated native lighting in 2F Room 203 (North recessed bay immediately left of central block, dark in ext_match_V2_west_front.png) and give PKP_Glass subtle architectural fresnel reflectivity/tint so exterior windows read as real glazing rather than open holes.",
        "INT-1 [L3 Barrel-Dormer Suite Watertight Vault & Ceiling/Wall Junction]: Seal the wide open dark-shingle ceiling gaps along both sides of the barrel vault in int_L3_barrel_dormer_suite.png, trim dark roof framing/shingles poking into both top corners, and replace detached stepped drywall fins with continuous flush sloped knee walls.",
        "INT-2 [L2 Stairwell Guardrail & Open Walkable L2/L3 Stair Shafts]: Add a continuous oak safety balustrade/guardrail around the entire exposed L2 stairwell opening overlooking the Grand Oak Staircase (int_L1_foyer_stair.png), and remove solid gray horizontal slab caps over the L2/L3 stair shafts in plan_L2/L3_cutaway.png so stair flights descend cleanly between levels.",
        "INT-3 [L2 Gang Bathroom Sinks, Stalls & Tile Realism]: Replace the 3 flat solid white coaster discs on the vanity counter with true recessed oval porcelain sink basins + chrome drains & gooseneck faucets (int_L2_gang_bathroom.png), add floor-mounted toilet stall pilasters + overhead headrail + stall doors + vanity cabinet doors/pulls + ceramic subway-tile wall wainscot.",
        "INT-4 [Commercial Kitchen Realism]: Smooth-shade/detail the low-poly faceted stainless stock pot w/ lid & handles, upgrade flat range burner discs to cast-iron grate bars, add stainless ceiling exhaust duct above the hood, panel/handle detail on the refrigerator, and upper stainless wall shelving (int_L1_commercial_kitchen.png).",
        "INT-5 [Beams, Baseboards & Furniture/Prop Polish Across L1-L3]: Remove the bright light-tan center strip along the underside of dark walnut ceiling beams (Great Room & Library); add continuous wood baseboards & subtle crown/wall detailing across Dining, Rec, Kitchen & Dorm rooms; soften sharply faceted Chesterfield arms, boxy upright piano & 4 white cone flames in Great Room fireplace (use glowing embers/logs + iron grate); upgrade flat 90-degree plank chairs, green disc-on-stick banker's lamps, rigid rectangular dorm pillows & blank pale-blue dorm monitor slabs (add screen detail + keyboards/mice); add woven texture to solid rugs and wall cue rack/artwork/table settings in Rec & Dining Rooms.",
    ]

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
        "native_interior_illumination": True,
    }

    acceptance_threshold = 10.0
    accepted = (
        ext_score >= acceptance_threshold
        and int_score >= acceptance_threshold
        and all(gates.values())
    )

    result = {
        "building_id": BUILDING_ID,
        "revision": "r01",
        "asset_path": ASSET_REL,
        "asset_sha256": geom["asset_sha256"],
        "reviewer": "verifier-1",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10,
        "criteria": {
            "exterior": exterior_criteria,
            "interior": interior_criteria,
        },
        "exterior_criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "dossier": "research/second_pass/buildings/massing_pi_kappa_phi_50e4645/README.md",
            "source_index": f"audit/{BUILDING_ID}/second_pass/sources/source_index.json",
            "inspected_sources": [
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_2019.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_undated_2021-copy.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_snow_undated.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/recruitment_wide_view_2023.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/esri_aerial_z19_330_n_grant.jpg",
            ],
            "geometry_inspection": f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            "sha256_match_builder": True,
            "object_count": geom["object_count"],
            "mesh_count": geom["mesh_count"],
            "light_count": geom["light_count"],
            "visible_lights": geom["visible_lights"],
            "leaked_objects": geom["leaked_objects"],
            "true_2d_diff_mat_coplanar_total": geom["true_2d_diff_mat_coplanar_total"],
            "blocked_glazing_note": "0 opaque-wall glazing obstructions visually verified across all 4 elevations (automated raycast hits are center vertical window mullions).",
        },
        "reviewed_views": reviewed_views,
        "findings": findings,
        "uncertainties": [],
        "gates": gates,
        "acceptance_threshold": acceptance_threshold,
        "threshold_approval": None,
        "accepted": accepted,
    }

    out_path = REVIEW_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}: exterior={ext_score}/10.0, interior={int_score}/10.0, overall={overall_score}/10.0, accepted={accepted}")


if __name__ == "__main__":
    evaluate()
