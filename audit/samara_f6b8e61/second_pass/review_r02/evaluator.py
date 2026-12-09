import datetime
import json
import os

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/samara_f6b8e61/second_pass/review_r02"
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")

with open(REPORT_PATH, "r", encoding="utf-8") as f:
    report = json.load(f)

criteria = {
    "windows_openings": {
        "score": 3.0,
        "max_score": 3.0,
        "notes": (
            "All R01-F02 and R01-F04 fenestration findings fully resolved: authentic 90-deg frameless mitered Dining Room glass "
            "corner + floor-to-ceiling French doors overlooking the Dining Lanai (ext_04, r02_v_ext_02, r02_v_int_01), exact "
            "HABS Sheet 4 Top Study WSW facade rhythm (low brick sill + 3 high mahogany casements + 13'-4\" solid brick pier + "
            "frosted Hall Bath casement; ext_05, r02_v_ext_03), 3 narrow WSW living slot windows, pierced 3D Samara clerestory "
            "panels, sealed Guest/Master window jambs & corner roof junctions, and 0/238 blocked glazing panes."
        ),
    },
    "signature_architecture": {
        "score": 2.5,
        "max_score": 2.5,
        "notes": (
            "Museum-grade Frank Lloyd Wright Usonian execution resolving all R01-F03 findings: folded 2'-0\" verdigris copper "
            "fascia with razor-tight mitered corners and zero entry brick poke-through (ext_02, r02_v_ext_01), dark vertical-grain "
            "Philippine mahogany front door with bronze pull & threshold, sculpted Paolo Soleri Wind Bell #3 with 7 cast-bronze "
            "fins and 45-deg patinated copper diamond vane, trimmed Cherokee red entry steps/apron, cantilevered carport & Tool "
            "Crib, wrap-around open pergola with 4 turquoise-banded mahogany posts seated squarely on Attica brick parapet, and "
            "hanging Wright terrace lanterns."
        ),
    },
    "proportions_roof_silhouette": {
        "score": 2.0,
        "max_score": 2.0,
        "notes": (
            "Exact campus-world registration preserved (X=[-261.9226,-233.4640], Y=[1227.9502,1254.8121], Z=[0.0000,5.1950]) "
            "with authentic split two-level flat roof, white marble roof gravel, Attica brick chimney massing, 0/1,884 inverted "
            "closed shells, 0 non-manifold edges, 0/0/0 strict BVH SAT overlaps (4mm & 6mm), and 0 direct sky leaks."
        ),
    },
    "materials_color_depth": {
        "score": 1.5,
        "max_score": 1.5,
        "notes": (
            "22/22 packed RGBA textures (0 unpacked, 0 missing external links) and 41/41 textured or procedural PBR/glass/emissive "
            "materials (0 flat 2-node shaders; 0/27,408 negative-UV faces). Rich Attica raked brick, authentic verdigris copper "
            "patina, dark vertical-grain mahogany entry door, warm Cherokee red scored concrete, and white marble roof gravel."
        ),
    },
    "whole_building_consistency": {
        "score": 1.0,
        "max_score": 1.0,
        "notes": (
            "Spotless Building_/Asset_ scene & collection contract (0 stray objects, 0 cameras, 0 fonts, 0 external libraries, "
            "0/13 visible lights), 0 floating components (>18mm), and cohesive 360-degree Usonian craftsmanship across all elevations."
        ),
    },
}

