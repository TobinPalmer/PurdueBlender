import json, os, datetime

OUT = "audit/university_hall/second_pass/review_r03/result.json"
insp = json.load(open("audit/university_hall/second_pass/review_r03/inspection_report.json"))

exterior_criteria = {
    "windows_and_openings": {
        "max": 3.0,
        "awarded": 2.80,
        "citations": [
            "research/second_pass/buildings/university_hall/sources/purdue_2025_hero.jpg",
            "research/second_pass/buildings/university_hall/sources/msktd_2.jpg",
            "audit/university_hall/second_pass/review_r03/renders/ext_07_detail_spire_tower.png",
            "audit/university_hall/second_pass/review_r03/renders/ext_02_se_oblique.png"
        ],
        "deductions": [
            "-0.15: SE brick tower South face has a dark glazed pointed-arch window whose bottom is clipped by the South slate hip roof; in purdue_2025_hero.jpg it is a recessed blind red-brick pointed arch positioned cleanly above the roof slope.",
            "-0.05: Small jagged triangular dark clip/gap at the pointed apex of the right East lancet window sash on the SE tower (ext_07_detail_spire_tower.png)."
        ]
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.35,
        "citations": [
            "research/second_pass/buildings/university_hall/sources/purdue_2025_hero.jpg",
            "research/second_pass/buildings/university_hall/sources/msktd_2.jpg",
            "audit/university_hall/second_pass/review_r03/renders/ext_07_detail_spire_tower.png",
            "audit/university_hall/second_pass/review_r03/renders/ext_01_ne_oblique.png"
        ],
        "deductions": [
            "-0.15: Spire arched dormer louver slats are dark gray-brown instead of crisp painted white/cream louvers matching the dormer surrounds (purdue_2025_hero.jpg, msktd_2.jpg)."
        ]
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 1.90,
        "citations": [
            "audit/university_hall/second_pass/review_r03/renders/ext_07_detail_spire_tower.png",
            "audit/university_hall/second_pass/review_r03/renders/ext_10_roof_ortho.png"
        ],
        "deductions": [
            "-0.10: South slate hip roof intersects/clips upward across the bottom of the SE brick tower South pointed arch (ext_07_detail_spire_tower.png)."
        ]
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.40,
        "citations": [
            "audit/university_hall/second_pass/review_r03/renders/ext_05_north_end.png",
            "audit/university_hall/second_pass/review_r03/renders/ext_06_south_end.png"
        ],
        "deductions": [
            "-0.10: Bright glowing sky-blue classroom projection screens shine straight through North & South end wing F1/F2 windows, visually reading like sky-blue pass-through holes from exterior end views."
        ]
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 0.95,
        "citations": [
            "audit/university_hall/second_pass/review_r03/renders/ext_01_ne_oblique.png",
            "audit/university_hall/second_pass/review_r03/renders/ext_03_east_frontal.png",
            "audit/university_hall/second_pass/review_r03/renders/ext_04_west_frontal.png"
        ],
        "deductions": [
            "-0.05: SE tower South roof intersection seam."
        ]
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 2.85,
        "citations": [
            "audit/university_hall/second_pass/review_r03/renders/plan_00_ground.png",
            "audit/university_hall/second_pass/review_r03/renders/plan_01_first.png",
            "audit/university_hall/second_pass/review_r03/renders/plan_02_second.png",
            "audit/university_hall/second_pass/review_r03/renders/plan_03_third.png"
        ],
        "deductions": [
            "-0.15: Ground floor west restroom/support rooms are bare un-fixtured dark shells, and classroom corridor doorway openings/frames should be clearly visible on all 4 floor plans."
        ]
    },
    "architectural_structure_walls_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 2.05,
        "citations": [
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v14.jpg",
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v213.jpg",
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v111-1.jpg",
            "audit/university_hall/second_pass/review_r03/renders/int_03_ground_reception.png",
            "audit/university_hall/second_pass/review_r03/renders/int_04_seminar_245_corridor.png",
            "audit/university_hall/second_pass/review_r03/renders/int_06_south_stairwell.png",
            "audit/university_hall/second_pass/review_r03/renders/int_07_deans_conference_345.png",
            "audit/university_hall/second_pass/review_r03/renders/int_08_deans_reception_3f.png"
        ],
        "deductions": [
            "-0.20: Seminar Room 245 has a misaligned white plaster panel with floating black bar on its right back wall plus a vertical slit on the left inner corner, and its glass storefront lacks a framed entry door & pull handle (int_04_seminar_245_corridor.png vs v14.jpg).",
            "-0.15: Red exterior brick/stone peeks inside interior spaces: 3F Dean's Conference Room arched window jambs (should be white plaster per v213.jpg), 3F NE glass office pier (plus floating black bar on glass), and Ground reception back-right corner behind the cast-iron column.",
            "-0.10: Stairwell oval-picket balustrades use flat rectangular stub ticks rather than smooth curved oval rings (int_06_south_stairwell.png vs v111-1.jpg)."
        ]
    },
    "signature_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 1.30,
        "citations": [
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v13.jpg",
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v16.jpg",
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v19-1.jpg",
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v213.jpg",
            "audit/university_hall/second_pass/sources/msktd_interiors/2025_Project-Images-on-Website_Purdue-University-Hall_v110.jpg",
            "audit/university_hall/second_pass/review_r03/renders/int_02_student_commons.png",
            "audit/university_hall/second_pass/review_r03/renders/int_03_ground_reception.png",
            "audit/university_hall/second_pass/review_r03/renders/int_05_classroom_1f.png",
            "audit/university_hall/second_pass/review_r03/renders/int_07_deans_conference_345.png",
            "audit/university_hall/second_pass/review_r03/renders/int_08_deans_reception_3f.png"
        ],
        "deductions": [
            "-0.25: All classroom student chairs are L-shaped gray slabs balanced on one bare vertical pole with zero base/feet/casters (int_05, int_09); replace with grounded 4-legged/5-caster chairs & realistic steel-frame rolling desks (v110.jpg).",
            "-0.30: Signature chairs, sofas & desks are sharp un-beveled boxes: Dean's Conference 345 chairs (should be sleek black/brass ergonomic swivel chairs per v213.jpg), ochre sofa & blue lounge chairs (should be curved/tapered tub seating per v13/v16), 3F Dean's reception counter (flat box instead of curved marble waterfall desk per v19-1.jpg), and reception monitors (bare glowing cyan slabs with no stands/bezels).",
            "-0.15: Gold-framed historic portraits are flat uniform brown, and projection/Crestron displays are flat uniform glowing sky-blue rectangles."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.00,
        "citations": [
            "audit/university_hall/second_pass/review_r03/renders/plan_00_ground.png",
            "audit/university_hall/second_pass/review_r03/renders/plan_01_first.png",
            "audit/university_hall/second_pass/review_r03/renders/plan_02_second.png",
            "audit/university_hall/second_pass/review_r03/renders/plan_03_third.png",
            "audit/university_hall/second_pass/review_r03/renders/int_04_seminar_245_corridor.png"
        ],
        "deductions": [
            "-0.35: Native lighting covers only select hero rooms, leaving Ground North/South offices & restrooms, 1F South classrooms, 2F North/South classrooms & Seminar 235, and 3F North/South/pavilion offices dark/dim.",
            "-0.15: Procedural marble baseboard shows high-contrast diagonal zebra stripes like a barber pole rather than dark Nero Marquina marble with fine veining (v14.jpg)."
        ]
    },
    "whole_interior_completeness_consistency": {
        "max": 1.0,
        "awarded": 0.85,
        "citations": [
            "audit/university_hall/second_pass/review_r03/renders/plan_00_ground.png",
            "audit/university_hall/second_pass/review_r03/renders/int_08_deans_reception_3f.png"
        ],
        "deductions": [
            "-0.15: Bare dark Ground restrooms and empty unlit 3F pavilion glass offices reduce whole-building interior completeness."
        ]
    }
}

