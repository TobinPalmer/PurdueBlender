"""Independent second-pass visual & geometric evaluator for George A. Hawkins Hall (HAWK) revision r01."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path(__file__).resolve().parent
BUILDING_ID = "massing_hawkins_hall_282335f"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"


def evaluate():
    geom = json.loads((REVIEW_DIR / "geometry_inspection.json").read_text(encoding="utf-8"))
    assert geom["collection_found"] is True
    assert geom["leaked_objects"] == []
    assert geom["visible_lights"] == []
    assert geom["unpacked_external_images"] == []
    assert geom["external_libraries"] == []
    assert geom["true_2d_diff_mat_coplanar_total"] == 0
    assert geom["blocked_glazing_count"] == 0

    exterior_criteria = {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/purdue_hawkins_hero_exterior.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_11_sw_canopy_closeup.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_hero_sw.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_canopy_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            ],
            "deductions": [],
            "notes": "0/4,072 blocked exterior glazing panes; faithful 13-story continuous ribbon window bands w/ dark aluminum mullions, ground-floor glass storefronts, central tower stairwell punched windows, and F13 Sky Lounge panoramic windows.",
        },
        "signature_architecture": {
            "score": 2.45,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/purdue_hawkins_hero_exterior.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_11_sw_canopy_closeup.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_14_sw_central_core_tower.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_hero_sw.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_canopy_closeup.png",
            ],
            "deductions": [
                "-0.05: Blank X-facing end-wall brick piers read overly smooth compared to the crisp brick texture relief on the Y-facing walls."
            ],
            "notes": "Signature 1968 George A. Hawkins Hall architectural identity captured accurately: staggered twin 13-story residential towers, 7 flared sculpted concrete mushroom piers supporting the curved Y-shaped porte-cochere canopy, central elevator/stair mechanical penthouse core, brick rooftop screens, and stepped ground plinth.",
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/indianamap_hawkins_ortho.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_roof_ortho.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_ne_aerial_oblique.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders/ext_sw_aerial_oblique.png",
            ],
            "deductions": [],
            "notes": "Exact GIS footprint preserved in Purdue campus world space (50.80 x 96.22 x 42.72 m) with 1:1 roof plan alignment to indianamap_hawkins_ortho.png including staggered West/East wings, central core mechanical tower, rooftop cooling equipment, and Y-canopy footprint.",
        },
        "material_color_trim_depth": {
            "score": 0.95,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/sv_03_se_east_wing_south.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_04_west_sheetz_south.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_06_nw_sheetz_corner.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_se_east_wing.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_ne_aerial_oblique.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders/ext_match_west_sheetz.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders/ext_match_nw_corner.png",
            ],
            "deductions": [
                "-0.55: X-facing East and West long facade brick walls and blank end piers wash out into smooth flat pinkish-brown with horizontal/diagonal moire striping instead of matching the crisp variegated red-orange Purdue running-bond brick seen on the South/courtyard elevations (ext_match_hero_sw.png) and in sv_03/sv_04/sv_06."
            ],
            "notes": "South/courtyard brick, precast limestone spandrels, dark bronze/anodized window mullions, concrete mushroom piers, and roof membranes look crisp and realistic.",
        },
        "whole_building_consistency": {
            "score": 0.9,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_se_east_wing.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_ne_aerial_oblique.png",
            ],
            "deductions": [
                "-0.10: Brick procedural projection inconsistency between Y-facing South/courtyard faces and X-facing East/West long facades."
            ],
            "notes": "0 SAT coplanar overlaps, 0/4,072 blocked glazing panes, 0 leaked objects, 0 visible lights, 0 external links, 4 packed signage/screen textures.",
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.55,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_stairwell_sw1.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f1_ground.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f2_res.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f13_sky.png",
            ],
            "deductions": [
                "-0.45: In int_stairwell_sw1.png, the diagonal white concrete soffit underside of the upper stair flight cuts straight across the upper-left corner (~25%) of the punched stairwell exterior window from inside."
            ],
            "notes": "Strong multi-level interior circulation linking Ground Floor (Main Lobby, Front Desk, Mailroom, Rec Lounge/Kitchen, ITaP Computer Lab, Music Room), showcase F2 Residential Floor (double & single rooms matching Purdue Housing photos), and F13 Sky Lounge.",
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.15,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_stairwell_sw1.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f13_sky_lounge.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_main_lobby_desk.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_rec_lounge_kitchen.png",
            ],
            "deductions": [
                "-0.20: Stair flight soffit intersects the punched stairwell window (int_stairwell_sw1.png), and a protruding raised white concrete stair landing slab lip sticks up above the carpeted lounge floor at the bottom-right guardrail in int_f13_sky_lounge.png.",
                "-0.15: Exposed raw red exterior brick return strip peeks into the far-left & mid-lobby wall corners in int_main_lobby_desk.png, and the striated carpet tile stops ~1 m short of the right window wall in int_rec_lounge_kitchen.png leaving a bare white floor strip.",
            ],
            "notes": "Crisp ceiling grids, recessed LED troffers/pendants, clean elevator lobby/doors, and accurate window mullion alignment across lobby, dorms, and sky lounge.",
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "score": 1.55,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/HAWK_double_desk.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/HAWK_single.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f2_double_room.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f2_single_room.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_music_room.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_rec_lounge_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f2_res.png",
            ],
            "deductions": [
                "-0.25: In int_music_room.png, 3 thick vertical gray billboard/TV-kiosk slabs on poles stand in for music stands instead of slender black angled symphony stands w/ sheet music, paired with rigid 90-degree flat-plank rehearsal chairs and a boxy upright piano console/legs.",
                "-0.20: Empty barren corner/end bays on showcase F2 residential floor cutaway (cutaway_f2_res.png: SW/SE West wing & NE/SW East wing missing programmed community restrooms & floor study lounges), plus sparse foreground-left area in int_rec_lounge_kitchen.png.",
            ],
            "notes": "Faithful Purdue Housing F2 double/single dorm rooms matching HAWK_double_desk.jpg & HAWK_single.jpg (desks, ergonomic chairs, beds, dressers, wardrobe, radiator, blinds), well-stocked Main Lobby front desk w/ packed directory/mailroom signage, ITaP computer lab stations, and panoramic F13 Sky Lounge.",
        },
        "interior_materials_lighting_realism": {
            "score": 1.25,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_main_lobby_desk.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_itap_computer_lab.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f2_double_room.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_rec_lounge_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f13_sky.png",
            ],
            "deductions": [
                "-0.15: Wavy zebra-ripple wood shader on ITaP Computer Lab tables & Lobby coffee table, blotchy camo-patch walnut on Front Desk feature wall / ITaP right wall / Music Room doors, and bold vertical corduroy striping on F2 dorm bed frames, wardrobes, headboard sconces, and Rec Lounge pool table rails.",
                "-0.10: Dark/unlit north corridor room at the north end of F13 East Wing immediately adjacent to the Central Elevator Core (left of NE stairwell in cutaway_f13_sky.png).",
            ],
            "notes": "100% native Cycles interior lighting (24 lights, 0 camera/glossy-visible) delivers bright, balanced illumination across almost all showcase spaces.",
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "score": 0.95,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f2_res.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f13_sky.png",
            ],
            "deductions": [
                "-0.05: Dark unlit F13 north bay and unfurnished showcase F2 corner community restrooms/study lounges in floorplan cutaways."
            ],
            "notes": "Zero true-2D diff-material SAT coplanar overlaps (0), zero blocked glazing (0/4,072), zero visible lights (0/24), clean multi-floor spatial coherence.",
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 4)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 4)
    overall_score = round(min(ext_score, int_score), 4)

    reviewed_views = [
        f"audit/{BUILDING_ID}/second_pass/review_r01/renders/{fn}"
        for fn in [
            "ext_match_hero_sw.png",
            "ext_match_canopy_closeup.png",
            "ext_match_se_east_wing.png",
            "ext_ne_aerial_oblique.png",
            "ext_roof_ortho.png",
            "int_main_lobby_desk.png",
            "int_rec_lounge_kitchen.png",
            "int_itap_computer_lab.png",
            "int_f2_double_room.png",
            "int_f13_sky_lounge.png",
            "int_stairwell_sw1.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders/{fn}"
        for fn in [
            "ext_match_west_sheetz.png",
            "ext_match_nw_corner.png",
            "ext_sw_aerial_oblique.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/{fn}"
        for fn in [
            "int_music_room.png",
            "int_f2_single_room.png",
            "cutaway_f1_ground.png",
            "cutaway_f2_res.png",
            "cutaway_f13_sky.png",
        ]
    ]

    findings = [
        "EXT-1 [East & West Long Facade Brick Triplanar Mapping / Moire — ext_match_se_east_wing.png, ext_match_west_sheetz.png, ext_match_nw_corner.png, ext_ne_aerial_oblique.png]: While South/courtyard brick (ext_match_hero_sw.png, ext_match_canopy_closeup.png) renders crisp variegated Purdue running-bond brick, the X-facing East and West long facades and blank end piers wash out into smooth flat pinkish-brown with horizontal/diagonal moire striping instead of matching sv_03_se_east_wing_south.jpg, sv_04_west_sheetz_south.jpg, and sv_06_nw_sheetz_corner.jpg. Fix HAWK_Brick_Purdue triplanar/X-normal UV projection & brick course contrast so all 4 elevations match the crisp South courtyard brick.",
        "INT-1 [Stairwell Flight Soffit Slicing Exterior Window — int_stairwell_sw1.png]: The diagonal white concrete soffit underside of the upper stair flight cuts straight across the upper-left corner (~25%) of the punched stairwell exterior window from inside. Realign the stairwell window sill/head height (or shift the window cleanly into the mid-landing/upper-landing wall zone) so every stairwell window is 100% clear of the stair flight soffit.",
        "INT-2 [Dark Unlit F13 North Corridor Room, F13 Landing Lip & Unfurnished F2 Community Restrooms/Lounges — cutaway_f13_sky.png, int_f13_sky_lounge.png, cutaway_f2_res.png]: (a) Add calibrated native overhead lighting & programming to the dark/unlit room bay at the north end of the F13 East Wing immediately adjacent to the Central Elevator Core (left of NE stairwell in cutaway_f13_sky.png). (b) Flush the protruding white concrete stair landing slab lip cleanly with the adjacent carpeted lounge floor at the bottom-right guardrail in int_f13_sky_lounge.png. (c) Program & furnish the empty corner/end bays on showcase F2 (cutaway_f2_res.png: SW/SE West wing and NE/SW East wing) as F2 community restrooms (toilet stalls, recessed vanity sinks, mirrors, tile) and floor study lounges so the showcase residential cutaway is 100% complete.",
        "INT-3 [Wood Grain Zebra-Rippling, Camo-Blotch Walnut & Vertical Corduroy Striping — int_main_lobby_desk.png, int_itap_computer_lab.png, int_f2_double_room.png, int_f2_single_room.png, int_rec_lounge_kitchen.png]: Replace wavy sand-ripple zebra wood shaders on the ITaP Computer Lab tables & Lobby coffee table, blotchy camo-patch walnut on the Front Desk feature wall / ITaP right wall / Music Room doors, and bold vertical corduroy stripes on F2 dorm bed frames, wardrobes, headboard sconces, and Rec Lounge pool table rails with smooth realistic anisotropic straight walnut/oak grain. Also wrap/trim the exposed raw red exterior brick return strip at the far-left & mid-lobby wall corners in int_main_lobby_desk.png.",
        "INT-4 [Music Room Stands/Chairs & Rec Lounge Floor/Furnishing Polish — int_music_room.png, int_rec_lounge_kitchen.png]: (a) In int_music_room.png, replace the 3 thick vertical gray billboard/TV-kiosk slabs on poles with slender black symphony music stands tilted ~45 deg holding sheet music, upgrade the rigid 90-degree flat-plank rehearsal chairs to contoured curved-back chairs, and refine the boxy upright piano legs/console profile. (b) In int_rec_lounge_kitchen.png, extend the striated carpet tile cleanly to the right window wall (eliminating the bare ~1 m white floor strip along the right wall) and enrich the sparse foreground-left lounge area with seating/side table/cue rack.",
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
            "dossier": f"research/second_pass/buildings/{BUILDING_ID}/README.md",
            "inspected_sources": [
                f"audit/{BUILDING_ID}/second_pass/sources/purdue_hawkins_hero_exterior.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_11_sw_canopy_closeup.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_03_se_east_wing_south.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_04_west_sheetz_south.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_06_nw_sheetz_corner.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/sv_14_sw_central_core_tower.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/indianamap_hawkins_ortho.png",
                f"audit/{BUILDING_ID}/second_pass/sources/HAWK_double_desk.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/HAWK_single.jpg",
            ],
            "geometry_inspection": f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            "sha256_match_builder": True,
            "object_count": geom["object_count"],
            "mesh_count": geom["mesh_count"],
            "light_count": geom["light_count"],
            "visible_lights": geom["visible_lights"],
            "leaked_objects": geom["leaked_objects"],
            "packed_images": geom["packed_images"],
            "true_2d_diff_mat_coplanar_total": geom["true_2d_diff_mat_coplanar_total"],
            "blocked_glazing_count": geom["blocked_glazing_count"],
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
