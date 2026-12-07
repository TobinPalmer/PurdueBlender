"""Independent second-pass evaluator for Purdue Armory (armory), revision r04."""
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
ASSET_PATH = REPO / "modular" / "buildings" / "armory.blend"
OUT_PATH = Path(__file__).resolve().parent / "result.json"
INSP_PATH = Path(__file__).resolve().parent / "geometry_inspection.json"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def evaluate() -> dict:
    digest = sha256(ASSET_PATH)
    insp = json.loads(INSP_PATH.read_text())
    assert digest == "4296b7b75ec4131e48e108957c4945ca461e1c809528c0b7de78a2292b34f1cd", f"SHA mismatch: {digest}"

    exterior_criteria = {
        "windows_and_openings": {
            "max": 3.0,
            "awarded": 2.30,
            "citations": [
                "gsv_south_sw_winter.jpg, gsv_west_headhouse.jpg, gsv_west_mid_south.jpg, gsv_west_2026_yaw90.jpg, gsv_east_south.jpg, gsv_east_mid.jpg, gsv_nw_northface.jpg",
                "review_r04/renders/ext_detail_east_mid.png, ext_detail_west_bay1_junction.png, ext_detail_west_mid_banners.png, ext_detail_south_portal.png",
            ],
            "deductions": [
                "-0.25: East Drill Hall Bedford limestone plinth water-table band clips horizontally straight across BOTH the Bay 5 double exit doors and the Bay 6 utility door (ext_detail_east_mid.png).",
                "-0.20: East and West Headhouse return Floor 2 segmental-arched windows have only 1 center vertical mullion (missing multi-pane muntin grid visible in gsv_west_mid_south.jpg & gsv_east_south.jpg), and Floor 1 paired windows have only a single cross-bar instead of the fine multi-pane grids in gsv_west_headhouse.jpg (ext_detail_west_bay1_junction.png, int_l2_wardroom_windows.png).",
                "-0.15: West Drill Hall Bay 5 bricked-in doorway is modeled only as a ~0.8m brick rectangle cutting the plinth instead of the full ~2.2m recessed bricked-in doorway rising into the brick wall (gsv_west_2026_yaw90.jpg), plus tiny black corner notches at top-left/top-right of every West bricked-in ribbon window recess (ext_detail_west_mid_banners.png).",
                "-0.10: West Bay 1 exit stoop lacks matching south-side steps, door handles/push-bars, and centered light fixture above the doors shown in gsv_west_mid_south.jpg (ext_detail_west_bay1_junction.png).",
            ],
        },
        "signature_architecture": {
            "max": 2.5,
            "awarded": 1.95,
            "citations": [
                "gsv_nw_northface.jpg, gsv_east_mid.jpg, gsv_west_mid_south.jpg, earchives_146_ext_1918.jpg",
                "review_r04/renders/ext_match_nw_northface.png, ext_detail_east_mid.png, ext_detail_south_portal.png, ext_detail_west_bay1_junction.png",
            ],
            "deductions": [
                "-0.20: Missing the signature second parallel inset limestone stringcourse line running ~0.5 m below the raking stepped gable coping and stepping into the corner parapets on the North (and South) Drill Hall gables (gsv_nw_northface.jpg vs ext_match_nw_northface.png).",
                "-0.15: Clerestory monitor side walls read as dark blue-black open glass with heavy mullions instead of the distinctive light silver-grey ribbed/louvered/translucent cladding seen in gsv_east_mid.jpg (ext_detail_east_mid.png, ext_match_nw_northface.png).",
                "-0.10: Headhouse corner & center raised stone cartouche piers are plain flat stacked slabs (lacking sculpted relief/border detail seen in gsv_west_mid_south.jpg) and South portal wall sconces read as oversized flat white glowing rectangles (ext_detail_south_portal.png).",
                "-0.10: Jet-black rectangular gap/clipping artifacts flanking the upper corner piers on the West/East Headhouse returns (ext_detail_west_bay1_junction.png) and tiny black corner artifacts on every South frieze panel (ext_detail_south_portal.png).",
            ],
        },
        "proportions_wings_roof_silhouette": {
            "max": 2.0,
            "awarded": 1.90,
            "citations": [
                "esri_aerial_armory.png, audit/armory/purdue_gis_feature_207.json",
                "review_r04/renders/ext_roof_ortho.png, ext_match_south_sw.png",
                "review_r04/geometry_inspection.json (max_gis_error_m=0.3109)",
            ],
            "deductions": [
                "-0.10: Minor ~0.31 m corner offset against GIS ring's slight ~0.3 deg rotation and unmeasured photogrammetric height uncertainty (honestly noted in dossier).",
            ],
        },
        "material_color_trim_depth": {
            "max": 1.5,
            "awarded": 1.25,
            "citations": [
                "review_r04/geometry_inspection.json",
                "review_r04/renders/ext_detail_west_bay1_junction.png, ext_detail_south_portal.png",
            ],
            "deductions": [
                "-0.25: 85 coplanar limestone-vs-brick overlaps in Armory_Exterior_DrillHall and 13 in Armory_Exterior_Headhouse producing visible black corner artifacts on West/East upper corner piers and South frieze panels, plus black/white speckled artifacts on West Headhouse center windows.",
            ],
        },
        "whole_building_consistency": {
            "max": 1.0,
            "awarded": 0.85,
            "citations": [
                "review_r04/renders/ext_match_south_sw.png, ext_detail_east_mid.png, ext_detail_west_bay1_junction.png, ext_match_nw_northface.png",
            ],
            "deductions": [
                "-0.15: East plinth-through-door clipping, West corner pier black slots, and missing North parallel gable trim degrade closeup 360-degree consistency.",
            ],
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "max": 3.0,
            "awarded": 2.15,
            "citations": [
                "earchives_2498_int_slide.jpg, earchives_2410_int_1935.jpg",
                "review_r04/renders/int_west_stairwell.png, int_drill_hall_north_end.png",
                "revision_r04/renders_interior/cutaway_level1_headhouse.png, cutaway_level2_headhouse.png",
            ],
            "deductions": [
                "-0.50: West (and East) stairwell flights ram straight into the underside of the Level 2 concrete floor slab with no full stairwell cutout (jagged stair steps clipping into slab), floating handrail vanishes into slab, and stair steps cut straight across the exterior West window opening (int_west_stairwell.png).",
                "-0.20: Level 1 cutaway shows an unexplained ~1.5 m wide pitch-black enclosed dead void running between the E-W corridors and the Drill Hall wall with no doors, rooms, or lighting (cutaway_level1_headhouse.png).",
                "-0.15: Reviewing dais and 6 flags sit directly in front of the North arched overhead vehicle/service portal blocking its clear interior entry (int_drill_hall_north_end.png).",
            ],
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "max": 2.5,
            "awarded": 1.55,
            "citations": [
                "review_r04/renders/int_l1_corridor_west.png, int_west_stairwell.png, int_l2_foyer_balcony.png, int_l2_wardroom_windows.png",
                "review_r04/geometry_inspection.json",
            ],
            "deductions": [
                "-0.35: Level 1 and Level 2 headhouse corridors are barren white drywall tunnels lacking baseboards, oak wainscot, ceiling grid/trim, and door frames/doors on the stairwell and foyer openings (raw unframed rectangular cutouts in drywall), plus a black clipping notch at the top of the Classroom 101 corridor door jamb (int_l1_corridor_west.png, int_l2_foyer_balcony.png).",
                "-0.35: Broken stairwell slab cutout, missing balusters/guardrails on stair flights, and missing stairwell fire doors (int_west_stairwell.png).",
                "-0.25: Coplanar z-fighting geometry across interior meshes (77 AR_Acoustic_Ceiling vs AR_Interior_Plaster, 37 AR_Brick_Interior vs AR_Concrete, 30 AR_Dark_Oak_Wood vs AR_Interior_Plaster) plus black z-fighting dots at interior window sill/arch corners (int_l2_wardroom_windows.png).",
            ],
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "max": 2.0,
            "awarded": 1.30,
            "citations": [
                "gsv_nw_northface.jpg, earchives_2498_int_slide.jpg",
                "review_r04/renders/int_drill_hall_north_end.png, int_l2_foyer_balcony.png, int_l2_wardroom_windows.png",
                "revision_r04/renders_interior/int_classroom_101.png, int_main_lobby.png",
            ],
            "deductions": [
                "-0.20: North arched window 'PURDUE ROTC' sign is modeled as 10 blank solid tan rectangles instead of readable PURDUE / ROTC block letters visible in gsv_nw_northface.jpg (int_drill_hall_north_end.png).",
                "-0.20: Level 2 Upper Foyer chandelier is a coarse low-poly octagonal brass ring with plain white cylinders, and benches are bare flat planks on black blocks (int_l2_foyer_balcony.png).",
                "-0.15: Ceremonial flags on the Drill Hall dais and in the Wardroom are flat rigid square colored paddles sticking sideways off sticks instead of draped/angled ceremonial flags with finials & bases (int_drill_hall_north_end.png, int_l2_wardroom_windows.png).",
                "-0.15: Blocky primitive classroom/wardroom chairs (flat 90-deg planks on square pegs), featureless cube podium, frameless whiteboard without marker tray, and plain cylindrical trophy placeholders (int_classroom_101.png, int_main_lobby.png).",
            ],
        },
        "interior_materials_lighting_realism": {
            "max": 1.5,
            "awarded": 1.00,
            "citations": [
                "review_r04/renders/int_native_drill_hall.png, int_drill_hall_north_end.png, int_l1_corridor_west.png",
                "earchives_1478_truss_1928.jpg",
            ],
            "deductions": [
                "-0.35: Native Drill Hall lighting rendered without injected review area lights is pitch dark (int_native_drill_hall.png) — built-in high-bay luminaires provide negligible illumination.",
                "-0.15: Visible brick procedural moire/stretching on the large North interior gable wall (missing interior brick gable corbeling/pilasters seen in earchives_1478_truss_1928.jpg) and missing corridor exit signs/room plaques.",
            ],
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "max": 1.0,
            "awarded": 0.55,
            "citations": [
                "review_r04/renders/int_west_stairwell.png, int_l1_corridor_west.png, int_native_drill_hall.png",
            ],
            "deductions": [
                "-0.45: Stairwells colliding into Level 2 floor slab break walkable multi-floor circulation; barren unframed corridors and coplanar geometry overlaps prevent 10/10 walkthrough polish.",
            ],
        },
    }

    ext_score = round(sum(c["awarded"] for c in exterior_criteria.values()), 2)
    int_score = round(sum(c["awarded"] for c in interior_criteria.values()), 2)
    score = min(ext_score, int_score)

    gates = {
        "identity": "PASS",
        "exterior_reference_coverage": "PASS",
        "interior_reference_coverage": "PASS",
        "no_material_exterior_discrepancies": "FAIL",
        "no_material_interior_discrepancies": "FAIL",
        "saved_file_reopen": "PASS",
        "expected_collection_export": "PASS",
        "portable_dependencies": "PASS",
        "footprint_orientation_scale_preserved": "PASS",
        "no_clipping_or_zfighting": "FAIL",
    }

    accepted = (ext_score == 10.0 and int_score == 10.0 and all(v == "PASS" for v in gates.values()))

    result = {
        "building_id": "armory",
        "revision": "r04",
        "asset_path": "modular/buildings/armory.blend",
        "asset_sha256": digest,
        "reviewer": "verifier-3",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "exterior_score": ext_score,
        "interior_score": int_score,
        "score": score,
        "max_score": 10,
        "exterior_criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "source_index": "audit/armory/second_pass/sources/source_index.json",
            "verified_sources_inspected": [
                "esri_aerial_armory.png",
                "gsv_south_sw_winter.jpg, gsv_south_entry_close.jpg",
                "gsv_west_headhouse.jpg, gsv_west_mid_south.jpg, gsv_west_2026_yaw90.jpg",
                "gsv_nw_northface.jpg",
                "gsv_east_south.jpg, gsv_east_mid.jpg, gsv_east_north.jpg",
                "earchives_146_ext_1918.jpg, earchives_1478_truss_1928.jpg, earchives_2410_int_1935.jpg, earchives_2498_int_slide.jpg",
                "audit/armory/purdue_gis_feature_207.json",
            ],
            "geometry_inspection": "audit/armory/second_pass/review_r04/geometry_inspection.json",
            "object_count": insp["object_count"],
            "total_verts": insp["total_verts"],
            "total_faces": insp["total_faces"],
            "max_gis_error_m": insp["max_gis_error_m"],
            "same_normal_coplanar_pairs": sum(insp["same_normal_coplanar_pair_counts"].values()),
        },
        "reviewed_views": [
            "review_r04/renders/ext_match_south_sw.png",
            "review_r04/renders/ext_detail_south_portal.png",
            "review_r04/renders/ext_detail_west_bay1_junction.png",
            "review_r04/renders/ext_detail_west_mid_banners.png",
            "review_r04/renders/ext_match_nw_northface.png",
            "review_r04/renders/ext_detail_east_mid.png",
            "review_r04/renders/ext_roof_ortho.png",
            "review_r04/renders/int_native_drill_hall.png",
            "review_r04/renders/int_drill_hall_north_end.png",
            "review_r04/renders/int_l1_corridor_west.png",
            "review_r04/renders/int_west_stairwell.png",
            "review_r04/renders/int_l2_foyer_balcony.png",
            "review_r04/renders/int_l2_wardroom_windows.png",
            "review_r04/renders/cutaway_l1.png",
            "review_r04/renders/cutaway_l2.png",
        ],
        "findings": [
            "EXT-1 (CRITICAL CLIPPING — East Drill Hall doors): Cut the Bedford limestone plinth water-table band cleanly at East Bay 5 double exit doors and Bay 6 utility door so stone no longer slices horizontally across the doors (ext_detail_east_mid.png).",
            "EXT-2 (East/West Headhouse window muntins): Add the full multi-pane cream sash muntin grids to all East & West Headhouse Floor 1 paired windows and Floor 2 segmental-arched windows matching gsv_west_headhouse.jpg, gsv_west_mid_south.jpg, and gsv_east_south.jpg (currently only 1 vertical bar on Floor 2).",
            "EXT-3 (North & South stepped gables): Add the signature parallel inset limestone stringcourse line running ~0.5 m below the raking stepped gable coping and stepping down into the corner parapets matching gsv_nw_northface.jpg.",
            "EXT-4 (West Drill Hall wall & Bay 1 stoop): Raise the West Bay 5 bricked-in doorway to full ~2.2 m door height with recessed brick surround (matching gsv_west_2026_yaw90.jpg); eliminate the tiny black corner notches at top-left/top-right of every West bricked-in ribbon window recess; add south-side steps, door hardware, and centered overhead light fixture to the West Bay 1 exit stoop (gsv_west_mid_south.jpg).",
            "EXT-5 (Clerestory monitor, corner piers & frieze): Make the clerestory monitor exterior side walls read closer to the bright silver-grey louvered/ribbed cladding in gsv_east_mid.jpg while preserving interior skylight illumination; eliminate jet-black clipping slots flanking the West/East upper corner piers and tiny black corner gaps on South frieze panels; refine raised stone cartouche relief and tone down oversized South portal sconces.",
            "INT-1 (CRITICAL CLIPPING — East & West Stairwells): Cut clean full stairwell floor openings in the Level 2 concrete slab so stair flights NEVER clip into the slab; align stair flights/landings cleanly away from exterior West/East windows; add continuous sloped handrails with balusters/guardrails and framed stairwell fire doors opening into Level 1 & Level 2 corridors (int_west_stairwell.png).",
            "INT-2 (Headhouse corridors & Level 1 dead strip): Finish Level 1 & Level 2 corridors with baseboards, oak wainscot matching Lobby/Foyer, ceiling grid/lights, framed doors/casings at all corridor/foyer/stairwell openings (eliminate raw unframed drywall holes and Classroom 101 jamb top notch), and exit signs/room plaques. Resolve the pitch-black ~1.5 m enclosed dead void north of the Level 1 corridor (expand corridor or add accessible restrooms/storage per program).",
            "INT-3 (Drill Hall 'PURDUE ROTC' sign, dais & flags): Replace the 10 blank tan rectangles behind the North arched window with readable 'PURDUE' / 'ROTC' block letter geometry matching gsv_nw_northface.jpg; reposition or make the reviewing dais removable/offset so it doesn't block the North overhead vehicle door; replace rigid square-paddle flags (dais & Wardroom) with draped/angled ceremonial flags on finialed poles & weighted bases.",
            "INT-4 (Native Drill Hall lighting & brick gable detail): Increase built-in high-bay luminaire emission (or embed clean Cycles area/spot lights inside Asset_armory) so the Drill Hall is realistically lit without relying solely on external review lights (int_native_drill_hall.png is pitch dark); fix North interior gable brick moire and add interior brick gable corbeling/pilasters per earchives_1478_truss_1928.jpg.",
            "INT-5 (Furnishings & zero coplanar z-fighting): Replace the low-poly octagonal Level 2 Foyer chandelier with a smooth multi-segment historic brass chandelier; upgrade classroom/wardroom chairs (angled backs, contoured seats), podium, framed whiteboard w/ tray, foyer benches, and lobby trophies; eliminate all coplanar same-normal face overlaps across exterior & interior meshes (currently 2,039 pairs incl. limestone/brick, ceiling/plaster, wood/plaster, and window sill/arch corner black dots).",
        ],
        "uncertainties": [
            "Height dimensions remain photogrammetrically calibrated against GIS footprint and door height (no tokenless public LiDAR DSM available).",
            "Non-public headhouse office/classroom partition interiors are architecturally inferred from ROTC program docs and verified exterior window bay rhythm.",
            "Note: audit/armory/second_pass/sources/earchives_150_entrance.jpg shows a different Naval Armory/annex facade (not the 1918 Third St Armory); ignored in favor of verified GSV & eArchives 140/142/146/2498/2410/1478.",
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
    }

    OUT_PATH.write_text(json.dumps(result, indent=2))
    print(f"Saved {OUT_PATH}: ext={ext_score}/10, int={int_score}/10, score={score}/10, accepted={accepted}")
    return result


if __name__ == "__main__":
    evaluate()
