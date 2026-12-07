"""Independent second-pass evaluator for Hall of Data Science and AI (DSAI), revision r01."""
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
ASSET_PATH = REPO / "modular" / "buildings" / "massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend"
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
    assert digest == "0fb0f3a1514e9d26398e8171308cb67b6907c4b1665a4117b16f09e0a600aaa6", f"SHA mismatch: {digest}"

    exterior_criteria = {
        "windows_and_openings": {
            "max": 3.0,
            "awarded": 2.75,
            "citations": [
                "msktd_exterior_design_article.jpg, purdue_dsai_photo_7235.jpg, schleman_green_roof_north_2019.jpg, board_floorplan-10/11/12.png",
                "review_r01/renders/ext_match_west_corner.png, ext_detail_sw_portal.png, ext_match_nw_junction.png, ext_match_greenroof.png, ext_match_ne_1929.png",
            ],
            "deductions": [
                "-0.15: Recessed NW accessible entrance transom is a flat solid dark grey panel with tiny text instead of the crisp horizontal dark metal louver slats clearly visible in purdue_dsai_photo_7235.jpg (ext_match_nw_junction.png).",
                "-0.10: L3 tripartite window on the 1929 SW return has an incorrect limestone keystone (schleman_green_roof_north_2019.jpg shows keystone on L2 only, recessed dark-brick header on L3), and 1980s L2 windows on NW junction omit the subtle grid-brick/green-tile header band seen in purdue_dsai_photo_7235.jpg.",
            ],
        },
        "signature_architecture": {
            "max": 2.5,
            "awarded": 1.95,
            "citations": [
                "msktd_exterior_design_article.jpg, schleman_hall_pre_renovation_events_exterior.jpg, schleman_green_roof_north_2019.jpg, purdue_dsai_photo_7235.jpg",
                "review_r01/renders/ext_detail_sw_portal.png, ext_match_ne_1929.png, ext_match_greenroof.png, ext_match_se_canopy.png",
            ],
            "deductions": [
                "-0.15: SW Main Portal 'HALL OF DATA SCIENCE AND AI' plaque is a brownish-tan rectangular sticker slab with pixelated 5x7 dot-matrix text instead of crisp recessed/raised lettering integrated cleanly into the pale Indiana limestone portal lintel (ext_detail_sw_portal.png).",
                "-0.15: NE 1929 historic wing center limestone portal is a stark plain 3-box block lacking historic 1929 cornice/pilaster/architrave molding consistent with the 1929 wing vocabulary (ext_match_ne_1929.png).",
                "-0.15: Level 2 Green Roof terrace uses smooth geometric green mattress boxes for sedum beds and clunky solid-block picnic table/benches instead of textured multi-height sedum plantings and slatted weathered timber planks on curved frames (ext_match_greenroof.png vs schleman_green_roof_north_2019.jpg); missing interpretive rail signs & verdigris copper downspouts.",
                "-0.10: Stepped 2-story SE courtyard bay lacks its pitched hipped clay-tile roof overhang & upper square window band clearly seen behind the porte-cochere in schleman_hall_pre_renovation_events_exterior.jpg (ext_match_se_canopy.png).",
            ],
        },
        "proportions_wings_roof_silhouette": {
            "max": 2.0,
            "awarded": 1.45,
            "citations": [
                "esri_aerial_z19_gis_overlay.png, msktd_exterior_design_article.jpg, schleman_hall_pre_renovation_events_exterior.jpg, purdue_arcgis_FID196.json",
                "review_r01/renders/ext_match_se_canopy.png, ext_match_west_corner.png, ext_roof_ortho.png",
            ],
            "deductions": [
                "-0.30: Visible OPEN ROOF/WALL HOLE above/behind the 2-story stepped SE courtyard bay exposing white interior ceiling beams to the outside sky (ext_match_se_canopy.png upper-center-left), and the 2-story bay's hipped tile roof sits offset leaving a flat-roofed box behind the porte-cochere.",
                "-0.25: 1980s SW & NW hipped clay-tile roof skirt pitch is too low/flat to be visible above the dark overhanging eave from eye level (ext_match_west_corner.png), whereas msktd_exterior_design_article.jpg clearly shows the scalloped red clay-tile roof rising prominently above the dark eaves along both facades.",
            ],
        },
        "material_color_trim_depth": {
            "max": 1.5,
            "awarded": 1.15,
            "citations": [
                "msktd_exterior_design_article.jpg, purdue_dsai_photo_7235.jpg, schleman_hall_pre_renovation_events_exterior.jpg",
                "review_r01/renders/ext_roof_ortho.png, ext_match_nw_junction.png, ext_match_se_canopy.png",
                "review_r01/geometry_inspection.json",
            ],
            "deductions": [
                "-0.15: All clay-tile roofs render as smooth matte salmon-terracotta planes without barrel/scalloped clay-tile rib texture, and the 1929 NW wing L3 brick face renders flat smooth pink-brown without brick mortar texture (ext_match_nw_junction.png upper-left).",
                "-0.20: Hundreds of exterior coplanar same-normal face overlaps (425 DSAI_ExtTrim_DarkBronze vs DSAI_ExtWall_Brick, 289 DSAI_ExtTrim_Limestone vs DSAI_ExtWall_Brick up to 12.43x10.55 m at plane_dist=0.0 m).",
            ],
        },
        "whole_building_consistency": {
            "max": 1.0,
            "awarded": 0.85,
            "citations": [
                "review_r01/renders/ext_match_west_corner.png, ext_match_se_canopy.png, ext_match_nw_junction.png, ext_match_ne_1929.png, ext_roof_ortho.png",
            ],
            "deductions": [
                "-0.15: SE open roof hole/flat stepped bay, invisible SW/NW hipped tile slope, and flat 1929 L3 brick face break 360-degree visual consistency.",
            ],
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "max": 3.0,
            "awarded": 2.65,
            "citations": [
                "board_floorplan-10/11/12.png, msktd_stair_landing.jpg",
                "revision_r01/renders_interior/plan_L1_cutaway.png, plan_L2_cutaway.png, plan_L3_cutaway.png",
                "review_r01/renders/int_amphitheater_stair.png",
            ],
            "deductions": [
                "-0.20: Parts of L1 SW corner & NE wing L1/L2 remain relatively sparse compared to the rich room/furnishing density shown in board_floorplan-10/11.png.",
                "-0.15: Amphitheater social stair steps clip directly through the right-hand neural-network glass wall (int_amphitheater_stair.png).",
            ],
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "max": 2.5,
            "awarded": 1.40,
            "citations": [
                "msktd_stair_landing.jpg, msktd_blog_08.jpg, msktd_blog_11.jpg, msktd_partII_image10.jpg",
                "review_r01/renders/int_amphitheater_stair.png, int_colloquium_doors.png, int_greenroof_lounge.png, int_neighborhood_l2.png, int_native_lobby.png",
                "review_r01/geometry_inspection.json",
            ],
            "deductions": [
                "-0.35: Severe black Z-fighting squares appear at EVERY perpendicular ceiling beam crossing across L1, L2, and L3 (2,531 coplanar overlaps in DSAI_IntCeil_CeilingWhite + 855 DSAI_ExtWall_Brick vs DSAI_IntWall_WhiteWall at plane_dist=0.0 m).",
                "-0.35: Amphitheater stair right-side steps clip/z-fight straight through the blue-purple neural-network wall; upper flight stringer & glass guardrail are jagged blocky steps instead of smooth sloped dark steel stringers & sloped continuous glass balustrades; missing twin bent stainless steel pipe handrails on the walking stair (msktd_stair_landing.jpg).",
                "-0.25: Exposed red exterior brick visible inside Colloquium window reveals, along the floor threshold/jamb/head of the L2 Green Roof 4-bay glass patio wall, and on the L2 Research Neighborhood corner (int_colloquium_doors.png, int_greenroof_lounge.png, int_neighborhood_l2.png vs msktd_blog_08/11.jpg crisp white interior reveals).",
                "-0.15: Black z-fighting stripe along the top edge of the L3 East Stairwell marble waterfall counter (int_L3_east_stair_skylight.png).",
            ],
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "max": 2.0,
            "awarded": 1.30,
            "citations": [
                "msktd_exterior_wide.jpg, msktd_blog_08.jpg, msktd_blog_11.jpg, msktd_partII_image12.jpg, msktd_partII_image13.jpg, msktd_blog_03.jpg",
                "review_r01/renders/int_colloquium_doors.png, int_greenroof_lounge.png, int_neighborhood_l2.png, int_native_lobby.png",
                "revision_r01/renders_interior/int_L3_work_cafe.png, int_L1_datacenter.png",
            ],
            "deductions": [
                "-0.25: Blocky primitive L-shaped chairs throughout: Colloquium navy wingback swivel chairs are sharp 90-degree 2-box blocks, and cafe/office chairs are flat white planks on square pegs/discs (vs sculpted molded shell chairs on splayed oak legs & 5-star mesh ergonomic chairs in msktd_blog_08/11 & image13); low-poly octagonal cafe tabletops in L3 Work Cafe.",
                "-0.20: L2 Green Roof lounge wall sign is coarse pixelated 5x7 dot-matrix text on a large visible floating white rectangle plate instead of crisp dimensional metallic wall letters, and lounge ceiling lacks the signature white exposed spiral HVAC duct (int_greenroof_lounge.png vs msktd_blog_11.jpg).",
                "-0.15: L1 Lobby Purdue Gold Seal is a simplified geometric wheel/spokes graphic rather than the recognizable Purdue Griffin/Shield & 'PURDUE UNIVERSITY' arc text (msktd_exterior_wide.jpg), and foreground teal armchair is a sharp cube.",
                "-0.10: L1 Data Center lacks visible grey electrical switchgear panels & silver EMT conduit runs in the main room view (msktd_blog_03.jpg).",
            ],
        },
        "interior_materials_lighting_realism": {
            "max": 1.5,
            "awarded": 0.85,
            "citations": [
                "msktd_partII_image10.jpg, msktd_partII_image12.jpg, msktd_partII_image13.jpg, msktd_exterior_wide.jpg",
                "review_r01/renders/int_native_lobby.png, int_neighborhood_l2.png, int_amphitheater_stair.png",
                "revision_r01/renders_interior/int_L3_east_stair_skylight.png, int_L3_work_cafe.png",
            ],
            "deductions": [
                "-0.25: Interior glass partition walls into Historic East Stairwell (3502) and L2/L3 faculty offices render as opaque milky-white frosted fog completely obscuring the stairwell and offices behind them instead of crystal-clear architectural glass (msktd_partII_image10/13.jpg).",
                "-0.20: Exposed structural concrete ceilings use heavy dark blotchy grey stormcloud noise (and pitch-dark charcoal in L3 Work Cafe) instead of bright clean painted-white structural decks (msktd_exterior_wide.jpg, msktd_partII_image12/13.jpg).",
                "-0.20: Native interior lighting without injected review area lights renders L1 Lobby very dark/underlit (int_native_lobby.png).",
            ],
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "max": 1.0,
            "awarded": 0.65,
            "citations": [
                "review_r01/renders/int_amphitheater_stair.png, int_native_lobby.png, int_neighborhood_l2.png",
                "review_r01/geometry_inspection.json (8,001 coplanar pairs)",
            ],
            "deductions": [
                "-0.35: Ubiquitous black ceiling-beam z-fighting intersections, amphitheater stair clipping through the neural-net wall, opaque foggy glass partitions, and 8,001 coplanar face pairs prevent 10/10 walkthrough polish.",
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
        "building_id": "massing_hall_of_data_science_and_ai_dsai_c8a41cc",
        "revision": "r01",
        "asset_path": "modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend",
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
            "source_index": "audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/sources/source_index.json",
            "verified_sources_inspected": [
                "esri_aerial_z19_gis_overlay.png",
                "msktd_exterior_design_article.jpg, purdue_dsai_photo_7235.jpg",
                "schleman_hall_pre_renovation_events_exterior.jpg, schleman_green_roof_north_2019.jpg",
                "board_floorplan-10.png, board_floorplan-11.png, board_floorplan-12.png",
                "msktd_exterior_wide.jpg, msktd_stair_landing.jpg, msktd_blog_08.jpg, msktd_blog_11.jpg",
                "msktd_partII_image10.jpg, msktd_partII_image12.jpg, msktd_partII_image13.jpg, msktd_blog_03.jpg",
                "purdue_arcgis_FID196.json",
            ],
            "geometry_inspection": "audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/review_r01/geometry_inspection.json",
            "object_count": insp["object_count"],
            "total_verts": insp["total_verts"],
            "total_faces": insp["total_faces"],
            "packed_images": insp["packed_images"],
            "same_normal_coplanar_total": insp["same_normal_coplanar_total"],
        },
        "reviewed_views": [
            "review_r01/renders/ext_match_west_corner.png",
            "review_r01/renders/ext_detail_sw_portal.png",
            "review_r01/renders/ext_match_nw_junction.png",
            "review_r01/renders/ext_match_se_canopy.png",
            "review_r01/renders/ext_match_greenroof.png",
            "review_r01/renders/ext_match_ne_1929.png",
            "review_r01/renders/ext_roof_ortho.png",
            "review_r01/renders/int_native_lobby.png",
            "review_r01/renders/int_amphitheater_stair.png",
            "review_r01/renders/int_colloquium_doors.png",
            "review_r01/renders/int_greenroof_lounge.png",
            "review_r01/renders/int_neighborhood_l2.png",
            "review_r01/renders/int_work_cafe_l3.png",
            "review_r01/renders/int_east_stair_l3.png",
        ],
        "findings": [
            "EXT-1 (CRITICAL — SE courtyard open roof hole & 2-story stepped bay): Seal the visible open gap above/behind the stepped 2-story SE bay exposing white interior ceiling beams to the outside sky (ext_match_se_canopy.png upper-center-left), and roof the full stepped 2-story bay cleanly with its pitched hipped clay-tile roof + small upper window row matching schleman_hall_pre_renovation_events_exterior.jpg & esri_aerial_z19_gis_overlay.png.",
            "EXT-2 (SW & NW 1980s hipped clay-tile roof visibility & tile texture): Raise/steepen the 1980s perimeter hipped clay-tile skirt slightly so the scalloped red clay-tile slope is clearly visible above the dark overhanging eave from eye level along both SW & NW facades (matching msktd_exterior_design_article.jpg); add corrugated/barrel clay-tile rib texture to all clay-tile roofs and fix the untextured flat brick face on the 1929 NW wing L3 wall (ext_match_nw_junction.png upper-left).",
            "EXT-3 (SW Portal sign, NW entrance louvers & NE 1929 portal): Replace the brownish-tan pixelated dot-matrix sticker on the SW Main Portal with crisp high-res/3D lettering integrated cleanly on matching pale Indiana limestone (ext_detail_sw_portal.png); add crisp horizontal dark metal louver slats across the recessed NW accessible entrance transom (purdue_dsai_photo_7235.jpg); enrich the stark 3-box NE 1929 center portal with proper 1929 limestone cornice/pilaster/architrave trim.",
            "EXT-4 (Green Roof terrace & exterior trim polish): Replace smooth green cushion boxes with textured multi-height organic sedum beds and rebuild the chunky block picnic table/benches with weathered slatted timber planks on curved metal legs (schleman_green_roof_north_2019.jpg); remove keystone from 1929 SW return L3 tripartite window (keep on L2 only), add verdigris copper downspouts, and offset exterior coplanar bronze/limestone trim vs brick overlaps (714 pairs).",
            "INT-1 (CRITICAL Z-FIGHTING — Ceiling beams & marble counter): Offset perpendicular ceiling beam sets by >=2-4 mm in Z (or miter cleanly) to eliminate EVERY jet-black z-fighting square at ceiling beam crossings across L1, L2, and L3 (currently 2,531 coplanar overlaps in DSAI_IntCeil_CeilingWhite); fix the black z-fighting stripe on the L3 East Stairwell marble counter and inset interior drywall linings >=5-10 mm from exterior brick (855 brick/drywall coplanar overlaps).",
            "INT-2 (CRITICAL CLIPPING — Amphitheater social stair): Pull the right-hand stair treads/risers clear of the glowing blue-purple neural-network glass wall so beige blocks NEVER poke through the graphic wall (int_amphitheater_stair.png); replace the jagged blocky upper stair stringer & stepped glass guardrail with smooth sloped dark-charcoal steel stringers & sloped continuous glass balustrades; add twin bent stainless steel pipe handrails along the walking stair (msktd_stair_landing.jpg).",
            "INT-3 (Interior glass clarity — East Stairwell & Faculty Offices): Lower roughness/frosted fog on interior glass partitions (DSAI_IntGlass) so the Historic East Stairwell (3502) and L2/L3 faculty offices are seen through crystal-clear architectural glass matching msktd_partII_image10.jpg & msktd_partII_image13.jpg (currently opaque milky-white fog in int_L3_east_stair_skylight.png & int_neighborhood_l2.png).",
            "INT-4 (Interior window/door reveals — remove exposed exterior red brick): Line all interior window reveals (Colloquium, Labs, Neighborhoods) and the L2 Green Roof 4-bay glass patio wall floor threshold/jambs/head with crisp white painted drywall & dark aluminum frames matching msktd_blog_08.jpg & msktd_blog_11.jpg.",
            "INT-5 (Ceilings & native interior lighting): Replace the dark blotchy grey cloud noise on exposed structural ceilings (and pitch-dark charcoal ceiling in L3 Work Cafe) with bright clean painted-white structural concrete decks matching msktd_exterior_wide.jpg & msktd_partII_image12/13.jpg; boost built-in linear LED pendant emission (or embed clean area lights inside the asset) so interiors are naturally bright without external fill lights (int_native_lobby.png is very dark).",
            "INT-6 (Signature furnishings & wall signage): Upgrade blocky 2-box Colloquium navy wingbacks & rigid flat cafe/office chairs to sculpted molded shell chairs (splayed oak legs), contoured wingbacks, 5-star mesh office chairs, and smooth round L3 cafe tabletops; replace the pixelated floating white sticker plaque in L2 Green Roof lounge with crisp high-res dimensional lettering + add the exposed white spiral HVAC duct (msktd_blog_11.jpg); refine the L1 Purdue Gold Seal graphic toward the real Griffin/Shield + 'PURDUE UNIVERSITY' text (msktd_exterior_wide.jpg) and add grey electrical switchgear + silver EMT conduit in L1 Data Center (msktd_blog_03.jpg).",
        ],
        "uncertainties": [
            "No direct street-level photograph of the NE 1929 facade facing the Engineering Fountain was available; evaluated against GIS FID 196 portal vertices, 2021 BOT floor plans, Esri Z19 aerial, and verified 1929 NW/SW vocabulary.",
            "Subterranean Level 0 is omitted below Z=0.0 to preserve campus grade datum (mn.z=0.0), with its signature spaces integrated into L1-L3 as documented.",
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
