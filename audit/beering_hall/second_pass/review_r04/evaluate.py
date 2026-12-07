import json, datetime, os

out_dir = "audit/beering_hall/second_pass/review_r04"
geom = json.load(open(os.path.join(out_dir, "geometry_audit.json")))
zf = json.load(open(os.path.join(out_dir, "zfighting_audit.json")))

exterior_criteria = {
    "windows_and_openings": {
        "max": 3.0,
        "awarded": 2.15,
        "citations": ["B01", "B02", "B03", "B04", "B05", "B06", "B08", "B09", "crop_tower_sw.jpg", "crop_office_bar.jpg", "matched_b01_courtyard_se.png", "ext_closeup_tower_sw.png", "ext_closeup_rotunda_east.png"],
        "deductions": [
            "-0.35: 6 tall South Office Bar glazing bays have red brick spandrels slicing across F2/F3, F3/F4, F4/F5 instead of continuous dark vertical glass/bronze spandrel panels with a single limestone belt-course crossing at F4/F5 (B01/B02/crop_office_bar vs matched_b01).",
            "-0.25: Central Square Tower West F6 flanking windows are paired instead of widely separated, horizontal white bars wrongly cross the 3-pilaster central limestone frame, and horizontal stone bands sit at floor slabs instead of F4/F5/F6 window heads stopping at outer vertical pilasters (crop_tower_sw vs ext_closeup_tower_sw).",
            "-0.15: Floor 6 paired windows use vertical center mullions instead of horizontal lower operable sash bars + rough-faced stone lintels/sills, and 7F West terrace door/window positions on Central Tower east face are reversed (B08 vs matched_b08).",
            "-0.10: Recessed East Terrace F6/F7 single windows obscured by oversized rotunda overhang instead of clearly centered on recessed east brick wall (B04/crop_office_bar vs ext_closeup_rotunda_east)."
        ]
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 1.65,
        "citations": ["B03", "B04", "B05", "B07", "crop_office_bar.jpg", "crop_sw_wing.jpg", "ext_closeup_rotunda_east.png", "ext_roof_full.png", "matched_b07_south_portal.png", "ext_closeup_courtyard_connector.png"],
        "deductions": [
            "-0.30: White rooftop Rotunda bottom white collar overhangs outward past the curved brick drum and projects over empty air on the east terrace side, leaving a black triangular gap at its SW roof junction (ext_closeup_rotunda_east, ext_roof_full vs B03/B04/crop_office_bar where drum sits flush/slightly inset inside brick parapet coping and only top crown overhangs).",
            "-0.30: South & North entrance portals lack the deep sloped/beveled precast concrete canopy hood, double stepped brick piers with recessed vertical brick shadow slot, readable 'Steven C. Beering Hall of Liberal Arts and Education' + Purdue P emblem on dark transom (currently 2 blank gold bars), continuous horizontal limestone wall-to-pier bands, and have a protruding floating white ground mat (B07/B05 vs matched_b07/ext_closeup_sw_wing).",
            "-0.15: Courtyard Connector (1H01) entrance canopy overhangs awkwardly into SE corner and lacks the wide beveled precast hood + recessed portal geometry of B03/crop_office_bar (ext_closeup_courtyard_connector).",
            "-0.10: South/North F2-F3 cross-medallion square window stone blocks are overly chunky/stark white compared to subtle flush masonry crosses in B05/crop_sw_wing."
        ]
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 1.75,
        "citations": ["S_GIS", "S_LIDAR", "B03", "B06", "B08", "B12", "aerial_calibrated_grid.png", "ext_roof_full.png", "ext_closeup_sw_wing.png"],
        "deductions": [
            "-0.15: Visible black miter gaps at SW/NW West-Wing dark eave fascia corners (ext_closeup_sw_wing) and protruding solid black block on West-Wing flat roof well instead of recessed skylight/mechanical well (aerial_calibrated_grid vs ext_roof_full).",
            "-0.10: Dark roof seam line slicing between Semicircle and Courtyard Connector flat roofs (matched_b04); Central Tower East clerestory face shows 3 wide dark louver bays in B08 rather than 6 narrow bays."
        ]
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.10,
        "citations": ["B01", "B03", "B05", "B08", "crop_sw_wing.jpg", "crop_office_bar.jpg", "ext_closeup_sw_wing.png", "ext_closeup_rotunda_east.png", "zfighting_audit.json"],
        "deductions": [
            "-0.25: Horizontal limestone stringcourse errors: 3 extra horizontal limestone bands on Curved SE Bay (F2/F3, F3/F4, F5/F6 — real building has only ONE upper continuous band at F4/F5 sill level crossing the 6 tall bays); West Classroom Wing missing the continuous pale limestone lintel band running across all Floor 3 window heads ~4 brick courses below the dark bracketed eave (crop_sw_wing vs ext_closeup_sw_wing); Semicircular drum F2 band too thick and too low.",
            "-0.15: 7F precast penthouse cladding too bright cream-white instead of warm beige/taupe concrete panels with crisp vertical panel reveal joints & angled downspout top elbows (B08); 1,776 same-facing exterior coplanar different-material overlaps (757 brick/bronze, 498 brick/rough limestone, 99 brick/smooth limestone, 88 brick/eave, 79 brick/roof membrane)."
        ]
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 0.80,
        "citations": ["ext_roof_full.png", "ext_ne_oblique.png", "ext_nw_oblique.png", "matched_b01_courtyard_se.png", "matched_b03_drone_se.png", "matched_b05_drone_sw.png"],
        "deductions": [
            "-0.20: Cross-facade inconsistencies between extra curved-bay limestone bands, brick spandrels in courtyard tall bays, rotunda overhang roof gap, and SW/NW eave corner notches."
        ]
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 1.70,
        "citations": ["I01 (BOT 2022 pp.8-11)", "I02", "I03", "plan_floor1_cutaway.png", "plan_floor2_cutaway.png", "plan_f3_cutaway.png", "plan_f4_cutaway.png", "plan_f5_cutaway.png", "plan_floor6_cutaway.png", "plan_f7_cutaway.png", "probe_f2_westwing_void.png", "probe_f7_corridor_west.png", "int_07_vision21_rotunda.png"],
        "deductions": [
            "-0.75: ~1,000+ m2 of completely empty unbuilt interior floor zones: Floor 2 East half of West Wing (~600 m2 blank void missing restrooms, classrooms, North stairwell, and BRNG 2290 82-seat tiered lecture hall cited in I02); Floor 3 NE half of West Wing (~300 m2 blank void missing BOT p.10 restrooms, classrooms, and North stairwell); Floor 7 Central Square Tower (~320 m2 unfinished brick shell sealed behind a dead-end red brick wall cutting off elevator/stair access to Floor 7); Floor 1 NE/SE voids and un-doored Office Bar west-center dead room on F1-F6.",
            "-0.30: Vision 21 Rotunda (Room 7164) still has a brick wall stub + black triangular hole poking through the navy carpet floor on SW/west side (int_07_vision21_rotunda), black floor wedge on east side (plan_floor7_rotunda_cutaway), and no clean walkable doorway connecting 7F corridor into Rotunda (probe_f7_rotunda_floor_door).",
            "-0.25: Giant pitch-black circular/arc void clipping directly behind the Curved SE seminar table on all floors F1-F6 (plan_floor1/2/3/4/5/6_cutaway)."
        ]
    },
    "architectural_structure_walls_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 0.80,
        "citations": ["probe_south_stairwell.png", "probe_central_stairwell.png", "int_06_elevator_lobby.png", "probe_f4_north_corridor.png", "int_08_semicircle_commons_f1.png", "int_05_office_bar_south.png", "probe_native_classroom_sw.png", "probe_f2_brng2280_backwall.png"],
        "deductions": [
            "-0.65: Critical stairwell clipping & missing slab openings: South Stairwell flights ram directly into an unopened solid ceiling/floor slab AND jagged stair underside clips across the exterior South window with chunky vertical posts and pitch-dark interior (probe_south_stairwell); Central Stairwell has a giant pitch-black missing ceiling hole, floating wall stub, and black floor holes (probe_central_stairwell); F3 South stairwell is a tiny stub and North stairwell is missing on F2/F3.",
            "-0.45: Critical Elevator Lobby defects (int_06_elevator_lobby): giant pitch-black unsealed ceiling header void across the top of the corridor opening, left corridor wall floating ~0.4 m off floor over black void, right classroom wall stopping below ceiling & floating over black floor strip, and featureless grey elevator slabs without frames/parting seams + floating gold bars.",
            "-0.35: Corridor door swing clipping & unframed openings: Office Bar North corridor central-room doors swing 90 deg straight into the narrow hallway blocking passage while North office openings lack door leaves and have floating block pulls (probe_f4_north_corridor); BRNG 1284 Semicircle Commons ceiling troffers slice right through radial partition wall tops and radial offices lack front walls/doors (int_08_semicircle_commons_f1); BRNG 2280 rear door unframed into dark void with corner gap (probe_f2_brng2280_backwall).",
            "-0.25: Exposed red exterior brick on interior window jambs and sills in Office Bar and West classrooms instead of smooth painted plaster reveals and finished sills (int_05_office_bar_south, int_04_classroom_west, probe_native_classroom_sw)."
        ]
    },
    "signature_spaces_and_furnishings": {
        "max": 2.0,
        "awarded": 0.90,
        "citations": ["I02", "I03", "int_01_main_lobby.png", "int_02_ns_corridor.png", "int_03_brng2280_auditorium.png", "int_04_classroom_west.png", "int_07_vision21_rotunda.png", "int_08_semicircle_commons_f1.png", "probe_f1_brng1245.png"],
        "deductions": [
            "-0.45: BRNG 2280 Auditorium curved desk segments visibly clip/overlap each other, lectern is a plain brown cube, tiered seats are blocky L-shaped blue slabs, and acoustic wall slats are sparse thin sticks (int_03_brng2280_auditorium, probe_f2_brng2280_backwall).",
            "-0.40: Low-poly blocky furniture & blank signage: Vision 21 chairs are rigid 3-box Minecraft blocks (int_07); Main Lobby Purdue sign & wall display are blank gold stripes and monitors are thick featureless black slabs (int_01); classroom whiteboards lack frames, podiums are plain cubes, desks sit on heavy monolith slabs, Semicircle tables are 12-sided octagons; corridors lack exit signs, room plaques, and bulletin graphics (int_02).",
            "-0.25: Missing BRNG 2290 (82-seat tiered lecture room on F2 per I02) and cramped/boxy BRNG 1245 with frameless floating front slab (probe_f1_brng1245)."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 0.80,
        "citations": ["probe_native_lobby.png", "probe_native_classroom_sw.png", "plan_f3_cutaway.png", "plan_f4_cutaway.png", "plan_f5_cutaway.png", "probe_south_stairwell.png", "zfighting_audit.json"],
        "deductions": [
            "-0.40: All 4 central Office Bar conference rooms (F3-F5+) and stairwells are pitch-black with zero ceiling light fixtures (plan_f3/f4/f5_cutaway, probe_south_stairwell); West classrooms render dim murky grey under native lighting (probe_native_classroom_sw).",
            "-0.30: 1,945 same-facing coplanar different-material interior face overlaps causing potential z-fighting (724 plaster/oak, 657 ceiling grid/plaster, 192 office carpet/plaster, 69 bronze/cherry, 56 bronze/stainless, 41 terrazzo/plaster)."
        ]
    },
    "whole_interior_completeness_walkthrough": {
        "max": 1.0,
        "awarded": 0.35,
        "citations": ["plan_f3_cutaway.png", "plan_f4_cutaway.png", "plan_f5_cutaway.png", "plan_f7_cutaway.png", "probe_south_stairwell.png", "probe_central_stairwell.png", "probe_f4_north_corridor.png", "probe_f7_corridor_west.png"],
        "deductions": [
            "-0.65: Broken vertical and horizontal walkthrough continuity: stairwells blocked by solid unopened floor/ceiling slabs, Floor 7 sealed behind a dead-end brick wall from central elevators, Vision 21 lacks a clean hall doorway, Office Bar corridor blocked by 90-deg open doors, and ~1,000+ m2 of empty floor voids across F1/F2/F3/F7."
        ]
    }
}

