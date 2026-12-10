#!/usr/bin/env python3
"""Independent Second-Pass Visual Review #2 Evaluator for R228 Family Express #33 (massing_family_express_a07e1fb) revision_r01."""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
REVIEW_DIR = ROOT / "audit/massing_family_express_a07e1fb/second_pass/review_r01"
INSPECTION_JSON = REVIEW_DIR / "inspection_report.json"
RESULT_JSON = REVIEW_DIR / "result.json"


def main() -> None:
    insp = json.loads(INSPECTION_JSON.read_text(encoding="utf-8"))
    assert insp["asset_sha256"] == "dc7793d70e920b0804389dcc0a0df39a3c16d5915107cd3dbc6aa6c8eb62e2b5"

    exterior_criteria = {
        "windows_and_openings": {
            "score": 2.8,
            "max": 3.0,
            "notes": (
                "Crystal-clear storefront glazing (0 blocked glazing), accurate central double glazed "
                "doors flanked by twin 5-pane transom-topped window banks, and authentic solid side walls "
                "with single high frosted SSE restroom window; minor deductions for bare featureless ENE "
                "rear service door (missing lever/push-bar & exterior wall-pack light) and tight 6 cm "
                "interior margin between SSE frosted window (u=12.16..13.04) and restroom divider (u=12.10)."
            ),
        },
        "signature_architecture": {
            "score": 1.8,
            "max": 2.5,
            "notes": (
                "Strong overall massing matching OSM way/374563309 & way/860268807 (stepped hipped mansard "
                "with white parapet well & 6 RTUs, 46.13 m 6-bay cyan-striped canopy with 14 glossy black "
                "columns, golden frieze & white bollards), deducted for: (1) NW & SW patio umbrellas physically "
                "obstructing both exterior posters (MILK $2.99 & CRAVIN'S SQUARE DONUTS), (2) oversized flat "
                "white rectangular billboard on stilts for storefront roof emblem vs S09's compact contour logo, "
                "(3) rigid horizontal 90-deg Purdue flag plaques instead of S09's 45-deg angled pennant flags, "
                "and (4) pale boxy fuel dispensers missing S09's dark recessed central face & dual curved hoses."
            ),
        },
        "proportions_roof_and_silhouette": {
            "score": 1.7,
            "max": 2.0,
            "notes": (
                "Exact campus world-space OSM store & canopy footprints and stepped roof silhouette matching "
                "S01-S09; minor deductions for tiny pale-pink cocktail-parasol umbrellas (~1.2 m) instead of "
                "2.0-2.3 m burgundy cafe patio umbrellas and featureless flat gray top deck on the 46.13 m canopy."
            ),
        },
        "materials_color_and_depth": {
            "score": 0.6,
            "max": 1.5,
            "notes": (
                "Critical texture defects: fexp_brick_russet.png has a thick bright bottom mortar band "
                "(row_0=0.4685 vs row_mid=0.2390) causing a glaring horizontal white seam across all 4 brick "
                "elevations at Z~1.8 m; fexp_shingle_brown.png has non-periodic left-edge dark gaps causing "
                "vertical roof repeat seams and oversized patchy beige-olive tabs; brick reads pale salmon, "
                "gold frieze reads pale cream-yellow, canopy silver reads flat white, and logo emblems wash out."
            ),
        },
        "whole_building_consistency": {
            "score": 0.6,
            "max": 1.0,
            "notes": (
                "All forensic geometry gates pass at literal zeroes (0/0/0 SAT 4/6 mm, 0/3,051 BFS floating), "
                "but umbrella-poster collisions, brick/shingle repeat seams, and stark featureless ENE rear "
                "utility cubes/door break 360-degree visual consistency."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_and_circulation": {
            "score": 2.4,
            "max": 2.5,
            "notes": (
                "Well-organized 8-zone retail floorplan with relocated 12-door cooler wall + walkable cold "
                "vault, recessed restroom privacy corridor with zero sales-floor sightline, and full BOH rooms; "
                "minor deduction for missing dry-storage floor mop sink / electrical switchgear panels promised "
                "in interior_layout.md and tight SSE window clearance to restroom partition."
            ),
        },
        "furnishings_fixtures_and_equipment": {
            "score": 1.2,
            "max": 2.5,
            "notes": (
                "Strong bakery case with square donuts and clear beverage bar layout, but heavily held back by: "
                "(1) 100% unlabeled solid-color pastel toy blocks & cylinders on all 4 gondolas and matte cone "
                "bottles/blank cubes in the cold vault, (2) giant blank brown wood slab behind checkout with "
                "no tobacco/lottery shelving or impulse racks, (3) flower-pot cone toilet with plain rear rod, "
                "un-hollowed gray granite sink bottom, blank vanity front & missing 42-in side ADA grab bar, "
                "(4) blank dark-gray cube safe & bare desk/boxy chair in Manager Office, (5) missing prep-kitchen "
                "reach-in cooler, hood baffles & oven conveyor belt, and (6) missing dry-storage mop sink/switchgear."
            ),
        },
        "materials_lighting_trim_and_signage": {
            "score": 0.6,
            "max": 2.0,
            "notes": (
                "Crisp overhead department valances and clean invisible AREA lighting, but: (1) ZERO interior "
                "baseboards/cove base anywhere in the entire store, (2) flat untextured solid-tan prep kitchen "
                "floor instead of gridded quarry tile, (3) stark blank white walls in SW Cafe Nook, Manager "
                "Office & Dry Storage, (4) blank dark-gray CCTV monitor panes with zero camera feeds, and "
                "(5) restroom vanity mirror reading as a flat white board without sconce/contrast."
            ),
        },
        "geometry_integrity_and_zero_defects": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Independent Blender 5.3.1 fresh-open forensic verification passed at literal zeroes across "
                "every geometric gate: 0/0/0 same-facing AABB-sweep 2D-clipped SAT (4 mm & 6 mm), 0/3,051 "
                "exact BVH BFS floating (18 mm & 25 mm), 0 non-manifold edges, 0 smooth >65 deg edges, "
                "0 inverted closed shells, 0 mirrored image UVs, 0 sky leaks across 11 zones x 121 rays "
                "(1,331 rays), 0 visible AREA lights, and 11/11 portable packed RGBA textures."
            ),
        },
        "cutaway_and_visual_polish": {
            "score": 0.5,
            "max": 1.0,
            "notes": (
                "Clean 1F cutaway plan clarity, held back by unlabeled toy-block retail stock, missing "
                "baseboards, bare back-of-house/cafe walls, and unfinished restroom/checkout/kitchen details."
            ),
        },
    }

    exterior_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "severity": "CRITICAL",
            "scope": "exterior",
            "location": "All 4 brick walls (Z~1.8 m), all 8 mansard roof slopes, frieze band & canopy silver fascia",
            "summary": "Non-seamless horizontal white brick mortar seam, vertical shingle wrap seams & washed-out material colors vs S09",
            "details": (
                "fexp_brick_russet.png has a thick light-gray mortar band along its bottom edge (row_0=0.4685 "
                "vs row_mid=0.2390), producing a glaring horizontal white stripe across every brick elevation "
                "(r01_probe_01..03, ext_04..06). fexp_shingle_brown.png has dark left-edge notches producing "
                "vertical repeat seams and oversized patchy beige-olive shingle tabs. Brick reads pale salmon, "
                "frieze reads pale cream-yellow, and canopy silver reads flat white compared to S09."
            ),
            "required_fix": (
                "Regenerate fexp_brick_russet.png with exact integer course pitch dividing H (zero thick edge "
                "mortar) and deeper dark brown-russet brick tones matching S09; regenerate fexp_shingle_brown.png "
                "with 100% periodic wrap-around courses and finer dark charcoal-brown dimensional shingle scale; "
                "deepen Mat_Trim_GoldFrieze to rich mustard-gold and Mat_Canopy_Silver to medium brushed aluminum."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "CRITICAL",
            "scope": "exterior",
            "location": "NW & SW patio alcoves (u=-1.8..0, v=0..3.8 & v=18.5..22.4), storefront roof sign & canopy end-caps",
            "summary": "Patio umbrellas obstruct both wall posters; storefront roof billboard oversized & logo emblems washed out vs S09",
            "details": (
                "The NW patio umbrella directly blocks 'SQUARE' on 'CRAVIN'S SQUARE DONUTS' (r01_probe_01), "
                "and the SW patio umbrella directly blocks 'MILK' on 'MILK $2.99' (r01_probe_02). All 4 umbrellas "
                "read as tiny pale-pink ~1.2 m cocktail parasols instead of 2.0-2.3 m burgundy cafe umbrellas. "
                "The storefront roof 'FAMILY EXPRESS' sign is a huge white rectangular box on stilts rather than "
                "S09's compact contour-trimmed mansard logo, and logo/poster emblems wash out pale pastel."
            ),
            "required_fix": (
                "Move NW & SW patio umbrellas/tables cleanly clear of both wall posters (100% unobstructed poster "
                "sightlines), scale umbrellas to realistic ~2.0 m deep crimson/burgundy with paired patio chairs; "
                "replace the oversized white rectangular storefront roof billboard with a compact low-profile "
                "contour-backed FAMILY EXPRESS sign flush to the mansard slope; deepen magenta/cyan contrast and "
                "lower signage emission (0.08-0.12) so logos stay saturated in daylight."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "HIGH",
            "scope": "exterior",
            "location": "46.13 m fuel canopy columns/dispensers/roof (u=-30.1..-22.4) & ENE rear service wall (u=15.6)",
            "summary": "Rigid horizontal Purdue flag plaques, pale boxy fuel dispensers, flat canopy roof deck & bare rear service wall",
            "details": (
                "Purdue Boilermakers flags are rigid 90-deg horizontal street plaques instead of S09's angled "
                "~45-deg diagonal pennant flags; fuel dispensers are pale gray blocks with one tiny wire loop "
                "instead of S09's dark-charcoal recessed central face, dual curved black hoses, and cyan/magenta "
                "branding; canopy top deck is a featureless flat gray plane (S02 shows ribbed structural bays); "
                "ENE rear steel service door lacks push-bar/lever & overhead wall-pack light, and adjacent utility "
                "box/condenser are blank gray cubes."
            ),
            "required_fix": (
                "Mount Purdue Boilermakers flags on authentic ~45-deg angled poles with fuller banner geometry; "
                "upgrade fuel dispensers with dark-charcoal recessed central control faces, twin curved black hoses "
                "on both sides & crisp lower decals; add subtle ribbed/bay seam detailing to the canopy top deck; "
                "add lever/push-bar, overhead wall-pack light, louvered condenser grille/fan & conduit/meter on ENE wall."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "CRITICAL",
            "scope": "interior",
            "location": "All interior drywall walls, 4 central retail gondolas (u=4.8..11.2, v=4.5..14.4) & Walk-In Cooler Vault",
            "summary": "Zero interior baseboards anywhere in the store; 100% unlabeled pastel toy-block retail stock & matte cone bottles",
            "details": (
                "Every interior drywall wall meets the tile floor with zero cove base or wood baseboard "
                "(r01_probe_05..06, int_01, int_08, int_10..11). All 4 retail gondolas are stocked exclusively with "
                "blank monochromatic pastel cubes and cylinders with zero packaging labels or shelf price-tag strips; "
                "Walk-In Cooler bottles look like opaque matte pastel bowling pins and reserve cases are blank brown cubes."
            ),
            "required_fix": (
                "Add continuous commercial dark-charcoal cove base or wood baseboard (10-12 cm tall) along all "
                "drywall walls throughout the store; apply packed convenience-store packaging label textures "
                "(snacks, chip bags, boxed drinks, labeled glossy bottles w/ distinct caps, taped cartons on pallets) "
                "and dark shelf price-tag rails across all 4 gondolas and the Walk-In Cooler."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "HIGH",
            "scope": "interior",
            "location": "Women's & Men's ADA Restrooms (u=8.7..15.25, v=0.35..4.3)",
            "summary": "Un-hollowed gray sink interior, cone toilet missing side ADA grab bar, blank vanity front & tight SSE window margin",
            "details": (
                "In r01_probe_04 & int_09, the vanity sink basin floor is flat gray granite under a white trim ring "
                "instead of a hollowed white glazed porcelain bowl; the toilet is a plain inverted cone with a bare "
                "vertical rod (no contoured bowl/seat/Sloan valve body) and lacks the required 42-in side ADA grab bar; "
                "the wood vanity front is a flat blank slab with zero doors/pulls; the mirror reads as a flat white "
                "plaque; and the SSE frosted window (u=12.16..13.04) sits just 6 cm from the dividing wall (u=12.10)."
            ),
            "required_fix": (
                "Hollow out a crisp white glazed porcelain sink bowl with chrome drain; sculpt a contoured commercial "
                "ADA toilet with Sloan flushometer valve body/handle and add the 42-in side ADA grab bar beside the "
                "36-in rear bar; add paneled double vanity cabinet doors w/ pulls; add a framed mirror w/ overhead "
                "chrome LED vanity sconce & detailed TP/towel dispensers; shift the SSE frosted window East to u=12.8..13.7."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "HIGH",
            "scope": "interior",
            "location": "Checkout back wall, Cravin's Prep Kitchen, Java Wave Bar, SW Cafe Nook, Manager's Office & Dry Storage",
            "summary": "Blank checkout monolith, flat untextured kitchen floor/hood, stark empty cafe/office walls, cube safe & missing stockroom fixtures",
            "details": (
                "Behind checkout is a giant blank brown wood slab with no tobacco/lottery shelving or impulse racks "
                "(r01_probe_05); Cravin's Prep Kitchen has a flat solid-tan floor (no quarry tile grid), featureless "
                "gray hood box, plain dark oven box, empty right wall & no reach-in prep cooler (int_04); Java Wave "
                "bar lacks cup/lid/condiment organizers & waste chute slots (int_03); SW Cafe Nook has a stark blank "
                "wall & boxy chairs (int_08); Manager's Office has empty walls, blank dark-gray cube safe, blank "
                "CCTV monitor screens, bare desk & slab chair (r01_probe_06); Dry Storage has 16 identical blank cubes "
                "and omits the floor mop sink, electrical switchgear panels & rear door push-bar (int_11)."
            ),
            "required_fix": (
                "Add stocked behind-counter tobacco/lottery shelving, impulse racks & POS card readers/scanners at "
                "Checkout; add gridded quarry-tile floor texture, stainless hood baffles/lights, oven conveyor belt, "
                "reach-in prep cooler & wall shelf in Prep Kitchen; add cup/lid/condiment caddy & waste chutes at "
                "Java Wave; add framed Family Express/Purdue wall graphic & contoured chairs in SW Cafe; furnish "
                "Manager's Office with articulated dial-handle safe, desk keyboard/lamp/binders, schedule whiteboard, "
                "file cabinet, realistic CCTV feed imagery & contoured chair; add floor mop sink, electrical switchgear "
                "panels w/ conduit, labeled cartons & rear door push-bar in Dry Storage."
            ),
        },
    ]

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_verified": True,
        "scene_collection_root_contract_ok": bool(insp["collection_ok"] and insp["root_ok"]),
        "z_ge_0_ok": bool(insp["z_ge_0_ok"]),
        "zero_stray_objects_or_visible_area_lights": (
            len(insp["stray_cameras"]) == 0
            and len(insp["stray_curves_fonts"]) == 0
            and len(insp["unparented_objects"]) == 0
            and len(insp["visible_area_lights"]) == 0
        ),
        "portable_packed_textures_ok": (
            len(insp["unpacked_images"]) == 0 and len(insp["bad_image_paths"]) == 0
        ),
        "shader_quality_ok": (
            len(insp["flat_2node_mats"]) == 0
            and len(insp["tex_wave_wood"]) == 0
            and len(insp["obj_tex_brick"]) == 0
        ),
        "zero_mirrored_image_uvs": insp["mirrored_img_uvs_count"] == 0,
        "zero_non_manifold_edges": insp["non_manifold_edges"] == 0,
        "zero_smooth_gt65_edges": insp["smooth_gt65_edges"] == 0,
        "zero_inverted_shells": insp["inverted_shells_count"] == 0,
        "zero_bvh_bfs_floating_18mm_25mm": (
            insp["bvh_bfs_floating_18mm_count"] == 0 and insp["bvh_bfs_floating_25mm_count"] == 0
        ),
        "zero_sat_aabb_2d_4mm_6mm": (
            insp["sat_aabb_2d_4mm"]["diff_mesh"] == 0
            and insp["sat_aabb_2d_4mm"]["cross_mat"] == 0
            and insp["sat_aabb_2d_4mm"]["same_mat"] == 0
            and insp["sat_aabb_2d_6mm"]["diff_mesh"] == 0
            and insp["sat_aabb_2d_6mm"]["cross_mat"] == 0
            and insp["sat_aabb_2d_6mm"]["same_mat"] == 0
        ),
        "zero_sky_leaks": len(insp["sky_leaks"]) == 0,
        "visual_exterior_and_interior_fidelity_ok": False,
    }

    accepted = (
        exterior_score == 10.0
        and interior_score == 10.0
        and overall_score == 10.0
        and all(gates.values())
    )

    result = {
        "building_id": "massing_family_express_a07e1fb",
        "building_name": "Family Express #33 (1812 Northwestern Ave)",
        "revision": "revision_r01",
        "review": "review_r01",
        "asset_path": "modular/buildings/massing_family_express_a07e1fb.blend",
        "asset_sha256": insp["asset_sha256"],
        "reviewer": "verifier-2",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "gates": gates,
        "evidence": {
            "inspection_report": "audit/massing_family_express_a07e1fb/second_pass/review_r01/inspection_report.json",
            "blender_version": insp["blender_version"],
            "mesh_count": insp["mesh_count"],
            "light_count": insp["light_count"],
            "total_polys": insp["total_polys"],
            "total_tris": insp["total_tris"],
            "material_count": insp["material_count"],
            "image_count": insp["image_count"],
            "island_count": insp["island_count"],
            "bounds_world": insp["bounds_world"],
            "forensic_counts": {
                "non_manifold_edges": insp["non_manifold_edges"],
                "smooth_gt65_edges": insp["smooth_gt65_edges"],
                "inverted_shells": insp["inverted_shells_count"],
                "bvh_bfs_floating_18mm": insp["bvh_bfs_floating_18mm_count"],
                "bvh_bfs_floating_25mm": insp["bvh_bfs_floating_25mm_count"],
                "sat_aabb_2d_4mm": {
                    k: insp["sat_aabb_2d_4mm"][k] for k in ("diff_mesh", "cross_mat", "same_mat")
                },
                "sat_aabb_2d_6mm": {
                    k: insp["sat_aabb_2d_6mm"][k] for k in ("diff_mesh", "cross_mat", "same_mat")
                },
                "mirrored_img_uvs": insp["mirrored_img_uvs_count"],
                "sky_leaks": len(insp["sky_leaks"]),
                "unpacked_images": len(insp["unpacked_images"]),
                "bad_image_paths": len(insp["bad_image_paths"]),
                "visible_area_lights": len(insp["visible_area_lights"]),
            },
            "diagnostics": insp["diagnostics"],
        },
        "reviewed_views": {
            "primary_sources": [
                "audit/massing_family_express_a07e1fb/second_pass/sources/S01_esri_aerial_z19.png",
                "audit/massing_family_express_a07e1fb/second_pass/sources/S02_esri_aerial_z20_closeup.png",
                "audit/massing_family_express_a07e1fb/second_pass/sources/S03_bing_aerial_z19.png",
                "audit/massing_family_express_a07e1fb/second_pass/sources/S04_bing_aerial_z20_closeup.png",
                "audit/massing_family_express_a07e1fb/second_pass/sources/S09_mapquest_1812_northwestern_ext.jpg",
            ],
            "builder_revision_r01_renders": sorted(
                [
                    f"audit/massing_family_express_a07e1fb/second_pass/revision_r01/renders_exterior/{p.name}"
                    for p in (
                        ROOT / "audit/massing_family_express_a07e1fb/second_pass/revision_r01/renders_exterior"
                    ).glob("*.png")
                ]
                + [
                    f"audit/massing_family_express_a07e1fb/second_pass/revision_r01/renders_interior/{p.name}"
                    for p in (
                        ROOT / "audit/massing_family_express_a07e1fb/second_pass/revision_r01/renders_interior"
                    ).glob("*.png")
                ]
            ),
            "independent_review_r01_probes": [
                "audit/massing_family_express_a07e1fb/second_pass/review_r01/renders/r01_probe_01_ext_nw_umbrella_poster_seam.png",
                "audit/massing_family_express_a07e1fb/second_pass/review_r01/renders/r01_probe_02_ext_sw_milk_poster_canopy.png",
                "audit/massing_family_express_a07e1fb/second_pass/review_r01/renders/r01_probe_03_ext_sse_seam_window.png",
                "audit/massing_family_express_a07e1fb/second_pass/review_r01/renders/r01_probe_04_int_restroom_womens_defects.png",
                "audit/massing_family_express_a07e1fb/second_pass/review_r01/renders/r01_probe_05_int_checkout_gondolas_blocks.png",
                "audit/massing_family_express_a07e1fb/second_pass/review_r01/renders/r01_probe_06_int_office_bare_safe.png",
            ],
        },
        "findings": findings,
        "uncertainties": [],
    }

    RESULT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {RESULT_JSON}: ext={exterior_score}/10, int={interior_score}/10, "
        f"overall={overall_score}/10, accepted={accepted}"
    )


if __name__ == "__main__":
    main()