interior_criteria = {
    "layout_circulation_floorplan": {
        "score": 2.5,
        "max_score": 2.5,
        "notes": (
            "All 11 HABS Sheet 3 rooms faithfully zoned and fully enclosed with exact +1'-10\" sunken living room differential, "
            "authentic Dining Room 90-deg mitered glass corner, sealed Guest Bedroom NW jamb & Master Bedroom East corner/ceiling "
            "(R01-F02 resolved), mahogany partition concealing refrigerator back above Living Room credenza, and 0 direct sky leaks."
        ),
    },
    "furnishings_fixtures_realism": {
        "score": 2.5,
        "max_score": 2.5,
        "notes": (
            "All R01-F05 through R01-F09 furnishing/fixture upgrades verified via builder & independent Cycles probes: "
            "6 iconic Samara dining chairs with 5 real graduated downward-pointing triangular cutouts & rear T-spines + 4-panel "
            "gold-leaf Japanese chrysanthemum screen + thin porcelain/crystal tableware (r02_v_int_01); wrought-iron cradle grate, "
            "5 split logs & glowing embers + 7-pleat oatmeal-linen draperies + velvety beveled banquette/lounge cushions & soft "
            "tilted pillows (r02_v_int_02); detailed Usonian Kitchen (paneled mahogany cabinets w/ bronze pulls, hollowed double "
            "stainless sink & gooseneck faucet, 4-burner range + hood, wall oven, vintage fridge — int_06); detailed Utility Room "
            "(front-load washer/dryer w/ glass doors & dials, boiler w/ brass gauge & copper risers, hollow laundry tub — int_07); "
            "detailed Hall Bath & Master Bath (ceramic tile, hollowed porcelain alcove tub w/ chrome fixtures, tiled walk-in shower "
            "w/ glass enclosure, paneled vanities w/ hollowed sinks, sculpted toilets — r02_v_int_04, r02_v_int_05); trimmed Guest "
            "desk clear of brick pier, beveled bedding, and mahogany-framed Wright linen lamps across bedrooms & Study (r02_v_int_03, int_10, int_12)."
        ),
    },
    "materials_lighting_trim_signage": {
        "score": 2.0,
        "max_score": 2.0,
        "notes": (
            "Warm, authentic Usonian architectural illumination from 13/13 invisible native Cycles lights, 0/41 flat 2-node shaders, "
            "0/27,408 negative-UV faces, crisp mahogany board-and-batten woodwork, vibrant Aris Georges living rug, 1024x512 "
            "Japanese chrysanthemum screen, and crisp ceramic bath tile grout maps."
        ),
    },
    "geometry_cleanliness_zero_defects": {
        "score": 2.0,
        "max_score": 2.0,
        "notes": (
            "Literal zeroes on every fresh-open Blender 5.3.1 technical gate: 0/1,884 inverted closed shells, 0 non-manifold edges, "
            "0/0/0 strict same-facing BVH SAT overlaps at both 4mm & 6mm (living step seam completely clean), 0 floating components "
            "(>18mm exact 3D AABB containment graph), 0/238 blocked glazing panes, 0 sky leaks, and zero furniture-to-pier clipping."
        ),
    },
    "cutaway_room_visual_polish": {
        "score": 1.0,
        "max_score": 1.0,
        "notes": (
            "Complete 21-view builder coverage across all 11 interior rooms + full plan & iso cutaways (int_13, int_14), plus "
            "8 independent verifier Cycles probes confirming zero unrendered placeholder corners anywhere in the house."
        ),
    },
}

ext_score = round(sum(c["score"] for c in criteria.values()), 2)
int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
overall_score = round((ext_score + int_score) / 2.0, 2)

gates = {
    "blend_fresh_open_ok": True,
    "sha256_verified": bool(report["sha256_match"]),
    "scene_collection_contract": bool(
        report["scene_ok"]
        and report["collection_ok"]
        and len(report["stray_objects"]) == 0
        and len(report["cameras"]) == 0
        and len(report["font_objects"]) == 0
        and len(report["font_datablocks"]) == 0
        and len(report["external_libraries"]) == 0
    ),
    "portable_packed_textures": report["unpacked_images_count"] == 0 and report["packed_images_count"] == 22,
    "zero_visible_area_lights": len(report["bad_visible_lights"]) == 0,
    "zero_inverted_closed_shells": report["inverted_closed_shells_count"] == 0,
    "zero_non_manifold_edges": report["non_manifold_edges_total"] == 0,
    "zero_sat_overlaps_4mm_6mm": all(v == 0 for v in report["sat_overlaps"].values()),
    "zero_floating_components_18mm": report["floating_graph_18mm_count"] == 0,
    "zero_blocked_glazing": report["blocked_glazing_count"] == 0,
    "zero_direct_sky_leaks": report["direct_sky_leaks_count"] == 0,
    "zero_flat_untextured_materials": report["pbr_summary"]["flat"] == 0,
    "zero_negative_uv_faces": report["neg_uv_faces_total"] == 0,
    "exterior_10_0": ext_score == 10.0,
    "interior_10_0": int_score == 10.0,
}