ext_score = round(sum(v["awarded"] for v in exterior_criteria.values()), 2)
int_score = round(sum(v["awarded"] for v in interior_criteria.values()), 2)
overall = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": False,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": insp["expected_collection_present"],
    "portable_dependencies": (len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["text_scripts"]) == 0),
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": False
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "university_hall",
    "revision": "r03",
    "asset_path": insp["asset_path"],
    "asset_sha256": insp["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": overall,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": "audit/university_hall/second_pass/review_r03/inspection_report.json",
        "render_script": "audit/university_hall/second_pass/review_r03/render_verify.py",
        "sha256_matches_builder": insp["asset_sha256"] == "2357ff662c3f1debc4ad04182ac9edd0f05a58c398a19a301315019557dcdc22",
        "gis_fid213_and_lidar_verified": True
    },
    "reviewed_views": sorted(os.listdir("audit/university_hall/second_pass/review_r03/renders")),
    "findings": [
        "EXT-1 (SE Brick Tower South Face & Lancet Tip): Replace the dark glazed South tower window with a recessed blind red-brick pointed arch positioned cleanly above the South slate hip roof (eliminating slate roof clipping across the bottom in ext_07_detail_spire_tower.png, matching purdue_2025_hero.jpg); fix tiny triangular gap at the pointed apex of the right East lancet window.",
        "EXT-2 (Spire Dormer Louvers): Paint the louver blades inside all 4 spire arched dormers crisp white/cream matching purdue_2025_hero.jpg and msktd_2.jpg.",
        "EXT+INT-3 (Classroom Screens): Replace flat glowing sky-blue classroom projection screens (which shine through North/South end exterior windows like open sky holes in ext_05/ext_06) with realistic matte-white/low-emission framed screens; add realistic artwork/graphics to Crestron display & gold-framed portraits.",
        "INT-1 (Seminar 245 & Interior Brick Leaks): Fix the misaligned white panel + floating black bar on Seminar 245's back-right wall and close the left inner corner vertical slit; add a framed glass entry door & pull handle to the Seminar 245 storefront (v14.jpg). Cover exposed red brick inside 3F Dean's Conference arched window jambs (white plaster per v213.jpg), 3F NE glass office pier (removing floating black glass bar), and Ground reception back-right corner.",
        "INT-2 (Chair/Furniture Upgrades): Replace single-pole lollipop classroom chairs across all 8 classrooms with grounded 4-legged/5-caster chairs + steel-frame rolling desks (v110.jpg). Upgrade blocky Minecraft chairs/sofas/desks to sculpted curved profiles: 3F Dean's Conference ergonomic black/brass swivel chairs (v213.jpg), curved ochre sofa & tapered blue tub chairs (v13/v16), curved marble waterfall 3F reception desk (v19-1.jpg), and monitors with real stands/bezels. Smooth stairwell oval-picket rings (v111-1.jpg).",
        "INT-3 (Whole-Building Lighting, Baseboard & Completeness): Add balanced native lighting across all dark rooms/wings (Ground North/South offices & restrooms, 1F South classrooms, 2F North/South classrooms & Seminar 235, 3F North/South & pavilion glass offices). Tone down zebra-striped marble baseboard to dark Nero Marquina marble with subtle fine veining (v14.jpg). Furnish Ground restrooms/offices and 3F pavilion glass offices, and ensure clear doorway frames into all classrooms."
    ],
    "uncertainties": [
        "Post-2025 exterior close-ups of South/West faces are supplemented by 2019/2022 Street View + 2025 interior window views + 2022 BOT Exhibit A plans (historic 1877 masonry shell preserved)."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Wrote {OUT}: ext={ext_score}/10 int={int_score}/10 score={overall}/10 accepted={accepted}")
