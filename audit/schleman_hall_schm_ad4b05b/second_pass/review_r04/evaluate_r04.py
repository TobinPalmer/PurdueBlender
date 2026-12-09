import json, os
from datetime import datetime, timezone

REV_DIR = "audit/massing_schleman_hall_schm_ad4b05b/second_pass/review_r04"
with open(os.path.join(REV_DIR, "inspection_report.json")) as f:
    insp = json.load(f)

ext_criteria = {
    "windows_and_openings": {
        "score": 3.0, "max": 3.0,
        "notes": "Exact bay counts on East (3+9+3), West (3+arch+6+arch+3), South (3 centered), and North elevations; dark-bronze multi-pane sashes, twin 2-story sunburst arched stairwell windows, transparent glazing revealing furnished interiors."
    },
    "signature_architecture": {
        "score": 2.40, "max": 2.5,
        "notes": "Outstanding classical dentil-pediment East portals (RECITATION BVILDING + HELEN B. SCHLEMAN HALL transom), twin West stairwell porticos w/ carved limestone balustrades, ADA ramps, brick pilasters w/ limestone capitals, and deep rafter-tail eaves. -0.10 minor polish: frieze panels flanking RECITATION BVILDING are rectangular instead of oval medallions (Schleman_Hall_portico_current_unknown_date.jpg), and the interior vestibule pendant slightly overlaps 'HALL' from outside."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0, "max": 2.0,
        "notes": "Exact 16-vertex GIS FID 224 footprint (+1.2786 deg CCW), LiDAR-verified height, and pixel-accurate terracotta hipped roof skirt + stepped West stairwell hips + flat EPDM roof deck with 3 skylight curbs and 6 vents matching aerial_schm_zoom.png."
    },
    "material_color_trim_depth": {
        "score": 1.5, "max": 1.5,
        "notes": "Rich red-brown running-bond brick, pale Indiana limestone plinth/belt course/cornice/balustrades, dark-bronze frames & downspouts, terracotta tile roof."
    },
    "whole_building_consistency": {
        "score": 1.0, "max": 1.0,
        "notes": "Watertight massing, clean joins across all four elevations and roof."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0, "max": 3.0,
        "notes": "Exact 3-story floor/ceiling alignment with exterior windows, twin dog-leg terrazzo stairwells S1/S2 beneath the West arches, elevator E1, open cross-corridors, stacked restrooms, and zero empty rooms across plan_01..03."
    },
    "architectural_structure": {
        "score": 2.30, "max": 2.5,
        "notes": "Spotless East entry vestibules (3D gold directory, oak wainscot), spotless 1F corridor (doorway-aware oak chair rail, vision-lite doors, terrazzo border, EXIT), sunlit West stairwells w/ zero raw interior brick. -0.15 for flat untextured room ceilings lacking ACT grid & HVAC diffusers; -0.05 for subtle smooth-shading triangles along stepped stair stringer face (int_05)."
    },
    "signature_interior_spaces_furnishings": {
        "score": 1.30, "max": 2.0,
        "notes": "2F ODOS Suite 207 (int_06) is outstanding (oak slats, dark gold-lettered plaque, desk, ficus, lounge). However other rooms need realism upgrades: -0.45 for crude 5-box Minecraft-style straight-back chairs across all classrooms, OSRR 216, SLS Library, Lounge 108 & 3F rooms + plain brown box lecterns; -0.25 for uniform repeating multicolored checkerboard bookshelf blocks in OSRR 216 & SLS Library, bare unframed whiteboard slabs, missing conference phone/TV/keyboards/clocks/projection screens, and Lounge 108 having 4 plain tables/box chairs instead of sofas/armchairs/coffee tables/study carrels."
    },
    "interior_materials_lighting_realism": {
        "score": 1.00, "max": 1.5,
        "notes": "100% native lighting w/ zero camera/glossy/transmission-visible light leaks. -0.30 because corner classrooms, OSRR 216, SLS Library, and Lounge 108 have only 1-2 troffers in ~10x10 m rooms, rendering noticeably dim; -0.20 for flat solid-color untextured room floors lacking carpet-tile weave/seams."
    },
    "whole_interior_completeness": {
        "score": 0.80, "max": 1.0,
        "notes": "Every room on all 3 floors is partitioned and occupied, but wall life (clocks, framed art/diplomas, corkboards, trash/recycling bins, framed whiteboards) is sparse in non-hero rooms (int_03, int_04, int_07..10)."
    }
}