ext_score = round(sum(c["awarded"] for c in exterior_criteria.values()), 2)
int_score = round(sum(c["awarded"] for c in interior_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": False,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": (geom["asset_sha256"] == "7791fd99fda6ed73de2fc20b5b782dc1363847c5e6e43e1481e4774145353556"),
    "expected_collection_export": (geom["collection_name"] == "Asset_beering_hall" and geom["scene_name"] == "Building_beering_hall"),
    "portable_dependencies": (len(geom["external_libraries"]) == 0 and len(geom["images"]) == 0 and len(geom["texts"]) == 0),
    "footprint_orientation_scale_preserved": (geom["gis_vertex_to_model_dist_mean_m"] < 0.35 and geom["gis_vertex_to_model_dist_max_m"] < 1.0),
    "no_clipping_or_zfighting": False
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "beering_hall",
    "revision": "r04",
    "asset_path": "modular/buildings/beering_hall.blend",
    "asset_sha256": geom["asset_sha256"],
    "reviewer": "verifier-2",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "geometry_audit": "audit/beering_hall/second_pass/review_r04/geometry_audit.json",
        "zfighting_audit": "audit/beering_hall/second_pass/review_r04/zfighting_audit.json",
        "sources_checked": [
            "research/second_pass/buildings/beering_hall/README.md",
            "audit/beering_hall/second_pass/sources/source_index.json",
            "B01-B12 real exterior photos + crop_sw_wing.jpg, crop_tower_sw.jpg, crop_office_bar.jpg, aerial_calibrated_grid.png",
            "Purdue BOT Oct 2022 Exhibit B Beering Hall Floor Plans (PDF pp. 8-11: Basement, F1, F3, F6)",
            "Purdue GIS FID 251 footprint & 2018 Indiana QL2 LiDAR datums"
        ],
        "automated_metrics": {
            "total_verts": geom["total_verts"],
            "total_faces": geom["total_faces"],
            "bounds_min": geom["bounds_min"],
            "bounds_max": geom["bounds_max"],
            "gis_mean_dist_m": geom["gis_vertex_to_model_dist_mean_m"],
            "gis_max_dist_m": geom["gis_vertex_to_model_dist_max_m"],
            "blocked_glass_faces": f"{geom['blocked_glass_count']}/{geom['glass_faces_checked']}",
            "same_facing_zfighting_exterior": zf["same_facing_exterior_total"],
            "same_facing_zfighting_interior": zf["same_facing_interior_total"],
            "stray_scene_objects_outside_collection": geom["objects_outside_collection"]
        }
    },
    "reviewed_views": sorted([f"audit/beering_hall/second_pass/review_r04/renders/{f}" for f in os.listdir(os.path.join(out_dir, "renders")) if f.endswith(".png")]),
    "findings": [
        "EXT-1 [South Office Bar 6 tall glazing bays]: Replace red brick horizontal spandrels at F2/F3, F3/F4, F4/F5 with continuous dark curtain-wall glazing + dark bronze/glass spandrel panels and ONE continuous pale limestone belt-course crossing at F4/F5 (matching B01/B02/crop_office_bar).",
        "EXT-2 [Curved SE Bay & West Wing horizontal limestone bands]: Remove the 3 extra horizontal limestone bands on the Curved SE Bay (keep ONLY F1 bands, ONE upper continuous band at F4/F5 sill level, and top F6 coping); ADD the missing continuous pale limestone lintel band running across all Floor 3 window heads ~4 brick courses below the West/South/North bracketed dark eave (crop_sw_wing); thin & raise the F2 Semicircle drum band.",
        "EXT-3 [White Rooftop Rotunda & Recessed East Terrace]: Reduce Rotunda base ring diameter so it sits flush/slightly inset inside the curved brick bay coping (only top circular crown overhangs slightly) eliminating the east air overhang and SW black roof gap (ext_closeup_rotunda_east, ext_roof_full vs B03/B04); center F6 & F7 single east windows cleanly on the recessed brick wall.",
        "EXT-4 [Central Square Tower]: Move horizontal limestone bands from floor levels to F4/F5/F6 window heads stopping cleanly at the outer vertical pilasters of the 3-pilaster central limestone frame (remove horizontal white crossbars inside the central frame); separate West-face F6 flanking windows to match crop_tower_sw; set Tower East clerestory face to 3 wide dark bays (B08).",
        "EXT-5 [South, North & Courtyard Portals + Floor 6/7 Detail]: Rebuild South/North portals with deep beveled precast concrete canopy hood, double stepped brick piers with recessed vertical brick slot, continuous wall-to-pier limestone bands, crisp 'Steven C. Beering Hall of Liberal Arts and Education' + Purdue P emblem on dark transom, and remove protruding white ground mat (B07). Refine Courtyard Connector canopy (B03/crop_office_bar). Swap 7F West terrace door/window positions, switch F6 paired windows to horizontal lower sash bars + rough-faced stone lintels/sills, warm 7F precast panel color with vertical reveal joints & angled downspout elbows (B08). Close SW/NW West-Wing eave corner miter gaps, recess flat roof well (remove protruding black box), and remove 1,776 exterior coplanar overlaps.",
        "INT-1 [Empty floor voids ~1,000+ m2]: Partition, door, light, and furnish Floor 2 East half of West Wing (including BRNG 2290 82-seat tiered lecture room, restrooms, classrooms, North stairwell), Floor 3 NE half of West Wing (restrooms per BOT p.10, classrooms, North stairwell), Floor 7 Central Square Tower (elevator lobby + stairs + open passage connecting into 7F executive corridor — eliminate dead-end red brick wall!), Floor 1 NE/SE voids, and the un-doored Office Bar west-center dark room on F1-F6.",
        "INT-2 [Stairwells & Elevator Lobby critical clipping/voids]: Cut full stairwell floor/ceiling openings in all slabs so South, North, Central, and NE stairs NEVER ram into unopened ceilings/slabs or clip exterior windows; enclose stairwells cleanly with sloped handrails/guardrails, doors, and lighting (fix Central Stairwell black ceiling hole & floor gaps). Seal the giant pitch-black ceiling header void at the 4-Elevator Lobby corridor opening, ground the floating left corridor wall & extend right classroom wall to ceiling/floor, and frame elevator doors with stainless jambs, parting seams, and floor indicators (int_06_elevator_lobby).",
        "INT-3 [Vision 21 Rotunda & Curved SE suites]: Remove the brick wall stub + black triangular floor hole under the SW chair and black floor wedge on east side of Vision 21 (int_07, plan_floor7); build a clean walkable entry doorway from the 7F corridor into Vision 21 with zero diagonal glass/wall clipping. Fix the giant pitch-black arc void behind the Curved SE table on Floors 1-6.",
        "INT-4 [Corridors, Doors, Window Reveals & Troffer Clipping]: Flip/close Office Bar central conference doors so they do not swing 90 deg blocking the narrow hallway, add proper door leaves & lever hardware to North offices (probe_f4_north_corridor), move ceiling troffers clear of radial drywall walls in BRNG 1284 Semicircle Commons and enclose radial advising offices with glass/oak fronts & doors (int_08), frame BRNG 2280 rear door cleanly and close its corner gap, and line ALL interior window jambs & sills with smooth painted plaster + wood/stone sills (zero exposed exterior red brick inside rooms).",
        "INT-5 [Signature spaces, furniture, native lighting & Z-fighting]: Fix clipping/overlapping faceted desks in BRNG 2280, upgrade blocky lecterns/L-slab seats/Minecraft Vision 21 chairs/blank Lobby gold-bar signage/slab monitors/unframed whiteboards/12-sided tables, add exit signs & room plaques in corridors; add ceiling lights to all 4 pitch-black central Office Bar conference rooms (F1-F6) and stairwells + brighten dim West classrooms natively; eliminate 1,945 interior same-facing coplanar overlaps; also strip stray preview/review cameras/lights outside Asset_beering_hall before saving."
    ],
    "uncertainties": [
        "Lower North service-drive door/vent schedule remains partly inferred from BOT 2022 floor plans and B11/B12 due to lack of close street-level North service-drive photos.",
        "Floors 2, 4, 5, and 7 interior room layouts are extrapolated from verified BOT 2022 Floors 1, 3, 6 plans, Registrar room specs (BRNG 2280/2290/1245), and Vision 21 Room 7164 descriptions."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(os.path.join(out_dir, "result.json"), "w") as f:
    json.dump(result, f, indent=2)
print(f"BEERING_RESULT: ext={ext_score}/10 int={int_score}/10 score={score}/10 accepted={accepted}")
