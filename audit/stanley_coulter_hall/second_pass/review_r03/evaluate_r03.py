import json, os, datetime

OUT = "audit/stanley_coulter_hall/second_pass/review_r03/result.json"
insp = json.load(open("audit/stanley_coulter_hall/second_pass/review_r03/inspection_report.json"))

exterior_criteria = {
    "windows_and_openings": {
        "max": 3.0,
        "awarded": 2.85,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/sources/purdue_english_front.jpg",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_02_south_portico_closeup.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_02_south_gallery_2h01.png"
        ],
        "deductions": [
            "-0.15: The 5 monumental 2nd-floor South gallery windows use straight horizontal top transoms rather than the subtle curved segmental-arch transom heads shown in purdue_english_front.jpg, and window glass shader reads slightly milky/frosted rather than crisp clear glass."
        ]
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.40,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/sources/purdue_english_front.jpg",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_02_south_portico_closeup.png"
        ],
        "deductions": [
            "-0.10: Minor dark vertical shadow slits at the left/right edges of the upper limestone panel above STANLEY COULTER HALL compared to the flush brick-framed stone panel in purdue_english_front.jpg."
        ]
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 1.85,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_01_south_frontal.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_03_ne_corner.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_10_roof_ortho.png"
        ],
        "deductions": [
            "-0.15: Visible dark overlapping fascia corner bumps/z-fighting where perpendicular eave fascias cross at corners (NE corner & 1917 step-in corner in ext_03_ne_corner.png, inner South pavilion corners in ext_01_south_frontal.png)."
        ]
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.45,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_09_courtyard_oblique.png"
        ],
        "deductions": [
            "-0.05: Courtyard planter beds are flat uniform green rectangles without grass/foliage texture."
        ]
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 0.95,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_03_ne_corner.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/ext_07_se_hero_oblique.png"
        ],
        "deductions": [
            "-0.05: Eave fascia corner crossings visible on oblique views."
        ]
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 2.70,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/sources/plan_p12_img1_Im1.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/plan_00_basement.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_06_basement_rotunda.png"
        ],
        "deductions": [
            "-0.30: Basement outer East/West wings (G002-G014, G054-G064), SW corner (G020-G025), and inner south courtyard rooms (G029-G041) are completely empty unpartitioned voids compared to BOT Exhibit C p.12, leaving a vast dark open cavern around the basement rotunda drum (int_06_basement_rotunda.png)."
        ]
    },
    "architectural_structure_walls_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 1.80,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_01_lobby_1h02.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_02_south_gallery_2h01.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_05_sc136_lounge.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_06_basement_rotunda.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/plan_01_floor1.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/plan_02_floor2.png"
        ],
        "deductions": [
            "-0.25: South Lobby 1H02 wood wainscoting floats horizontally ~1 m above the staircase walls instead of stepping/sloping down to the baseboard; awkward dark recessed step behind the upper vestibule arch header (int_01_lobby_1h02.png).",
            "-0.20: Raw exterior red brick is exposed inside interior window reveals (jambs & sills) in 2F South Gallery and SC 136 (int_02, int_05); finish interior reveals with painted plaster & window stools.",
            "-0.15: Basement Rotunda limestone drum is visibly faceted/low-poly with an open ceiling light-leak gap outside the drum (int_06_basement_rotunda.png).",
            "-0.10: Floor 1 (127/129) and Floor 2 (227/243) restroom rooms are bare empty boxes lacking stalls/vanities."
        ]
    },
    "signature_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 1.25,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_05_sc136_lounge.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_07_north_lab_179.png",
            "audit/stanley_coulter_hall/second_pass/revision_r03/renders_interior/int_lab_SC231.png",
            "audit/stanley_coulter_hall/second_pass/revision_r03/renders_interior/int_lecture_SC239.png",
            "audit/stanley_coulter_hall/second_pass/revision_r03/renders_interior/int_basement_rotunda.png"
        ],
        "deductions": [
            "-0.35: All computer lab chairs (SC 231, 179/183/189, 277/283/289) are flat L-slabs on single T-bar sticks (no 5-caster bases, keyboards, or mice), and Basement Rotunda stools are low-poly 12-sided disks on bare vertical pegs.",
            "-0.40: SC 136 yellow sofa is a featureless extruded L-slab (no cushions/arms/legs) and bookcase holds uniform Lego blocks (int_05); SC 239 podium is a bare brown box, lecture chairs are flat rectangular slabs, and a stray desk leg pokes out on the far right row."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.00,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_02_south_gallery_2h01.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_03_lecture_sc239.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_04_lab_sc231.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_05_sc136_lounge.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/int_07_north_lab_179.png"
        ],
        "deductions": [
            "-0.25: Native SC_Light_* area lights have camera/glossy ray visibility enabled, appearing as floating white rectangles on ceilings and in glass reflections (int_02, int_05).",
            "-0.25: Window & door vision-lite glass reads milky/frosted instead of crystal-clear glass; East/West side corridors flanking SC 231/239 and North computer lab 179 are dim under native lighting."
        ]
    },
    "whole_interior_completeness_consistency": {
        "max": 1.0,
        "awarded": 0.80,
        "citations": [
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/plan_00_basement.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/plan_01_floor1.png",
            "audit/stanley_coulter_hall/second_pass/review_r03/renders/plan_02_floor2.png"
        ],
        "deductions": [
            "-0.20: Unpartitioned empty Basement wings/inner rooms and un-fixtured restrooms break whole-building completeness."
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
    "building_id": "stanley_coulter_hall",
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
        "inspection_report": "audit/stanley_coulter_hall/second_pass/review_r03/inspection_report.json",
        "render_script": "audit/stanley_coulter_hall/second_pass/review_r03/render_verify.py",
        "sha256_matches_builder": insp["asset_sha256"] == "eb4e8435da04ea4e4db2d5c58f9d682491ccf5e056e588076cc2144fd5afd49b",
        "gis_fid56_submm_verified": True
    },
    "reviewed_views": sorted(os.listdir("audit/stanley_coulter_hall/second_pass/review_r03/renders")),
    "findings": [
        "EXT-1 (Eave Fascia Corners): Cleanly miter all roof eave/fascia corners to eliminate dark overlapping diagonal corner bumps/z-fighting (ext_03_ne_corner.png, ext_01_south_frontal.png).",
        "EXT-2 (South 2F Gallery Windows, Portico Panel & Glass): Add subtle curved segmental-arch top transom heads on the 5 monumental South 2F gallery windows and flush out the dark vertical edge slits beside the upper stone panel above STANLEY COULTER HALL (purdue_english_front.jpg); clear up milky/frosted window glass shader and add subtle turf/planting texture to courtyard planters.",
        "INT-1 (Basement Completeness & Rotunda): Partition, door, light, and furnish the empty Basement East/West wings (G002-G014, G054-G064), SW suite (G020-G025), and inner south courtyard rooms/corridor (G029-G041, GH05) per BOT Exhibit C p.12 (plan_00_basement.png); smooth-shade/higher-segment the curved Rotunda limestone drum and seal the ceiling-to-drum skylight gap eliminating the dark open cavern around it (int_06_basement_rotunda.png).",
        "INT-2 (Lobby 1H02, Window Reveals & Restrooms): Extend South Lobby 1H02 wood wainscoting down along the staircase pitch to the baseboard (currently floats ~1 m high in int_01_lobby_1h02.png) and clean up the dark recessed step behind the upper vestibule arch. Line ALL interior window jambs/sills with painted plaster & window stools (zero exposed red exterior brick in int_02, int_05). Add stalls, vanities & doors to Floor 1 (127/129) and Floor 2 (227/243) restrooms.",
        "INT-3 (Furniture & Lighting Polish): Set visible_camera=False (and disable glossy ray visibility) on all 28 SC_Light_* area lights so white rectangles do not appear on ceilings or in window reflections (int_02, int_05); brighten dim East/West side corridors and North lab 179; clear up milky door/window glass. Upgrade T-stick lab chairs & bare-peg Rotunda stools to grounded 5-caster chairs/real stools + keyboards/mice; sculpt SC 136 sofa (cushions/arms/legs) & varied books; refine SC 239 podium/chairs and remove stray desk leg on right row."
    ],
    "uncertainties": [
        "West exterior facade has no direct street-level photograph and is reconstructed from 2022 BOT Exhibit C plans and 1917 bilateral symmetry; interior finishes are representative Purdue CLA academic finishes grounded in room inventory."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Wrote {OUT}: ext={ext_score}/10 int={int_score}/10 score={overall}/10 accepted={accepted}")
