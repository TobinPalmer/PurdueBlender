"""Independent second-pass evaluator for Winthrop E. Stone Hall (STON), revision r02."""
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
ASSET_PATH = REPO / "modular" / "buildings" / "massing_stone_hall_ston_d3f479a.blend"
OUT_PATH = Path(__file__).resolve().parent / "result.json"
DIAG_PATH = Path(__file__).resolve().parent / "deep_diagnostics.json"
INSP_PATH = Path(__file__).resolve().parent / "geometry_inspection.json"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def evaluate() -> dict:
    digest = sha256(ASSET_PATH)
    diag = json.loads(DIAG_PATH.read_text())
    insp = json.loads(INSP_PATH.read_text())
    assert digest == "042df5d538cc10c26935f1383184a979039b4d6b0d3460f1c91d96fdc9686c96", f"SHA mismatch: {digest}"

    exterior_criteria = {
        "windows_and_openings": {
            "max": 3.0,
            "awarded": 2.75,
            "citations": [
                "ARCH-1371, ARCH-1372, ARCH-1374, ARCH-1376, ORTHO-EXACT",
                "review_r02/renders/ext_south.png, ext_east.png, ext_west.png, ext_north.png, detail_east_stairwell.png",
            ],
            "deductions": [
                "-0.15: Inner L-crook West wall has two crude frameless grey square openings with no limestone surrounds, sills, or mullions (ext_west.png, detail_nw_annex_dock.png).",
                "-0.10: Awkward protruding white horizontal trim tab at the East-Wing/West-Annex North junction (ext_north.png) and inconsistent window trim above the West Annex loading dock.",
            ],
        },
        "signature_architecture": {
            "max": 2.5,
            "awarded": 1.85,
            "citations": [
                "ARCH-1372, ARCH-1373, ARCH-1374, ARCH-1376, ORTHO-EXACT",
                "review_r02/renders/match_1373_portal.png, match_1376_portal_window.png, match_1374_south_oblique.png, detail_east_stairwell.png",
            ],
            "deductions": [
                "-0.20: South Main Portal zigzag chevron relief has 6 narrow peaks per bay instead of the verified 3 wide gentle chevron peaks per bay clearly shown in ARCH-1373 and ARCH-1376.",
                "-0.15: Invented bright white vertical wall sconces placed on the brick walls flanking the South Main Portal; ARCH-1372/1373/1374/1376 show completely blank brick there (twin vertical sconces belong on the East Bay 3 stairwell entrance, not the South portal).",
                "-0.20: South entrance steps are a single continuous 6-riser flight and balustrades end narrowly at the portal edges, whereas ARCH-1373, ARCH-1376, and aerial_closeup.png show split steps (3 front risers -> intermediate landing -> 3 upper risers + flanking planter beds) and pier balustrades extending ~1 bay wider past both edges of the portal (across standard Bay 9 on the west).",
                "-0.10: Unverified chunky brick monument sign placed tightly against the terrace blocking Bay 13 basement window (not in ARCH-1372/1374 or aerial_closeup.png).",
            ],
        },
        "proportions_wings_roof_silhouette": {
            "max": 2.0,
            "awarded": 1.80,
            "citations": [
                "GIS-FID240, ORTHO-EXACT, ARCH-1371, ARCH-1372",
                "review_r02/renders/ext_roof_ortho.png, ext_west.png, detail_nw_annex_dock.png",
                "review_r02/deep_diagnostics.json (max_gis_all_z_error_m=0.0706)",
            ],
            "deductions": [
                "-0.15: Visible black gap/seam along the North edge of the dark charcoal inner L-crook roof meeting the West Annex wall and missing west parapet coping (ext_roof_ortho.png), plus a stubbed floating belt course on the narrow v1-v2-v3 inner jog (ext_west.png, detail_nw_annex_dock.png).",
                "-0.05: Unobserved West/North secondary wing elevations and modern ADA ramp details remain inferred from architectural vocabulary and aerial plan.",
            ],
        },
        "material_color_trim_depth": {
            "max": 1.5,
            "awarded": 1.25,
            "citations": [
                "ORTHO-EXACT (aerial_closeup.png), ARCH-1376",
                "review_r02/renders/ext_south.png, ext_roof_ortho.png, match_1376_portal_window.png",
                "review_r02/deep_diagnostics.json",
            ],
            "deductions": [
                "-0.15: Brick and terracotta clay-tile mansard colors read noticeably paler/dustier salmon-mauve than the richer warm red-brown brick and deeper terracotta-brown mansard roof in aerial_closeup.png.",
                "-0.10: 113 coplanar same-normal overlaps (plane_dist=0.0m) between STON_Exterior_Masonry and STON_Exterior_Limestone_Trim plus 52 limestone-vs-limestone overlaps in deep_diagnostics.json.",
            ],
        },
        "whole_building_consistency": {
            "max": 1.0,
            "awarded": 0.85,
            "citations": [
                "review_r02/renders/ext_south.png, ext_east.png, ext_north.png, ext_west.png, match_1371_east.png, match_1372_se.png",
            ],
            "deductions": [
                "-0.15: Discrepancies at the South portal/terrace, inner L-crook roof seam & west wall, and North wing junction break 360-degree visual consistency.",
            ],
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "max": 3.0,
            "awarded": 2.15,
            "citations": [
                "GIS-FID240 (F01-F04), PURDUE-BEP-AND-DEPT, ARCH-1373",
                "review_r02/renders/cutaway_f1.png, cutaway_f2.png, cutaway_f3.png, int_lobby_south_out.png",
                "review_r02/geometry_inspection.json (0/468 exterior glazing panes blocked)",
            ],
            "deductions": [
                "-0.65: Roughly 40% of occupied floor plates remain completely empty/unpartitioned across F1-F3 (F1 inner L-crook & south West Annex ~250 m2 bare; F2 north half of South wing ~160 m2, north West Annex ~200 m2, and inner L-crook ~250 m2 bare; F3 north half of South wing ~160 m2 bare).",
                "-0.20: Main South vestibule lacks the real inner glazed aluminum vestibule doors clearly visible in ARCH-1373, leaving two bare wall stubs and a floating transom bar (int_lobby_south_out.png).",
            ],
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "max": 2.5,
            "awarded": 1.50,
            "citations": [
                "ARCH-1375, PURDUE-BEP-AND-DEPT",
                "review_r02/renders/int_window_wall_closeup.png, int_east_stairwell_check.png, int_lobby_south_out.png",
                "review_r02/deep_diagnostics.json",
            ],
            "deductions": [
                "-0.35: Exterior red brick is exposed across all 4 interior sides of every window reveal (jambs & heads) in STON 122, STON 215, and Lobby (int_window_wall_closeup.png, int_lobby_south_out.png), contradicting ARCH-1375 which shows smooth painted plaster window reveals and interior stools.",
                "-0.35: East stairwell (int_east_stairwell_check.png) has a visible horizontal gap/light leak halfway up the upper stair flight, missing sloped handrails/guardrails on the upper flight and mid-landing, blocky stair-stepped handrail on the lower flight, and an exposed gap between drop ceiling and stairwell walls; West and North stairwells appear cramped/closed off in cutaways.",
                "-0.30: 53 giant same-normal coplanar overlaps (plane_dist=0.0m, up to 9.95x2.22 m) between STON_Exterior_Masonry:STON_Brick_Main and STON_Exterior_Masonry:STON_Int_Plaster, plus hundreds of coplanar floor-slab/ceiling/wall overlaps (deep_diagnostics.json).",
            ],
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "max": 2.0,
            "awarded": 1.15,
            "citations": [
                "ARCH-1375, PURDUE-BEP-AND-DEPT",
                "review_r02/renders/int_native_lighting_ston215.png, int_window_wall_closeup.png, int_lobby_south_out.png",
                "revision_r02/renders_interior/int_f1_lobby.png, int_f1_ston122_lounge.png, int_f1_metabolic_kitchen.png",
            ],
            "deductions": [
                "-0.25: Lobby features Minecraft-style stacked pastel green cubes as potted plants, flat-slab benches, and plain elevator doors lacking jamb reveal/indicator/call-button detail (int_f1_lobby.png, match_1376_portal_window.png).",
                "-0.25: STON 122 Lounge under-window shelving/convector is a solid featureless beige block instead of the open cubbies & radiator grilles in ARCH-1375; circulation desk is a giant featureless stepped block; bookcases have solid pastel bars instead of distinct varied books; missing round circular ceiling HVAC diffusers seen in ARCH-1375.",
                "-0.20: STON 215 Classroom ceiling projector mounting pole clips straight through a glowing recessed ceiling troffer light fixture (int_native_lighting_ston215.png); rigid boxy chairs, plain cube podium, whiteboard lacks marker tray.",
                "-0.15: PCRC Metabolic Kitchen ranges are flat black rectangular bricks with no burner grates/knobs/ovens, and rear exhaust hood terminates abruptly in mid-air without ceiling ductwork (int_f1_metabolic_kitchen.png).",
            ],
        },
        "interior_materials_lighting_realism": {
            "max": 1.5,
            "awarded": 1.05,
            "citations": [
                "review_r02/renders/int_native_lighting_ston215.png, cutaway_f1.png, cutaway_f2.png, cutaway_f3.png",
                "revision_r02/renders_interior/int_f2_corridor_mediums.png, int_f3_corridor_fieldsights.png",
            ],
            "deductions": [
                "-0.25: Native built-in interior lighting without injected review area lights is noticeably dim/underlit in classrooms (int_native_lighting_ston215.png) and dark in SW/NW corner rooms (cutaway_f1/f2/f3.png).",
                "-0.20: Identical wavy-stripe shader repeated across all Field Sights artwork frames; corridors lack realistic life-safety/wayfinding details (exit signs, high-contrast room plaques, fire alarm pull stations, drinking fountains).",
            ],
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "max": 1.0,
            "awarded": 0.50,
            "citations": [
                "review_r02/renders/cutaway_f1.png, cutaway_f2.png, cutaway_f3.png, int_east_stairwell_check.png",
            ],
            "deductions": [
                "-0.50: Large unpartitioned/unfurnished floor zones on all 3 floors, stairwell flight gap & missing handrails, and coplanar geometry overlaps prevent seamless walkable 10/10 completeness.",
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
        "building_id": "massing_stone_hall_ston_d3f479a",
        "revision": "r02",
        "asset_path": "modular/buildings/massing_stone_hall_ston_d3f479a.blend",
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
            "source_index": "audit/massing_stone_hall_ston_d3f479a/second_pass/sources/source_index.json",
            "verified_sources_inspected": [
                "ARCH-1371 (stone_hall_earchives_1371_hi.jpg & crop)",
                "ARCH-1372 (stone_hall_earchives_1372_hi.jpg & crop)",
                "ARCH-1373 (stone_hall_earchives_1373_hi.jpg)",
                "ARCH-1374 (stone_hall_earchives_1374_hi.jpg & crop)",
                "ARCH-1375 (stone_hall_earchives_1375.jpg)",
                "ARCH-1376 (stone_hall_earchives_1376.jpg)",
                "ORTHO-EXACT (indianamap_exact_gis_overlay.png & aerial_closeup.png)",
                "GIS-FID240 (purdue_building_gis_fid240_ston_4326.json)",
                "PURDUE-BEP-AND-DEPT & independent web verification (HHS Connex Hub STON 122, PCRC, CLA)",
            ],
            "geometry_inspection": "audit/massing_stone_hall_ston_d3f479a/second_pass/review_r02/geometry_inspection.json",
            "deep_diagnostics": "audit/massing_stone_hall_ston_d3f479a/second_pass/review_r02/deep_diagnostics.json",
            "object_count": insp["object_count"],
            "total_verts": insp["total_verts"],
            "total_faces": insp["total_faces"],
            "max_gis_all_z_error_m": diag["max_gis_all_z_error_m"],
            "blocked_exterior_glazing": 0,
        },
        "reviewed_views": [
            "review_r02/renders/ext_south.png",
            "review_r02/renders/ext_east.png",
            "review_r02/renders/ext_north.png",
            "review_r02/renders/ext_west.png",
            "review_r02/renders/ext_roof_ortho.png",
            "review_r02/renders/match_1371_east.png",
            "review_r02/renders/match_1372_se.png",
            "review_r02/renders/match_1373_portal.png",
            "review_r02/renders/match_1374_south_oblique.png",
            "review_r02/renders/match_1376_portal_window.png",
            "review_r02/renders/detail_east_stairwell.png",
            "review_r02/renders/detail_nw_annex_dock.png",
            "review_r02/renders/int_native_lighting_ston215.png",
            "review_r02/renders/int_window_wall_closeup.png",
            "review_r02/renders/int_lobby_south_out.png",
            "review_r02/renders/int_east_stairwell_check.png",
            "review_r02/renders/cutaway_f1.png",
            "review_r02/renders/cutaway_f2.png",
            "review_r02/renders/cutaway_f3.png",
        ],
        "findings": [
            "EXT-1 (South Main Portal chevrons): Change 6 cramped zigzag peaks per bay to 3 wide gentle chevron peaks (/\\ /\\ /\\) per bay matching ARCH-1373 & ARCH-1376.",
            "EXT-2 (South Main Portal sconces): Remove the 2 invented bright white vertical wall sconces flanking the South Main Portal (ARCH-1372/1373/1374/1376 confirm blank brick there; keep twin sconces on East Bay 3 stairwell).",
            "EXT-3 (South entrance terrace, split steps & balustrades): Rebuild terrace with split steps (3 front risers -> broad intermediate landing -> 3 upper risers to doors + low flanking planter beds against the side lobby windows) and extend the chunky pier-and-rail balustrades ~1 bay wider past both edges of the portal (matching ARCH-1373, ARCH-1376, aerial_closeup.png). Remove the unverified brick monument sign blocking Bay 13 basement window.",
            "EXT-4 (Inner L-crook roof, west wall & North wing junction): Close the visible black roof seam along the North edge of the dark charcoal inner L-crook roof and add clean west parapet coping; replace the 2 crude frameless grey squares on the inner L-crook West wall with proper limestone-framed mullioned windows; remove the floating stubbed limestone belt-course tab on the v1-v2-v3 inner jog and the protruding trim tab at the East-Wing/West-Annex North junction.",
            "EXT-5 (Exterior materials & coplanar trim): Deepen brick and terracotta mansard clay-tile base colors slightly to match aerial_closeup.png (less dusty salmon-mauve); offset coplanar limestone trim/masonry faces by >= 2-4 mm to eliminate all 165 exterior coplanar same-normal overlaps.",
            "INT-1 (Complete F1-F3 floor plates — eliminate ~40% empty zones): Partition, door, light, and furnish the currently bare interior zones: F1 inner L-crook & south West Annex (PCRC clinical exam/reception/prep rooms & dining/storage per BEP), F2 north half of South wing (6-window classrooms/offices), F2 north West Annex & inner L-crook (Nutrition Science / Sensory labs & prep rooms), and F3 north half of South wing (Anthropology faculty offices / seminar / collections rooms).",
            "INT-2 (Interior window reveals — remove exposed red exterior brick): Line all 4 sides of every interior window reveal (left jamb, right jamb, head, and painted/stone sill stool) with smooth interior plaster (matching ARCH-1375) instead of exposing exterior red brick inside rooms.",
            "INT-3 (Eliminate interior coplanar z-fighting): Inset all STON_Int_Plaster interior wall linings by >= 5-10 mm from the masonry face and separate floor-slab/ceiling/partition faces cleanly so zero same-normal coplanar overlaps remain.",
            "INT-4 (South main vestibule inner doors): Add the full aluminum-framed glazed inner vestibule doors + transom & clean ceiling soffit inside the South lobby (matching ARCH-1373) instead of bare wall stubs and a floating bar.",
            "INT-5 (Stairwell geometry & handrails): Close the horizontal gap/light leak halfway up the upper East stairwell flight, add continuous sloped steel/aluminum handrails + guardrails along BOTH flights and mid-landing (replacing the blocky stepped bar), close the drop-ceiling-to-wall gap at stairwell ceilings, and ensure West and North stairwells are equally clean and walkable.",
            "INT-6 (Realistic signature furnishings & zero fixture clipping): Replace Lobby Minecraft-cube green plants with sculpted organic foliage in refined planters, refine Lobby benches & elevator doors/indicators; upgrade STON 122 Lounge to match ARCH-1375 (open-cubby birch under-window shelving + radiator grilles, refined dark/light circulation desk, bookcases with varied individual book clusters, round circular ceiling HVAC diffusers); move STON 215 ceiling projector mount off the glowing troffer light fixture (currently clipping straight through it!) and refine chairs/podium/whiteboard tray; upgrade PCRC Metabolic Kitchen ranges (burner grates, knobs, oven doors) and connect rear exhaust hood via vertical duct to ceiling.",
            "INT-7 (Native interior lighting & corridor realism): Increase emissive troffer strength / fixture coverage (including SW/NW corner rooms) so interiors read evenly lit without relying solely on external review lights; vary Field Sights gallery artwork textures and add subtle corridor exit signs, fire pull stations, and contrasting room plaques.",
        ],
        "uncertainties": [
            "West facade of South wing, West Annex west/north facades, and inner L-court openings have no public street-level photos; judged against Scholer vocabulary, GIS footprint, BEP exits, and aerial roof plan.",
            "Purdue Facilities CAD interior floor plans are campus-restricted; interior room layouts are assessed against ARCH-1375, Purdue BEP room schedule, HHS/CLA facility descriptions, and strict exterior-window/pier alignment.",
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