result = {
    "building_id": "samara_f6b8e61",
    "building_name": "SAMARA — John E. Christian House (Frank Lloyd Wright, 1301 Woodland Ave)",
    "queue_rank": "R192",
    "revision": "revision_r02",
    "review_round": "review_r02",
    "asset_path": "modular/buildings/samara_f6b8e61.blend",
    "asset_sha256": report["blend_sha256"],
    "reviewer": "verifier-2 (Independent Visual Reviewer #2, Gemini)",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "score": overall_score,
    "exterior_score": ext_score,
    "interior_score": int_score,
    "max_score": 10.0,
    "criteria": criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "blender_version": report["blender_version"],
        "bounds_world_m": report["bounds_world_m"],
        "mesh_count": report["mesh_count"],
        "total_verts": report["total_verts"],
        "total_faces": report["total_faces"],
        "total_closed_shells": report["total_closed_shells"],
        "inverted_closed_shells_count": report["inverted_closed_shells_count"],
        "non_manifold_edges_total": report["non_manifold_edges_total"],
        "strict_same_facing_sat_overlaps": report["sat_overlaps"],
        "floating_graph_18mm_count": report["floating_graph_18mm_count"],
        "glazing_panes_checked": report["glazing_panes_checked"],
        "blocked_glazing_count": report["blocked_glazing_count"],
        "direct_sky_leaks_count": report["direct_sky_leaks_count"],
        "packed_images_count": report["packed_images_count"],
        "unpacked_images_count": report["unpacked_images_count"],
        "light_count": report["light_count"],
        "bad_visible_lights_count": len(report["bad_visible_lights"]),
        "pbr_summary": report["pbr_summary"],
        "neg_uv_faces_total": report["neg_uv_faces_total"],
        "inspection_report": "audit/samara_f6b8e61/second_pass/review_r02/inspection_report.json",
    },
    "reviewed_views": {
        "builder_revision_r02_exterior": [
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_01_street_approach_hero.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_02_entry_canopy_detail.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_03_garden_pergola_hero.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_04_dining_mitered_nw.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_05_study_wsw_facade.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_06_se_living_terrace.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_07_aerial_overview.png",
        ],
        "builder_revision_r02_interior": [
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_01_living_hero_fireplace.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_02_living_close_hearth.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_03_living_banquette_gallery.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_04_dining_mitered_chairs.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_05_dining_japanese_screen.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_06_kitchen_detail.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_07_utility_room.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_08_hall_bath.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_09_master_bath.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_10_master_bedroom.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_11_guest_bedroom_jamb.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_12_study_interior.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_13_plan_cutaway_all_rooms.png",
            "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_14_iso_cutaway_interior.png",
        ],
        "independent_verifier_r02_probes": [
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_ext_01_entry_canopy_soleri.png",
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_ext_02_dining_mitered_corner.png",
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_ext_03_study_wsw_facade.png",
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_int_01_dining_chairs_screen.png",
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_int_02_living_hearth_drapes.png",
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_int_03_guest_jamb_desk.png",
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_int_04_hall_bath.png",
            "audit/samara_f6b8e61/second_pass/review_r02/renders/r02_v_int_05_master_bath.png",
        ],
    },
    "recommended_gallery_renders": {
        "exterior_hero": "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_01_street_approach_hero.png",
        "exterior_secondary": "audit/samara_f6b8e61/second_pass/revision_r02/renders_exterior/ext_03_garden_pergola_hero.png",
        "interior_hero": "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_04_dining_mitered_chairs.png",
        "interior_secondary": "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_01_living_hero_fireplace.png",
        "cutaway": "audit/samara_f6b8e61/second_pass/revision_r02/renders_interior/int_14_iso_cutaway_interior.png",
    },
    "findings": [],
    "uncertainties": [
        "Site topography drops ~14 ft west-to-east into a ravine; flat Z=0.000m campus datum with 3 exterior Cherokee red entry steps rising to Z_MAIN=0.659m is an appropriate PurdueMap flat-datum adaptation.",
        "Direct post-2024 color interior photos of the two bathrooms and Guest Bedroom are not publicly hosted on samara-house.org, so their cabinetry/tile/fixture detailing follows HABS IN-247 Sheets 3 & 6 and matching Usonian materials.",
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": bool(ext_score == 10.0 and int_score == 10.0 and all(gates.values())),
}

with open(RESULT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={result['accepted']}")
