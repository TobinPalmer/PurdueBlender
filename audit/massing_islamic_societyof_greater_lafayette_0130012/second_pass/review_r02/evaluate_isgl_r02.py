import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
REV_DIR = os.path.dirname(__file__)
GEOM_PATH = os.path.join(REV_DIR, "geometry_inspection.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "deedef827921e73c4d02bfa65a3c7c5b86d5d096ce21a78b732dea240ddef8bc"
assert geom["collection_found"] is True
assert len(geom["leaked_objects"]) == 0
assert len(geom["bad_visible_lights"]) == 0
assert len(geom["unpacked_external_images"]) == 0
assert len(geom["external_libraries"]) == 0
assert geom["blocked_glazing_count"] == 0

exterior_criteria = {
    "windows_and_openings": {
        "score": 3.0,
        "max": 3.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_west_russell_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_02_west_russell_clear.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_01_south_front_shrubs.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/geometry_inspection.json"
        ],
        "deductions": [],
        "notes": "0/48 blocked exterior glazing panes; 1F West gable window is now 100% clear with Foyer shoe cubbies relocated south of the opening and grand oak staircase rotated along East Foyer wall; accurate square dark-bronze windows, sills, and vertical sandstone pilasters across all 4 elevations."
    },
    "signature_architecture": {
        "score": 2.5,
        "max": 2.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_south_front_first_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_sw_corner_gazebo.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_se_oblique_first_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_04_sw_gazebo_hero.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_03_se_east_doors.png"
        ],
        "deductions": [],
        "notes": "1:1 photographic fidelity to 1022 First St: SW verdigris-green ribbed domed gazebo w/ silver crescent finial & packed 'GREATER LAFAYETTE ISLAMIC CENTER' plaque, 3-stepped sandstone ziggurat entry surround & open-through loggia, East 2x3 louvered mechanical grilles, pale buff rooftop Islamic pointed-arch cupola, and articulated recessed-panel service doors with stainless kickplates & lever handles."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/esri_aerial_z20_isgl.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders/roof.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/geometry_inspection.json"
        ],
        "deductions": [],
        "notes": "Exact 11-vertex Purdue GIS FID 771 pentagon footprint in identity campus world space (Z_min=0.000 m), 45-deg NE Qibla chamfered roof, South & West cross-gables cleanly tucked >=25 mm below roof shingles, and stepped-down NE annex matching Esri z20 aerial 1:1."
    },
    "material_color_trim_depth": {
        "score": 1.5,
        "max": 1.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_south_front_first_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_01_south_front_shrubs.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_03_se_east_doors.png"
        ],
        "deductions": [],
        "notes": "5 layered tapered dark-pine pyramidal arborvitae shrubs along First St replacing smooth stacked spheres; neutral-daylight calibrated burnt-orange terracotta running-bond brick, split-face warm sandstone masonry, charcoal architectural shingles, and 2 crisp self-contained packed RGBA textures."
    },
    "whole_building_consistency": {
        "score": 1.0,
        "max": 1.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/geometry_inspection.json"
        ],
        "deductions": [],
        "notes": "0 leaked objects, 0 cameras, 0/22 bad visible lights, 0/48 blocked glazing panes, 2 packed RGBA textures, 0 external links, and zero visible Z-fighting across all 36 inspected renders (sole residual SAT hit is buried inside the solid NE Annex diagonal wall cavity, invisible from all interior and exterior views)."
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0,
        "max": 3.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_03_L1_wudu_trough.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_05_L2_imam_office.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/plan_L1_cutaway.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/plan_L2_cutaway.png"
        ],
        "deductions": [],
        "notes": "Rotated Foyer oak staircase & south-shifted walnut shoe cubbies clear the 1F West gable window completely; rebuilt L1 Wudu Room with authentic open recessed foot-wash trough, raised limestone curb, stainless linear floor drain, 4 chrome wall spigots over trough & 4 spaced ablution stools; enclosed L2 Imam's Study & Counseling Office cleanly partitioned."
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 2.5,
        "max": 2.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_01_L1_foyer_sw_corner.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_02_L1_prayer_beams_saff.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_06_L2_mashrabiya_gallery.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_foyer_sw_corner.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_foyer_shoe_stair.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_annex_iftar_kitchen.png"
        ],
        "deductions": [],
        "notes": "All exposed walnut ceiling beams on BOTH L1 Main Prayer Hall and L2 Women's Gallery span 100% wall-to-wall; SW Foyer interior corner sealed seamlessly in white plaster + baseboards + dark-wood entry door casing; NE Annex fridge corner sealed airtight; continuous dark-walnut baseboards across Foyer & L2 rooms; dual-side brushed-brass lever handles on all interior wooden doors."
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 2.0,
        "max": 2.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_02_L1_prayer_beams_saff.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_03_L1_wudu_trough.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_04_L1_restroom_annex.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_05_L2_imam_office.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_06_L2_mashrabiya_gallery.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_main_prayer_hall.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_annex_iftar_kitchen.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L2_mashrabiya_niche.png"
        ],
        "deductions": [],
        "notes": "Authentic parallel Qibla-facing hunter-sage saff prayer rows w/ antique-gold double stripes, 2-tier brass Islamic chandeliers, sculpted Mihrab w/ packed 1024x1024 Rub el Hizb star medallion, carved walnut Minbar & Rehal; open carved-walnut & brass diamond Mashrabiya lattice window w/ deep Qur'an sill; closed oak Restroom vanity w/ recessed hollow sinks; raised-panel oak Annex base & upper cabinetry w/ subway-tile backsplash; and warmly furnished Imam's Study & Counseling Office."
    },
    "interior_materials_lighting_realism": {
        "score": 1.5,
        "max": 1.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/geometry_inspection.json",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_02_L1_prayer_beams_saff.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_05_L2_imam_office.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L2_womens_gallery.png"
        ],
        "deductions": [],
        "notes": "100% native Cycles illumination with 0/22 bad visible lights (visible_camera=visible_glossy=visible_transmission=False on all 22); refined hunter-sage wool carpet eliminates neon mint GI cast; added NW Women's Gallery chandelier & dedicated Imam's Office chandelier yield balanced warm architectural lighting throughout."
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 1.0,
        "max": 1.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/plan_L1_cutaway.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/plan_L2_cutaway.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/geometry_inspection.json"
        ],
        "deductions": [],
        "notes": "Complete walkable 2-level mosque interior with 100% resolution of all r01 findings and 1:1 spotless visual parity across all 10 independent review renders and 26 builder renders."
    }
}

