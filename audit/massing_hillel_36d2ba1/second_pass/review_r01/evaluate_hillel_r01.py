"""Independent second-pass visual & geometric evaluator for Purdue Hillel Foundation revision r01."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path(__file__).resolve().parent
BUILDING_ID = "massing_hillel_36d2ba1"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"


def evaluate():
    geom = json.loads((REVIEW_DIR / "geometry_inspection.json").read_text(encoding="utf-8"))
    assert geom["collection_found"] is True
    assert geom["leaked_objects"] == []
    assert geom["visible_lights"] == []
    assert geom["unpacked_external_images"] == []
    assert geom["external_libraries"] == []
    assert geom["blocked_glazing_count"] == 0

    exterior_criteria = {
        "windows_and_openings": {
            "score": 2.9,
            "max": 3.0,
            "citations": [
                "research/second_pass/buildings/massing_hillel_36d2ba1/sources/purdue_hillel_exterior_photo_newsletter_spring_2022.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_se_hero_2022_match.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_entry_closeup.png",
            ],
            "deductions": [
                "-0.10: Exterior window glazing lacks subtle architectural fresnel reflectivity/tint (reads slightly glassless on East/South elevations)."
            ],
            "notes": "0/101 blocked exterior glazing panes; faithful 4x4 wraparound SE glass corner, twin 4-bay South hall window groups, recessed double walnut doors w/ transom, and consistent North/West/East fenestration.",
        },
        "signature_architecture": {
            "score": 2.45,
            "max": 2.5,
            "citations": [
                "research/second_pass/buildings/massing_hillel_36d2ba1/sources/purdue_hillel_exterior_photo_newsletter_spring_2022.png",
                f"audit/{BUILDING_ID}/second_pass/sources/nl2023_imgs/p01_02.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_entry_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_se_hero_2022_match.png",
            ],
            "deductions": [
                "-0.05: Rooftop AHU box lacks recessed dark fan grille/side louvers (ext_ne_oblique.png)."
            ],
            "notes": "Spot-on 1951 Mid-Century Modern identity: raised metallic 'B'NAI B'RITH / HILLEL / FOUNDATION' lettering on coursed limestone pier, open-beam cedar pergola, 2x4 coffered wood feature wall, black 'Hillel / Purdue University' lawn sign, paired bronze entry trellis posts, twin black entry spotlights, and limestone chimney + T-duct matching esri_z19_hillel_roof.png.",
        },
        "proportions_wings_roof_silhouette": {
            "score": 1.95,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/esri_z19_hillel_roof.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_roof_aerial.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_sw_oblique.png",
            ],
            "deductions": [
                "-0.05: Tiny orange/dark foundation step sliver peeks out at the SW corner ground notch (ext_sw_oblique.png)."
            ],
            "notes": "Exact 12-vertex GIS FID 803 footprint preserved in campus world space (32.88x27.10x8.54 m), broad cantilevered flat eave, lower NW kitchen wing step, chimney & rooftop mechanical layout matching aerial imagery.",
        },
        "material_color_trim_depth": {
            "score": 1.25,
            "max": 1.5,
            "citations": [
                "research/second_pass/buildings/massing_hillel_36d2ba1/sources/purdue_hillel_exterior_photo_newsletter_spring_2022.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_entry_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_se_hero_2022_match.png",
            ],
            "deductions": [
                "-0.25: Prominent wavy zebra-ripple wood shader pattern on the walnut double entry doors and cedar pergola beams (ext_entry_closeup.png), and coursed Indiana limestone reads slightly cool pale grey-beige vs warm buff Indiana limestone in the 2022 photo."
            ],
            "notes": "Crisp white window frames, matte black monument sign, clean white membrane roof and fascia.",
        },
        "whole_building_consistency": {
            "score": 0.9,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_sw_oblique.png",
            ],
            "deductions": [
                "-0.10: Wavy exterior wood rippling, tiny SW corner step sliver, and 3 internal SAT coplanar overlaps."
            ],
            "notes": "0 leaked objects, 0 visible lights, 0 external links, 0/101 blocked glazing panes, resolved architectural identity.",
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.15,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_stairwell.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_office_and_conf.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_bsm_rec_lounge.png",
            ],
            "deductions": [
                "-0.45: Continuous ~10 cm open horizontal wall gap exposes exterior blue horizon sky straight across the entire North stairwell wall at z~0.0 between basement and L1 (int_stairwell.png), plus a minor corner ceiling slit in int_bsm_rec_lounge.png.",
                "-0.40: Conference table crashes straight into and blocks the open office doorway (door leaf slices directly into table corner) and raw gray exterior limestone blocks peek inside the right window reveal (int_office_and_conf.png).",
            ],
            "notes": "Logical, well-organized 2-level institutional layout matching Hillel's documented Sanctuary/Social Hall, Fireside Lounge, SE Glass Library, Dual Kosher Kitchen, Offices, Restrooms, and Lower-Level Rec/Music/Kosher Storage/Mechanical rooms.",
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 1.85,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_stairwell.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_restroom_l1.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_foyer_entry.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_se_glass_library.png",
            ],
            "deductions": [
                "-0.30: Open horizontal stairwell wall seam, raw limestone reveal in office window, unframed pantry opening in Kosher Kitchen, and missing baseboards across Foyer, SE Library, Coffee Bar & Basement rooms.",
                "-0.35: L1 Restroom view is half-blocked by a blank white foreground wall with missing toilet stall pilasters/headrail/doors and flat octagonal disc sink w/o recessed basin or visible faucet (int_restroom_l1.png).",
            ],
            "notes": "Clean 2x4 ACT ceilings with troffers/downlights, terrazzo foyer & stairwell steps with anti-slip nosings and continuous oak handrails/balusters.",
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "score": 1.05,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/purduehillel_org_hero.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_sanctuary_bimah.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_fireside_lounge.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_kosher_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_bsm_mechanical.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_bsm_archives_laundry.png",
            ],
            "deductions": [
                "-0.35: Rigid 90-degree flat-slab chairs across Sanctuary/SE Library/Basement and sharp Lego-block orange/beige sofas & armchairs in Fireside Lounge & Rec Lounge; flat-brick US/Israeli flags (Israeli flag has a solid square instead of Star of David) and thin stick Torah placeholders in Aron HaKodesh (int_sanctuary_bimah.png); plain white glowing brick in Fireside firebox (int_fireside_lounge.png); giant uniform crayon-slab books in Library.",
                "-0.35: Dual Kosher Kitchen shows only bare gray refrigerator boxes w/ pastel stripes and a faceted cylinder + blue cone on the prep table (missing visible commercial gas ranges/grates/hoods, recessed stainless sinks/sprayers, shelving, int_kosher_kitchen.png); L1 Restroom has flat disc sink w/o basin/faucet.",
                "-0.25: Basement rooms rely on featureless monolithic cubes (2 blank teal/gray cubes in dimly lit Mechanical Room; 4 gray cubes + white box w/ 2 black squares in Archives/Laundry; boxy piano & basic ping-pong slab without net mesh/paddles).",
            ],
            "notes": "Recognizable Hillel Sanctuary Bimah w/ glowing Magen David & Ner Tamid, limestone Fireside fireplace, Shabbat tables w/ candlesticks & menorah, and color-coded Dairy/Meat/Passover kosher organization.",
        },
        "interior_materials_lighting_realism": {
            "score": 1.15,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_sanctuary_bimah.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_office_and_conf.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_bsm_mechanical.png",
            ],
            "deductions": [
                "-0.20: Heavy wavy zebra-ripple procedural wood striping across Bimah oak, Foyer/Coffee Bar cabinetry, and Conference tabletop (int_office_and_conf.png, int_foyer_entry.png, int_coffee_bar_library.png).",
                "-0.15: Basement Mechanical Room is dim/underlit (int_bsm_mechanical.png) and solid flat blue rugs lack subtle woven texture.",
            ],
            "notes": "100% native lighting renders brightly across L1 and most basement spaces with 0 camera/glossy-visible lights (`57` invisible native Cycles lights).",
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "score": 0.75,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_stairwell.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_office_and_conf.png",
            ],
            "deductions": [
                "-0.25: Open stairwell sky gap, conference table colliding into doorway, and 3 true-2D diff-material SAT coplanar overlaps."
            ],
            "notes": "Complete two-level walkable floor plans with clear circulation connecting L1 and Lower Level.",
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 4)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 4)
    overall_score = round(min(ext_score, int_score), 4)

    reviewed_views = [
        f"audit/{BUILDING_ID}/second_pass/review_r01/renders/{fn}"
        for fn in [
            "ext_se_hero_2022_match.png",
            "ext_entry_closeup.png",
            "ext_sw_oblique.png",
            "ext_ne_oblique.png",
            "ext_roof_aerial.png",
            "int_sanctuary_bimah.png",
            "int_fireside_lounge.png",
            "int_kosher_kitchen.png",
            "int_restroom_l1.png",
            "int_stairwell.png",
            "int_bsm_rec_lounge.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/{fn}"
        for fn in ["ext_south_elevation.png", "ext_east_elevation.png", "ext_west_elevation.png", "ext_north_elevation.png"]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/{fn}"
        for fn in [
            "int_foyer_entry.png",
            "int_se_glass_library.png",
            "int_coffee_bar_library.png",
            "int_office_and_conf.png",
            "int_bsm_music_and_vault.png",
            "int_bsm_kosher_vault.png",
            "int_bsm_mechanical.png",
            "int_bsm_archives_laundry.png",
            "plan_l1_cutaway.png",
            "plan_lower_cutaway.png",
        ]
    ]

    findings = [
        "EXT-1 [Wood Grain Rippling, Warm Limestone & SW Notch]: Replace the wavy zebra-ripple procedural wood shader on the walnut double entry doors & cedar pergola beams (ext_entry_closeup.png) with straight natural wood grain; warm the coursed Indiana limestone slightly toward warm buff (purdue_hillel_exterior_photo_newsletter_spring_2022.png); seal the tiny orange/dark foundation step sliver at the SW corner ground notch (ext_sw_oblique.png); add recessed fan grille/louvers to the rooftop AHU box and subtle architectural fresnel sky tint/reflectivity to exterior window glass.",
        "INT-1 [CRITICAL — Seal Stairwell Sky Gap & Clear Office Doorway Collision]: Seal the continuous ~10 cm open horizontal gap exposing exterior blue horizon sky straight across the North stairwell wall at z~0.0 between basement and L1 (int_stairwell.png) plus the tiny corner ceiling slit in int_bsm_rec_lounge.png; move/resize the conference table in int_office_and_conf.png cleanly clear of the open door leaf (currently crashing straight into the doorway) and wrap the right window reveal in plaster/wood so zero raw gray exterior limestone shows indoors.",
        "INT-2 [L1 Restroom Fixtures & Framing — int_restroom_l1.png]: Carve a real recessed oval porcelain sink basin w/ chrome drain & curved gooseneck faucet (replacing the flat octagonal white disc), add vanity cabinet doors/pulls, toilet stall pilasters + headrail + door + porcelain toilet, and reposition the restroom camera clear of the foreground wall blocking the left half of the frame.",
        "INT-3 [Dual Kosher Kitchen Realism — int_kosher_kitchen.png]: Upgrade the bare gray refrigerator boxes w/ pastel stripes and faceted prep-island cylinders into a realistic dual Dairy/Meat commercial kitchen with visible stainless 6-burner ranges (cast-iron grates, knobs, oven doors, ducted exhaust hoods), recessed stainless triple-basin sinks w/ gooseneck pre-rinse sprayers, framed pantry doorway, smooth cookware w/ lids/handles, upper shelving & cove baseboards.",
        "INT-4 [Sculpted L1 Furniture, Sanctuary Details & Straight Wood Grain]: Replace ALL rigid 90-degree flat-slab chairs and sharp Lego-block orange/beige sofas (Sanctuary, Fireside Lounge, SE Library, Rec Lounge) with contoured cushioned chairs and rounded/beveled mid-century sofas w/ cushions & throw pillows; eliminate wavy zebra wood grain on the Bimah, Foyer/Coffee Bar cabinets & Conference table; upgrade the stiff flat-brick US & Israeli flags in Sanctuary (int_sanctuary_bimah.png — add proper Star of David on Israeli flag + draped poles), add velvet-mantled Torah scrolls w/ silver crowns in Aron HaKodesh, and draped Shabbat tablecloths w/ smooth plates/Kiddush cups/challah; upgrade Fireside fireplace white brick to stacked firewood logs + iron grate + glowing embers; replace chunky crayon-slab library books w/ varied slim Judaica volumes & add coffee carafes/mugs + baseboards throughout.",
        "INT-5 [Basement Rooms Polish — Mechanical, Archives/Laundry, Music & Rec]: Brighten and detail Basement Mechanical Room (pipes, gauges, louvered air handler, electrical panel instead of 2 blank cubes in darkness, int_bsm_mechanical.png); replace the 4 monolithic gray cubes & white box in Archives/Laundry w/ front-loading glass-drum washer/dryers & labeled archive shelving/filing cabinets (int_bsm_archives_laundry.png); detail ping-pong net/paddles, Music Room piano keys/pedals/rehearsal chairs/music stands, and varied kosher storage totes.",
        "TECH-1 [Zero True-2D SAT Coplanar Overlaps]: Offset the 3 remaining true-2D diff-material coplanar overlaps flagged in review_r01/geometry_inspection.json (2 Hillel_Golden_Oak vs Hillel_Dark_Walnut in Hillel_L1_Fireside_Lounge_And_Library; 1 Hillel_Black_Metal vs Hillel_Tablecloth in Hillel_L1_Sanctuary_And_Bimah) by >=5-10 mm so exact SAT hits 0.",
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
            "dossier": f"research/second_pass/buildings/{BUILDING_ID}/ARCHITECTURAL_SYNTHESIS.md",
            "inspected_sources": [
                f"research/second_pass/buildings/{BUILDING_ID}/sources/purdue_hillel_exterior_photo_newsletter_spring_2022.png",
                f"audit/{BUILDING_ID}/second_pass/sources/esri_z19_hillel_roof.png",
                f"audit/{BUILDING_ID}/second_pass/sources/purduehillel_org_hero.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/nl2023_imgs/p01_02.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/nl2023_imgs/p03_00.jpg",
            ],
            "geometry_inspection": f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            "sha256_match_builder": True,
            "object_count": geom["object_count"],
            "mesh_count": geom["mesh_count"],
            "light_count": geom["light_count"],
            "visible_lights": geom["visible_lights"],
            "leaked_objects": geom["leaked_objects"],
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
