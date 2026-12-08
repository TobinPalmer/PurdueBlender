import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(".")
REV_DIR = "audit/horticulture_building/second_pass/review_r01"
GEOM_PATH = os.path.join(REV_DIR, "inspection_report.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "d69336ba6e4a92820bf809abcd971cc4754de334c67a48079a56cd87ca93eb05"
assert geom["collection_present"] is True
assert geom["root_present"] is True
assert len(geom["leaked_objects"]) == 0
assert len(geom["cameras"]) == 0
assert len(geom["bad_visible_lights"]) == 0
assert len(geom["unpacked_images"]) == 0
assert len(geom["external_libraries"]) == 0
assert len(geom["external_fonts"]) == 0

reviewed_views = [
    "audit/horticulture_building/second_pass/review_r01/renders/ext_p01_north_portal_close.png",
    "audit/horticulture_building/second_pass/review_r01/renders/ext_p02_west_arched_portal.png",
    "audit/horticulture_building/second_pass/review_r01/renders/ext_p03_south_annex_egress.png",
    "audit/horticulture_building/second_pass/review_r01/renders/int_p03_L2_east_restroom_probe.png",
    "audit/horticulture_building/second_pass/review_r01/renders/int_p04_L3_nw_herbarium_stacks.png",
    "audit/horticulture_building/second_pass/review_r01/renders/int_p05_L3_east_stair_and_lab.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/matched_north_portal.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/matched_nw_ag_mall.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/matched_ne_ag_mall.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/matched_west_hort_dr.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/matched_sw_oblique.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/matched_east_marsteller.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/matched_se_garden.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/south_courtyard.png",
    "audit/horticulture_building/second_pass/revision_r01/renders/roof_aerial.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L1_north_lobby.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L1_conservatory.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L1_hort117_lecture.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L1_plant_science_lab.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L1_west_stairwell.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L1_restroom.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L2_la_drafting_studio.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L2_hla_main_office.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L2_seminar_222.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L2_east_stairwell_arched.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L3_herbarium_library.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/int_L3_genetics_lab.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/plan_L1_cutaway.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/plan_L2_cutaway.png",
    "audit/horticulture_building/second_pass/revision_r01/renders_interior/plan_L3_cutaway.png",
]

for p in reviewed_views:
    assert os.path.exists(os.path.join(ROOT, p)), f"Missing reviewed view: {p}"

exterior_criteria = {
    "massing_footprint_and_proportions": 9.8,
    "elevation_fidelity_and_openings": 8.8,
    "roof_terracotta_tiles_and_mechanicals": 9.6,
    "masonry_materials_and_color_fidelity": 8.6,
    "architectural_craft_egress_and_sat": 8.2,
}

interior_criteria = {
    "spatial_layout_and_stair_circulation": 7.0,
    "architectural_envelope_and_light_seals": 7.0,
    "restrooms_labs_and_herbarium_program": 6.6,
    "furnishings_millwork_and_mesh_polish": 7.4,
    "native_lighting_and_corridor_coverage": 7.5,
}

exterior_score = round(sum(exterior_criteria.values()) / len(exterior_criteria), 2)
interior_score = round(sum(interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round(0.5 * exterior_score + 0.5 * interior_score, 2)

findings = [
    {
        "id": "TECH-1",
        "severity": "blocker",
        "scope": "exterior+interior",
        "location": "1F SW South Window (uvz=[-18.33, -20.95, 1.61]) & 53 Same-Facing Same-Material SAT Overlaps",
        "issue": "(a) Independent 4-quadrant BVH glazing raycast detected 2 / 958 blocked exterior glass panes at uvz=[-18.33, -20.95, 1.61] (SW West-Wing South facade 1F left window) blocked across all 4 quadrants at dist=0.365-0.375 m by HORT_IntFurn_Stainless (fume hood/cabinet visibly pressed directly behind the glass in ext_p03_south_annex_egress.png and plan_L1_cutaway.png). (b) Independent same-facing SAT detected 33 overlaps at <=5.0 mm (53 at <=6.0 mm) — notably a massive 3.82 m2 same-facing HORT_ExtWall_Brick overlap at uvz=[11.05, 1.78, 5.86] (East-Wing courtyard corner) and repeated 0.056 m2 HORT_ExtTrim_LimestoneLight overlaps at z=11.14 (pilaster capitals overlapping the upper limestone frieze band).",
        "fix": "(a) Relocate the SW Soil/Propagation Lab stainless fume hood/cabinet cleanly onto a solid interior wall clear of all exterior windows (verify 0/958 blocked). (b) Trim the overlapping East-Wing brick wall segment at uvz=[11.05, 1.78, 5.86] and inset/separate the z=11.14 pilaster capitals and limestone trims by >=8 mm so both diff-mat AND same-mat same-facing SAT hit 0 at <=6.0 mm.",
    },
    {
        "id": "EXT-1",
        "severity": "major",
        "scope": "exterior",
        "location": "All Brick Elevations, North HORTICULTURE Frieze, West/East Juliet Balcony Transoms & SE West-Wing Sunken Egress",
        "issue": "(a) Under neutral physical daylight (bg=0.16, AgX 0.0), HORT_Brick renders pale dusty salmon/rose-tan instead of the rich, deep burnt-russet dark Purdue red-brown masonry seen in sv_north_main_center.jpg, sv_west_north.jpg, and sv_sw_oblique.jpg; the carved North 'HORTICULTURE' limestone inscription (ext_p01) is too faint/low-contrast. (b) On the West & East arched staircase portals (ext_p02 vs sv_west_north.jpg, sv_east_mid.jpg), the wrought-iron Juliet balcony railing sits directly over solid brick/limestone spandrel with no horizontal glazed transom window behind the railing. (c) On the South face of the West Wing (ext_p03_south_annex_egress.png), the 'sunken egress stairwell' is modeled as a solid raised white concrete block above grade with zero recessed stairwell pit/steps, and its metal handrail clips directly across the right edge of the South door jamb.",
        "fix": "(a) Deepen HORT_Brick ~25-35% into rich variegated dark Purdue red-brown masonry with subtle mortar contrast, slightly deepen the terracotta roof tiles, and boost carved shadow contrast on hort_portal_inscription.png so HORTICULTURE reads crisply. (b) Add the recessed horizontal glazed transom window directly behind the West & East Juliet balconies (below the limestone spandrel). (c) Recess the SE West-Wing egress pit cleanly into a dark concrete well with visible steps/grate and terminate the guardrail cleanly clear of the South door jamb.",
    },
    {
        "id": "INT-1",
        "severity": "blocker",
        "scope": "interior",
        "location": "1F & 2F Restrooms (int_L1_restroom.png, int_p03_L2_east_restroom_probe.png, plan_L2_cutaway.png)",
        "issue": "(a) In int_L1_restroom.png, the entire gray 2-stall toilet enclosure FLOATS ~30 cm off the floor with ZERO vertical floor-mounted pilasters/legs touching the floor, and its far side crowds the leftmost West window. (b) In int_p03_L2_east_restroom_probe.png and plan_L2_cutaway.png, the 2F East-Wing ADA Restroom has its ONLY entry doorway on the East wall opening straight into a private faculty office (zero corridor access!), with a bare dark wood door/wall behind it, and subway tile wainscot appears on only one wall while adjacent walls revert to bare plaster + wood baseboard.",
        "fix": "(a) Add grounded floor-to-headrail vertical stall pilasters + brushed-aluminum top headrail + door latches on all toilet stalls in BOTH 1F and 2F restrooms, shifting stalls strictly clear of exterior windows; wrap continuous subway-tile wainscot around all restroom walls (below window sills) with visible ceiling fixtures, soap/towel dispensers & waste bins. (b) Open the 2F Restroom doorway onto the West/South public corridor (never through a private faculty office) and close off the East faculty office wall solid.",
    },
    {
        "id": "INT-2",
        "severity": "blocker",
        "scope": "interior",
        "location": "West & East Arched Switchback Stairwells (int_L1_west_stairwell.png, int_L2_east_stairwell_arched.png, plan_L3_cutaway.png) & Corridor Lighting/Wall Gaps",
        "issue": "(a) In int_L2_east_stairwell_arched.png, jagged raw red-brick/bronze teeth poke through the upper-right interior plaster curve of the semicircular arched staircase window; in BOTH int_L1_west_stairwell.png and int_L2_east_stairwell_arched.png, a vertical plaster pier slices straight through the angled oak wall handrail (exposing a dark raw-brick gap behind it), and the inner handrail cuts awkwardly across the arched window sightline. (b) Sharp vertical floor-to-ceiling daylight/wall seam gaps appear on the right wall of int_L2_seminar_222.png, left wall of int_L2_la_drafting_studio.png, and far-right corner of int_L1_conservatory.png. (c) Adjacent N-S corridor doorways appear pitch-black unlit in int_L1_hort117_lecture.png and int_L2_seminar_222.png, and both L3 stairwell shafts appear dark/unlit in plan_L3_cutaway.png (and int_p05).",
        "fix": "(a) Smoothly wrap the interior plaster arch reveal cleanly around the semicircular fanlight openings on BOTH West & East stairwells with zero raw brick teeth; terminate/offset wall-mounted handrails cleanly around any structural pier with zero clipping and clean return posts; add dedicated native AREA lights in both stairwell shafts on L1-L3 AND along the N-S West/East corridors so zero pitch-black doorways appear. (b) Seal all partition-to-wall and partition-to-exterior-wall corner joints watertight (eliminating every vertical white/daylight seam slit in Seminar 222, LA Studio, and Conservatory).",
    },
    {
        "id": "INT-3",
        "severity": "major",
        "scope": "interior",
        "location": "L3 NW Herbarium Stacks (int_p04_L3_nw_herbarium_stacks.png), L3 Genetics Lab (int_L3_genetics_lab.png) & Interior Prop Craftsmanship",
        "issue": "(a) In int_p04_L3_nw_herbarium_stacks.png, the 3 L3 NW Herbarium Specimen Stacks are 3 giant blank flat solid brown monolith slabs with ZERO shelves, ZERO cabinet doors/handles, ZERO specimen boxes, ZERO tables/chairs, and dim lighting. (b) In int_L3_genetics_lab.png, the twin stainless -80C ultra-low freezers overlap the right 25% of the wall-mounted whiteboard, and all lab bench 'botanical specimens' (L1 Plant Lab & L3 Genetics Lab) are blocky stacked 8-sided terracotta/green Minecraft cylinders. (c) Across Lobby/Conservatory/Library/HLA Office: central Lobby circular display kiosk is a flat-shaded 16-gon cylinder with faceted 8-gon pots & spiky origami leaves; Library emerald banker's lamps are flat-shaded 6-sided hexagonal blocks; HLA Main Office (int_L2_hla_main_office.png) is overly sparse (3 slab desks with blank gray monitors in a huge hall); bookcase books are overly chunky bright primary-color blocks.",
        "fix": "(a) Rebuild the L3 NW Herbarium room with articulated double-door steel/oak herbarium specimen cabinets (recessed door panels, chrome latches, labeled cubbies/specimen boxes) plus a bright specimen-examination table, chairs, microscope & warm lighting. (b) Shift the L3 Genetics Lab -80C freezers cleanly clear of the whiteboard, and replace the blocky 8-sided lab bench cylinders with organic multi-leaf potted lab plants + glass beakers/flasks. (c) Smooth-shade and increase segments (24-32) on the Lobby circular display kiosk, lab stools, pots, and arched emerald banker's lamps; enrich HLA Main Office with reception counter, visitor chairs, filing cabinets, rug & botanical wall art; refine bookcases with slender, varied muted book-cloth spines.",
    },
]

result = {
    "building_id": "horticulture_building",
    "revision": "revision_r01",
    "asset_path": "modular/buildings/horticulture_building.blend",
    "asset_sha256": geom["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10,
    "criteria": {
        "exterior_overall": exterior_score,
        "interior_overall": interior_score,
        "geometry_and_zfighting_hygiene": 8.0,
        "portability_and_native_lighting": 9.5,
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": GEOM_PATH,
        "verification_script": os.path.join(REV_DIR, "verify_hort_r01.py"),
        "evaluator_script": os.path.join(REV_DIR, "evaluate_hort_r01.py"),
        "asset_counts": {
            "objects": geom["total_objects"],
            "meshes": geom["mesh_objects"],
            "lights": geom["light_objects"],
            "total_verts": geom["total_verts"],
            "total_faces": geom["total_faces"],
        },
        "sat_coplanar_check": {
            "sat_5mm_same_facing_diff": geom["sat_5mm_same_facing_diff_count"],
            "sat_5mm_same_facing_same": geom["sat_5mm_same_facing_same_count"],
            "sat_6mm_same_facing_diff": geom["sat_6mm_same_facing_diff_count"],
            "sat_6mm_same_facing_same": geom["sat_6mm_same_facing_same_count"],
        },
        "glazing_check": {
            "panes_checked": geom["glazing_panes_checked"],
            "blocked_count": geom["blocked_glazing_count"],
            "blocked_samples": geom["blocked_glazing_samples"],
        },
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [],
    "gates": {
        "reopened_asset_verified": True,
        "sha256_verified": True,
        "scene_collection_root_contract": True,
        "footprint_bounds_verified": True,
        "zero_stray_or_camera_objects": True,
        "zero_bad_visible_lights": True,
        "portable_pbr_and_packed_textures": True,
        "zero_sat_coplanar_overlaps_6mm": False,
        "zero_blocked_exterior_glazing": False,
        "exterior_10_of_10": False,
        "interior_10_of_10": False,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"WROTE {OUT_PATH} | score={overall_score} (ext={exterior_score}, int={interior_score}) | accepted={result['accepted']}")