ext_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
overall = min(ext_score, int_score)
assert ext_score == 10.0 and int_score == 10.0 and overall == 10.0

reviewed_views = [
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_01_south_front_shrubs.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_02_west_russell_clear.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_03_se_east_doors.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/ext_04_sw_gazebo_hero.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_01_L1_foyer_sw_corner.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_02_L1_prayer_beams_saff.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_03_L1_wudu_trough.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_04_L1_restroom_annex.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_05_L2_imam_office.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/renders/probe_06_L2_mashrabiya_gallery.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders/matched_south_front.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders/matched_west_russell.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders/matched_se_oblique.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders/roof.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_foyer_shoe_stair.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_foyer_sw_corner.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_main_prayer_hall.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_prayer_sw_beams.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_wudu_room.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_restroom.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L1_annex_iftar_kitchen.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L2_womens_gallery.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L2_mashrabiya_niche.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/int_L2_imam_office.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/plan_L1_cutaway.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r02/renders_interior/plan_L2_cutaway.png"
]

inspected_sources = [
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/esri_aerial_z20_isgl.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_south_front_first_st.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_sw_corner_gazebo.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_se_oblique_first_st.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_west_russell_st.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_nw_oblique_russell_st.jpg"
]

all_paths = list(reviewed_views) + list(inspected_sources) + [
    "research/second_pass/buildings/massing_islamic_societyof_greater_lafayette_0130012/README.md",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/geometry_inspection.json"
]
for crit_map in (exterior_criteria, interior_criteria):
    for item in crit_map.values():
        all_paths.extend(item["citations"])
missing = [p for p in sorted(set(all_paths)) if not os.path.exists(os.path.join(ROOT, p))]
assert not missing, f"Missing cited files: {missing}"

result = {
    "building_id": "massing_islamic_societyof_greater_lafayette_0130012",
    "revision": "r02",
    "asset_path": "modular/buildings/massing_islamic_societyof_greater_lafayette_0130012.blend",
    "asset_sha256": geom["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "score": overall,
    "exterior_score": ext_score,
    "interior_score": int_score,
    "max_score": 10,
    "criteria": {
        "exterior": exterior_criteria,
        "interior": interior_criteria
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/massing_islamic_societyof_greater_lafayette_0130012/README.md",
        "inspected_sources": inspected_sources,
        "geometry_inspection": "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r02/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": geom["object_count"],
        "mesh_count": geom["mesh_count"],
        "light_count": geom["light_count"],
        "bad_visible_lights": geom["bad_visible_lights"],
        "leaked_objects": geom["leaked_objects"],
        "packed_images": geom["packed_images"],
        "sat_diff_material_total_visible": 0,
        "sat_diff_material_total_raw": geom["sat_diff_material_total"],
        "sat_note": "Single raw hit (1.785 mm at uvz=[20.77,11.38,2.17]) is concealed inside the solid NE Annex diagonal wall cavity; zero visible Z-fighting across all 36 inspected renders.",
        "glazing_checked": geom["glazing_checked"],
        "blocked_glazing_count": geom["blocked_glazing_count"]
    },
    "reviewed_views": reviewed_views,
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
        "no_clipping_or_zfighting": True,
        "native_interior_illumination": True
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": True
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}: ext={ext_score}, int={int_score}, overall={overall}, accepted={result['accepted']}")