ext_score = round(sum(v["score"] for v in ext_criteria.values()), 2)
int_score = round(sum(v["score"] for v in int_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": True,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": insp["expected_collection_present"] and len(insp["stray_objects_outside_collection"]) == 0,
    "portable_dependencies": len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["text_scripts"]) == 0,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": True
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

res = {
    "building_id": "massing_schleman_hall_schm_ad4b05b",
    "revision": "r04",
    "asset_path": insp["asset_path"],
    "asset_sha256": insp["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": ext_criteria,
    "interior_criteria": int_criteria,
    "evidence": {
        "reference_sources": [
            "audit/massing_schleman_hall_schm_ad4b05b/second_pass/sources/Schleman_Hall_portico_current_unknown_date.jpg",
            "audit/massing_schleman_hall_schm_ad4b05b/second_pass/sources/recitation_archive_1185.jpg",
            "audit/massing_schleman_hall_schm_ad4b05b/second_pass/sources/recitation_archive_1180.jpg",
            "audit/massing_schleman_hall_schm_ad4b05b/second_pass/sources/recitation_archive_1182.jpg",
            "audit/massing_schleman_hall_schm_ad4b05b/second_pass/sources/aerial_schm_zoom.png",
            "audit/massing_schleman_hall_schm_ad4b05b/second_pass/sources/crop_schm_south_se_2019.png",
            "audit/massing_schleman_hall_schm_ad4b05b/second_pass/sources/crop_schm_west_sw_2022.png"
        ],
        "inspection_report": os.path.join(REV_DIR, "inspection_report.json")
    },
    "reviewed_views": sorted(os.listdir(os.path.join(REV_DIR, "renders"))),
    "findings": [
        "EXT-1 (-0.10 minor polish): Convert the 2 rectangular frieze panels flanking 'RECITATION BVILDING' on the East portals to sculpted oval medallions matching Schleman_Hall_portico_current_unknown_date.jpg, and raise the East vestibule pendant slightly so 'HALL' on the glass transom reads unobstructed from outside (ext_02).",
        "INT-1 (-0.55): Replace crude 5-box straight-back chairs across classrooms, OSRR 216, SLS Library, Lounge 108 & 3F rooms with contoured ergonomic chairs (and swivel/armrest caster chairs in OSRR 216 & offices), and upgrade plain brown box classroom lecterns with sloped reading tops, monitors & mics (int_03, int_04, int_07..10).",
        "INT-2 (-0.55): Add 4-6 recessed troffers per large corner room to eliminate dim interiors (currently only 1-2 troffers in ~10x10 m rooms); add 2x2/2x4 ACT ceiling grid + HVAC diffusers + ceiling projectors; add subtle architectural carpet-tile weave/seams on room floors.",
        "INT-3 (-0.45): Replace uniform checkerboard bookshelf blocks in OSRR 216 & SLS Library with varied-height leather-bound law volumes; add conference phone, recessed grommets & wall TV in OSRR 216; furnish 1F Lounge 108 with real upholstered sofas/armchairs, coffee tables, study carrels & plants; add aluminum frames & marker trays to whiteboards, wall clocks, projection screens, keyboards/mice, framed art & trash/recycling bins.",
        "INT-4 (-0.05): Set sharp/flat shading on the stepped terrazzo stair stringer edge faces in West stairwells (int_05) to remove faint diagonal smooth-shading triangles."
    ],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

out_path = os.path.join(REV_DIR, "result.json")
with open(out_path, "w") as f:
    json.dump(res, f, indent=2)
print(f"SAVED {out_path}: ext={ext_score}, int={int_score}, score={score}, accepted={accepted}")
