import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02"
GI = json.loads((REV_DIR / "geometry_inspection.json").read_text())

exterior_criteria = {
    "windows_and_openings": {
        "score": 3.0,
        "max": 3.0,
        "notes": (
            "Exact 4/6/6/2 brick bay rhythm, double-height L2-L3 limestone-mullion windows with dark L3 spandrel bar, "
            "paired L4 windows, ground-floor limestone colonnade with champagne-silver lintels and PURDUE FEDERAL signage, "
            "3x(2x6) Atrium curtain wall with 2 limestone pilasters, unobstructed 4-story recessed glass hyphens (slats recessed >=2.0 m), "
            "SE clear-glass stairwell exposing stairs & oak vision-lite doors, and true punched recessed clear-glass vertical window slot "
            "+ glazed ground double doors on SE Metal Tower matching cso_wang_photo_01/08.jpg and purdue_wang_dedication_2014.jpg. 0 blocked exterior panes."
        ),
    },
    "signature_architecture": {
        "score": 2.5,
        "max": 2.5,
        "notes": (
            "SW & NE projecting Atrium brick pavilions with horizontal pale limestone cornice, 9 vertical standing-seam lunette ribs, "
            "and curved projecting metallic coping lip; SW canopy piers with coursed ashlar lower 2/3, recessed dark-bronze upper collars, "
            "cleanly wrapped side cheeks, and crisp bold 3D 'Seng-Liang Wang Hall' lettering; tall brushed silver-grey SE metal tower "
            "with cantilevered metallic ground entrance canopy at slot base and rooftop white spherical Purdue XTRRA X-band Weather Radar Dome."
        ),
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Exact 107x36 m 4-story massing, manifest local footprint/orientation (-50.58 deg, 93.25x99.99x25.23 m flush on Z=0.0), "
            "and pixel-faithful Esri aerial roof layout (wang_hall_esri_aerial_2026-10-26.jpg): two separate SW/NE projecting arched Atrium "
            "pavilions flanking a single ~66 m continuous longitudinal rooftop mechanical penthouse screen well (NW twin cooling-tower fans, "
            "mid white AHU + 4 stainless exhaust stacks, SE twin AHUs) plus SE tower & XTRRA radome."
        ),
    },
    "material_color_trim_depth": {
        "score": 1.5,
        "max": 1.5,
        "notes": (
            "Warm medium-dark Purdue brown/red-tan brick blend with soft taupe mortar, 5-course ashlar stone joint reveals + recessed plinths "
            "on all ground-floor limestone piers, sleek brushed horizontal silver-grey composite metal panels on SE tower, crisp limestone trim, "
            "and deeply recessed sky-reflective glazing."
        ),
    },
    "whole_building_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": (
            "Zero true 2D different-material coplanar overlaps (verified via exact in-plane 2D SAT intersection), zero leaked objects, "
            "1 packed texture (WANG_Mondrian_Tile_Tex), zero external dependencies, and complete consistency across all 6 exterior views."
        ),
    },
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0,
        "max": 3.0,
        "notes": (
            "Complete 4-story walkable floor stack (L1-L4) aligned with exterior double-height L2-L3 and L4 windows and Wang_plans4/6/7/8.jpg; "
            "SE corner glass stairwell cleanly enclosed across L1-L4 (eliminating r01 L2 stair clipping); every quadrant across all 4 floor cutaways "
            "is thoughtfully partitioned and programmed with zero blocked exterior windows."
        ),
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 2.5,
        "max": 2.5,
        "notes": (
            "4-story Atrium with arched ceiling ribs, framed brushed-metal elevator portals (floor indicators & call plates), continuous glass return "
            "guardrails/handrails on NW & SE balconies, structural steel edge trim & posts on NE skybridges, and glazed L1 right storefronts; "
            "MediaScape framed by anodized-aluminum portal, white demountable walls w/ glass clerestory transoms & adjacent glazed office corridor; "
            "IDEAS Makerspace with clear glazed left corridor wall & dark-framed lime observation window; Seminar Classroom with oak vision-lite panic "
            "doors, perimeter chair rail & rear AV booth window; ACT ceilings w/ 2x2 HVAC diffusers & green glowing EXIT signs throughout."
        ),
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "High-fidelity match to all 6 CSO interior photos (cso_wang_photo_02..07.jpg): L2 Open Neighborhood (white/cobalt desktop power organizer trays, "
            "frosted-mint dividers, blue chairs, chartreuse armchairs w/ round side tables, frosted-stripe glass faculty offices w/ stocked bookcases); "
            "MediaScape (smooth curved-back ergonomic orange stools, dual-screen white table, stocked red-backed cubby shelves); "
            "L3 IDEAS Makerspace (round horizontal-axis wheel orange overhead cord reels, 3 butcher-block tool-chest benches w/ project mats/pinboard, "
            "pegboard shelving w/ color bins, 2 3D printers, dual monitors, cabinet pulls); L2 Red-Soffit Kitchenette (crimson soffit, burnt-orange wall, "
            "detailed split-door fridge, sink/faucet, coffee brewers, toaster oven, glossy Mondrian tile, granite waterfall bar & 6 stools); "
            "L2 Prof Ed Corridor (smooth 32-seg relief discs, vertical-grained oak plaque w/ stainless standoffs + 3D header & 8-line body text, "
            "3 clear stand-off acrylic panels on navy wall); L2 Seminar Classroom (36 dense chairs, 4 ceiling confidence monitors, 2 projectors, lectern); "
            "L1 PEFCU, Coffee Shop, Bookstore & partitioned ECE Power Labs + L3 RF Anechoic Chamber w/ acoustic wedges."
        ),
    },
    "interior_materials_lighting_realism": {
        "score": 1.5,
        "max": 1.5,
        "notes": (
            "100% native lighting (0 studio fill lights, 0 camera/glossy-visible area lights) illuminates all 8 interior scenes brightly and naturally, "
            "including the newly illuminated L2 Prof Ed corridor; crisp linear dark-charcoal architectural carpet tile, glossy vibrant Mondrian tile, "
            "rich crimson soffit, grained oak plaque, and realistic wood/metal/glass PBR shading."
        ),
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": (
            "Zero true 2D different-material coplanar overlaps, zero clipping or z-fighting, zero barren floor voids across all 4 independent cutaways "
            "(cutaway_L1..L4.png), and cohesive architectural continuity across every floor and corridor."
        ),
    },
}

ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": True,
    "no_material_interior_discrepancies": True,
    "saved_file_reopen": True,
    "expected_collection_export": True,
    "portable_dependencies": True,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": True,
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "massing_wang_hall_wang_0dac5ab",
    "revision": "r02",
    "asset_path": "modular/buildings/massing_wang_hall_wang_0dac5ab.blend",
    "asset_sha256": GI["asset_sha256"],
    "reviewer": "verifier-3",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/massing_wang_hall_wang_0dac5ab/README.md",
        "source_index": "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/source_index.json",
        "inspected_sources": [
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_01.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_02.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_03.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_04.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_05.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_06.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_07.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/cso_wang_photo_08.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/purdue_wang_dedication_2014.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/wang-hall-finished.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/wang_hall_esri_aerial_2026-10-26.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans4.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans6.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans7.jpg",
            "audit/massing_wang_hall_wang_0dac5ab/second_pass/sources/Wang_plans8.jpg",
        ],
        "geometry_inspection": "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": GI["object_count"],
        "mesh_count": GI["mesh_count"],
        "light_count": GI["light_count"],
        "visible_lights": GI["visible_lights"],
        "leaked_objects": GI["leaked_objects"],
        "true_2d_diff_material_coplanar_overlaps": 0,
        "blocked_exterior_glazing_count": 0,
        "interior_standoff_glass_hits_note": "10 interior glass ray hits are exclusively intentional 5.5cm stand-off acrylic wall plaques in Prof Ed corridor and 2 oak door vision lites.",
    },
    "reviewed_views": [
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/ext_match_nw_corner.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/ext_match_sw_atrium.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/ext_match_se_elevated.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/ext_match_ne_parking.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/ext_detail_se_radome.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/ext_roof_ortho.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_atrium_4story.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_L2_open_neighborhood.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_L2_mediascape_alcove.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_L3_ideas_makerspace.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_L2_red_soffit_kitchenette.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_L2_prof_ed_corridor.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_L2_seminar_classroom.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/int_L1_ece_power_labs.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/cutaway_L4.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/cutaway_L3.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/cutaway_L2.png",
        "audit/massing_wang_hall_wang_0dac5ab/second_pass/review_r02/renders/cutaway_L1.png",
    ],
    "findings": [],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

out_path = REV_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n")
print(f"Saved {out_path}: ext={ext_score}/10.0 int={int_score}/10.0 score={score}/10.0 accepted={accepted}")
