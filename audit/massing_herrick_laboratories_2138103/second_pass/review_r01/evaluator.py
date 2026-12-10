#!/usr/bin/env python3
"""
Independent Second-Pass Evaluation Script — R146 Herrick Laboratories / Herrick Acoustics
Asset:   modular/buildings/massing_herrick_laboratories_2138103.blend
Review:  review_r01 (Verifier #2 — Independent Gemini Visual & Forensic Reviewer)
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def build_result():
    with open(REPORT_PATH, "r") as f:
        rep = json.load(f)

    criteria = {
        "windows_openings": {
            "score": 2.45,
            "max": 3.0,
            "notes": (
                "1957 wing ribbon schedules (10 West, 4+4 North, 8 West courtyard, 8 East courtyard w/ Bay 1 brick infill), "
                "6-pier portico recessed storefront, 4 shed dormers, 2 attic vent dormers, cut skylights, and windowless Mass C "
                "match primary sources well. Deductions: North hay-hood window is flat rectangular w/ grey lintel instead of "
                "4-column segmental-arched window + radial brick soldier arch (-0.25); Barn North flanking windows (V10->V11, "
                "V14->V15) are single horizontal 2x2 picture windows instead of paired tall vertical windows (-0.15); 1919 West/East "
                "2F barn gable & SW openings lack segmental brick arch heads and East Vestibule lacks an exterior entrance door (-0.15)."
            ),
        },
        "signature_architecture": {
            "score": 2.05,
            "max": 2.5,
            "notes": (
                "Major leap over baseline r2: true E-W/N-S cruciform gambrel barn, jerkinhead hay-hood mass, bell-cast cupola spire, "
                "1-1---1-1---1-1 6-pier portico, open-air 3-bay colonnades, East louvered penthouse/RTUs, West parapet duct crossover, "
                "and red-shingle East vestibule. Deductions: HERRICK LABORATORIES roof-edge lettering uses crude 8-bit voxel/pixel blocks "
                "(-0.20); all 10 planter shrubs are smooth green rounded pill capsules (-0.15); hay-hood misses radial brick soldier arch (-0.10)."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 1.85,
            "max": 2.0,
            "notes": (
                "LiDAR-accurate T-plan gambrel pitches (46/25 deg), 14.55 m cupola spire, 5.36 m wings, 3.88 m stepped hyphens, "
                "4.7-deg sloped EPDM Mass B1/B2 w/ gabled skylights, and 7.04 m 2-story Mass C Reverb Block. Deduction: unsealed "
                "diagonal gap at North hay-hood/gambrel roof junction leaking directly to exterior sky (probe_02, 5 sky_leaks rays) (-0.15)."
            ),
        },
        "materials_color_depth": {
            "score": 1.35,
            "max": 1.5,
            "notes": (
                "72 multi-node PBR shaders, 28/28 portable packed RGBA textures (0 host/temp paths, 0 flat 2-node, 0 TEX_WAVE wood, "
                "0 Object TexBrick), clean roof material separation. Deduction: brick_1919 mortar/albedo reads overly washed-out pale "
                "pink-salmon in direct sun (probe_01, ext_07-09) vs rich deep red-brown heritage brick in S04/S05A/S06 (-0.15)."
            ),
        },
        "whole_building_consistency": {
            "score": 0.90,
            "max": 1.0,
            "notes": (
                "Passes all fresh-open Blender 5.3.1 contract & topology gates with literal zeroes (AssetRoot identity, Z=[0.0, 14.55], "
                "0 SAT 4/6 mm, 0 non-manifold, 0 inverted shells, 0 BFS floating, 0 visible AREA lights, 0 strays). Deduction: unsealed "
                "hay-hood roof-wall sky gap + sealed blind East Vestibule (-0.10)."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 1.65,
            "max": 2.5,
            "notes": (
                "Coherent 2-story functional zoning aligned with 2026 BEP (zero basement, Lobby/Offices/Conference/ADA Restrooms, "
                "West Thermal Hall, East Hemi-Anechoic + Control + Vibration, SW Shop, SE Chiller, South Reverb Chamber, F2 Hay-Loft). "
                "Deductions: missing interior doors, frames & trim casings across nearly all rooms including BOTH doorless ADA Restrooms "
                "(-0.35); barren 32 m F1 Central Barn Corridor (Mass A2), sparse South F2 loft & sealed blind East Vestibule (-0.30); "
                "open-top freestanding F2 drywall office cubicles stopping mid-air below rafters (-0.20)."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 1.35,
            "max": 2.5,
            "notes": (
                "Strong architectural anchors (3D fiberglass anechoic wedges, stainless psychrometric chambers, open-web steel roof bar "
                "joists, walnut-and-steel staircase, suspended reverb diffusers). Deductions: blocky 2-3 box Lego mill/lathe, solid red "
                "cube chests & bare cylinder chillers in SW/SE labs (-0.35); rounded 6-face orange cube dodecahedron & flat hardwareless "
                "metal slab vault door in Reverb Chamber (-0.25); sparse bare tables w/ single cylinders/cubes, empty Control Room bench "
                "w/ 3 duplicated screens & hoistless gantry (-0.30); blocky square toilet, pilaster lacking headrail, bare sink lacking "
                "P-trap/soap/towel/trash & chunky slab office chairs (-0.25)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.25,
            "max": 2.0,
            "notes": (
                "22/22 ray-invisible AREA lights, crisp brass/bronze Herrick reception crest, clean subway tile & white CMU walls. "
                "Deductions: board-formed wall formwork plank texture (with snap-tie holes) misapplied to Reverb Chamber FLOOR (-0.20); "
                "zero ceiling lighting fixtures in SW Machine Shop & SE Chiller Lab leaving both gloomy (-0.20); oversized pixelated "
                "square-confetti terrazzo floor, blotchy conference table & exposed brick/CMU corner strip in int_03, cartoonish barn "
                "posters & wood-plank crates in int_07 (-0.35)."
            ),
        },
        "geometry_integrity_zero_errors": {
            "score": 0.80,
            "max": 1.5,
            "notes": (
                "Zero SAT 4/6 mm, zero BFS floating, zero non-manifold, zero inverted shells. Deductions: CRITICAL unsealed diagonal "
                "roof-wall gap straight to exterior sky & East Wing RTU inside F2 Hay-Loft Lounge (probe_02, int_14, 5 sky_leaks rays) "
                "(-0.45); abrupt mid-air termination of overhead red/blue pipes at Y=-482.0 through roof bar-joist web plane (int_07, "
                "west_pipe_islands) + unframed razor-edged skylight ceiling cutouts (probe_04, int_11-12) (-0.25)."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 0.95,
            "max": 1.5,
            "notes": (
                "Uncropped cut_01/cut_02 cutaways are clean and legible; reception lobby (int_01-02) and anechoic observation window "
                "(int_09) show strong visual promise. Deductions: cut_01/cut_02 expose the barren 32 m central hall, sparse lab floors, "
                "and doorless cutouts throughout (-0.35); F2 grad corridor (int_15) shows bare white open-top cubicles w/ zero doors, "
                "zero signage/trim, and desks jammed sideways across open doorways (-0.20)."
            ),
        },
    }

    ext_score = round(sum(c["score"] for c in criteria.values()), 2)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)

    findings = [
        {
            "id": "F01",
            "severity": "CRITICAL",
            "scope": "exterior+interior",
            "location": "F2 Hay-Loft North Jerkinhead Hay-Hood / Gambrel Roof Junction (X≈-611.2..-609.5, Y≈-488.5..-485.0, Z≈5.5..8.5)",
            "summary": "Wide unsealed diagonal gap straight to open exterior sky and East Wing rooftop penthouse visible from inside F2 Hay-Loft.",
            "evidence": ["review_r01/renders/probe_02_f2_hayloft_roof_gap_and_dormer.png", "revision_r01/int_14_f2_hayloft_lounge_stair.png", "review_r01/inspection_report.json (sky_leaks: 5 rays)"],
            "required_fix": "Seal the North jerkinhead hay-hood valley walls, roof sheathing, interior vaulted wood soffit, and both North/South dormer cheeks completely watertight so 0 upward/oblique rays escape to exterior sky from any F2 room.",
        },
        {
            "id": "F02",
            "severity": "HIGH",
            "scope": "exterior",
            "location": "Mass A1 North Hay-Hood Window (X=[-615.25,-612.35], Y=-484.85, Z=[5.55,6.95]), Barn North Flanking Windows (V10->V11, V14->V15), and 1919 West/East Gable & SW Windows",
            "summary": "North hay-hood window is flat rectangular with a flat grey lintel instead of a 4-column segmental-arched window crowned by a radial brick soldier arch; flanking North barn windows are single 2x2 horizontal picture windows instead of paired tall vertical windows.",
            "evidence": ["review_r01/renders/probe_01_portico_hayhood_eave_poke.png", "revision_r01/ext_02_portico_hayhood_cupola.png", "sources/S04_labmanager_modern_north_courtyard_full.jpg", "sources/S05_labmanager_courtyard_detail_crops_sheet.jpg", "sources/S09_earchives_pb581_portico_and_colonnade_closeup.jpg"],
            "required_fix": "Rebuild the North hay-hood opening as a true 4-column segmental-arched dark-bronze window with curved top rail and radial brick soldier arch course; split each flanking North barn window (V10->V11, V14->V15) into a pair of tall vertical 1-over-1 windows separated by a wide center pier inside limestone surrounds; add subtle segmental brick arch headers to the 1919 West/East 2F gable & SW V55->V56 openings.",
        },
        {
            "id": "F03",
            "severity": "HIGH",
            "scope": "exterior",
            "location": "North Portico Roof-Edge Lettering, Portico & Colonnade Planters (10 shrubs), and Heritage 1919 Brick Material",
            "summary": "HERRICK LABORATORIES standing letters are crude 8-bit voxel/pixel blocks; all 10 planter shrubs are smooth green rounded capsule lozenges; brick_1919 reads washed-out pale pink-salmon in sunlight.",
            "evidence": ["review_r01/renders/probe_01_portico_hayhood_eave_poke.png", "revision_r01/ext_02_portico_hayhood_cupola.png", "revision_r01/ext_03_ne_courtyard_colonnade_east.png", "revision_r01/ext_04_nw_courtyard_colonnade_west.png", "sources/S04", "sources/S05", "sources/S09"],
            "required_fix": "Replace pixel-block letters with clean manifold extruded sans-serif brushed-aluminum lettering; replace all 10 pill-capsule shrubs with layered organic multi-cluster evergreen hedge geometry; deepen brick_1919 base albedo and mortar value to rich weathered red-brown heritage brick matching S04/S05A/S06.",
        },
        {
            "id": "F04",
            "severity": "HIGH",
            "scope": "exterior+interior",
            "location": "East Vestibule (V24..V27) and Interior Doorways Building-Wide (ADA Restrooms, Offices, Conference, Hyphens, Labs, F2 Grad Offices)",
            "summary": "East Vestibule (V24..V27) is a sealed blind brick box with neither an exterior door nor an interior doorway into East Wing; nearly every interior doorway—including BOTH ADA Restrooms—is a bare doorless drywall cutout lacking door leaves, casings, and hardware.",
            "evidence": ["review_r01/renders/probe_03_f1_central_corridor_and_restroom_nodoor.png", "revision_r01/int_05b_f1_ada_vanity.png", "revision_r01/int_04_f1_west_faculty_office.png", "revision_r01/int_15_f2_hayloft_grad_offices.png", "revision_r01/ext_09_east_vestibule_rtus.png", "review_r01/inspection_report.json (east_vestibule_rays)"],
            "required_fix": "Add an exterior entrance door + interior connecting doorway to East Vestibule (V24..V27), and install proper framed wood/hollow-metal doors (hinged ajar 20-35 deg or closed w/ lever hardware, casings & thresholds) on both ADA Restrooms, all offices, conference room, hyphens, lab entrances, and all 11 F2 graduate offices.",
        },
        {
            "id": "F05",
            "severity": "HIGH",
            "scope": "interior",
            "location": "F1 Central Barn Corridor (Mass A2, Y=[-524.5,-492.5]) and F2 Hay-Loft Graduate Offices (Mass A1/A2)",
            "summary": "The 32 m F1 Central Barn Stem is a cavernous empty terrazzo hall; F2 graduate office partitions stop abruptly mid-air as open-top cubicles below the rafters with sparse South rooms and desks jammed sideways across doorways.",
            "evidence": ["review_r01/renders/probe_03_f1_central_corridor_and_restroom_nodoor.png", "review_r01/renders/probe_02_f2_hayloft_roof_gap_and_dormer.png", "revision_r01/cut_01_floor1_complex.png", "revision_r01/cut_02_floor2_hayloft.png", "revision_r01/int_14_f2_hayloft_lounge_stair.png", "revision_r01/int_15_f2_hayloft_grad_offices.png"],
            "required_fix": "Furnish and articulate the F1 Central Barn Corridor per interior_layout.md (glass-front display vitrines, engineering heritage wall boards, instrument cabinets, staging benches, corridor seating, room plaques); enclose/cap F2 graduate office partitions cleanly with ceilings or full-height sloped gable closures, add room numbers/shelving/chairs/lamps, orient desks clear of doorways, and fully furnish the South F2 loft offices.",
        },
        {
            "id": "F06",
            "severity": "HIGH",
            "scope": "interior",
            "location": "SW Skylit Machine Shop (Mass B1) & SE Skylit Chiller Lab (Mass B2)",
            "summary": "Machine shop mill/lathe are primitive 2-3 box Lego prisms and tool chests are solid red cubes; SE chillers are bare blue cylinders; both rooms have zero ceiling light fixtures and razor-thin unframed black skylight ceiling cutouts.",
            "evidence": ["review_r01/renders/probe_04_sw_machine_shop_blocky_equipment.png", "revision_r01/int_11_f1_sw_skylit_machine_shop.png", "revision_r01/int_12_f1_se_skylit_chiller_lab.png"],
            "required_fix": "Rebuild SW mill & lathe with recognizable machine-tool subassemblies (chuck, ways, tailstock, knee/T-slot table, vise, spindle head, handwheels), multi-drawer rolling red tool chests, drill press & shop workbenches; upgrade SE chillers with compressors, flanged valves, gauges, pump skids, control cabinets & calibration benches; install overhead linear LED shop lights in both rooms and frame both skylight wells with finished drywall/trim light shafts.",
        },
        {
            "id": "F07",
            "severity": "HIGH",
            "scope": "interior",
            "location": "South High-Bay Reverberation Chamber (Mass C, X=[-625.5,-611.6], Y=[-535.8,-525.2])",
            "summary": "Board-formed wall formwork plank texture (with snap-tie holes) is wrongly applied to the floor; dodecahedron sound source is a rounded 6-face orange cube; acoustic vault door is a flat featureless silver slab lacking frame, strap hinges, and cam-latches.",
            "evidence": ["review_r01/renders/probe_06_south_reverb_floor_and_vault_door.png", "revision_r01/int_13_f1_south_reverb_chamber.png", "sources/S13_interior_glazing_and_reverberation_context.jpg"],
            "required_fix": "Assign a smooth sealed troweled concrete slab material to the Reverberation Chamber floor (keeping board-formed concrete on walls/ceiling); rebuild the vault door per S13B with heavy steel frame, 3 bolted strap hinges, compression cam-latch levers & acoustic seal; replace the orange cube with a true 12-face dodecahedron speaker with recessed circular drivers on a 3-leg tripod.",
        },
        {
            "id": "F08",
            "severity": "HIGH",
            "scope": "interior",
            "location": "West Wing Thermal/Receiving Lab (Mass D_W, pipe_red/pipe_blue Y=-482.0) & East Wing Anechoic/Control/Vibration Labs (Mass D_E)",
            "summary": "Overhead red/blue pipes in West Wing terminate abruptly in mid-air at Y=-482.0 while passing through open-web steel bar joists; research labs are overly sparse with bare cylinder/cube props, duplicated control-room screens lacking keyboards/instruments/chairs, bare L-stick mic stands, walnut-plank crates, and a hoistless yellow gantry.",
            "evidence": ["review_r01/renders/probe_05_west_lab_pipe_midair_and_joists.png", "revision_r01/int_07_f1_west_calorimeter_gantry.png", "revision_r01/int_08_f1_east_anechoic_wedge_chamber.png", "revision_r01/int_09_f1_east_control_room_window.png", "revision_r01/int_10_f1_east_vibration_lab.png", "review_r01/inspection_report.json (west_pipe_islands)"],
            "required_fix": "Route West Wing red/blue headers cleanly below the steel bar-joist bottom chords with hangers and terminate them into equipment/mechanical wall drops (never in mid-air); populate Anechoic Control Room with 3 distinct analyzer displays, keyboards, mice, audio interfaces, rack gear, headphones & operator chairs; detail anechoic mic capsules/tripods & test rig, gantry hoist/trolley/chain & cardboard/slat crates, and Vibration/Calorimeter test rigs with real instruments.",
        },
        {
            "id": "F09",
            "severity": "MEDIUM",
            "scope": "interior",
            "location": "F1 Men's & Women's ADA Restrooms (Mass A2 East Flank)",
            "summary": "Left stall pilaster lacks an overhead headrail tying it to the stall partition; toilet is overly blocky lacking bowl contour/flushometer/TP holder; vanity has a straight vertical floor drain instead of wall P-trap and lacks soap, paper towel/hand dryer, and waste bin.",
            "evidence": ["revision_r01/int_05_f1_ada_restroom.png", "revision_r01/int_05b_f1_ada_vanity.png"],
            "required_fix": "Add overhead anodized stall headrail bridging left pilaster to partition; upgrade toilet to contoured bowl w/ rim, flushometer valve & TP dispenser; replace straight floor drain with wall-entering chrome P-trap and add soap dispenser, paper towel dispenser/hand dryer & trash receptacle.",
        },
        {
            "id": "F10",
            "severity": "MEDIUM",
            "scope": "interior",
            "location": "F1 Lobby, Conference Room (int_03), West Faculty Office (int_04) & F2 Lounge Seating",
            "summary": "Terrazzo floor uses oversized pixelated square confetti tiles; conference table has blotchy speckled walnut shader and an exposed raw brick/CMU corner strip; office/conference chairs are flat slabs on thick hockey-puck bases; 1919 barn wall art is overly cartoonish and office desks lack keyboards/mice/lamps.",
            "evidence": ["revision_r01/int_01_f1_lobby_crest_desk.png", "revision_r01/int_02_f1_lobby_lounge_stair.png", "revision_r01/int_03_f1_conference_room.png", "revision_r01/int_04_f1_west_faculty_office.png", "review_r01/renders/probe_03_f1_central_corridor_and_restroom_nodoor.png"],
            "required_fix": "Refine terrazzo aggregate scale into fine natural chips; replace blotchy conference table wood shader and finish the exposed corner wall strip cleanly in int_03; upgrade flat slab chairs to contoured ergonomic seating with armrests & 5-star bases; replace cartoonish 1919 barn art with crisp archival-toned heritage plates and add keyboards, mice, desk lamps & binders/books on office desks.",
        },
    ]

    gates = {
        "fresh_open_blender_5_3_1": True,
        "sha256_verified": True,
        "scene_collection_root_contract": bool(rep["collection_ok"] and rep["root_ok"]),
        "world_bounds_z_ge_0": bool(rep["z_ge_0_ok"]),
        "zero_stray_objects_cameras_fonts": (
            len(rep["stray_cameras"]) == 0
            and len(rep["stray_curves_fonts"]) == 0
            and len(rep["unparented_objects"]) == 0
        ),
        "zero_visible_area_lights": len(rep["visible_area_lights"]) == 0,
        "portable_packed_rgba_textures": (
            len(rep["unpacked_images"]) == 0 and len(rep["bad_image_paths"]) == 0
        ),
        "shader_hygiene_pass": (
            len(rep["flat_2node_mats"]) == 0
            and len(rep["tex_wave_wood"]) == 0
            and len(rep["obj_tex_brick"]) == 0
        ),
        "zero_non_manifold_and_inverted_shells": (
            rep["non_manifold_edges"] == 0 and rep["inverted_shells_count"] == 0
        ),
        "zero_coplanar_sat_4mm_6mm": (
            rep["sat_aabb_2d_4mm_count"] == 0 and rep["sat_aabb_2d_6mm_count"] == 0
        ),
        "zero_bfs_floating_18mm": rep["bfs_floating_count"] == 0,
        "zero_direct_sky_leaks": len(rep["sky_leaks"]) == 0,
        "strict_10_0_exterior_and_interior": False,
    }

    accepted = bool(
        ext_score == 10.0
        and int_score == 10.0
        and overall_score == 10.0
        and all(gates.values())
        and len(findings) == 0
    )

    result = {
        "building_id": rep["asset_id"],
        "rank": 146,
        "building_name": "Herrick Laboratories / Herrick Acoustics (HERL)",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": "modular/buildings/massing_herrick_laboratories_2138103.blend",
        "asset_sha256": rep["asset_sha256"],
        "reviewer": "verifier-2 (Independent Gemini Reviewer)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "primary_sources_reviewed": [
                "S01_ortho_2023_igio_annotated_fid246.jpg",
                "S02_ortho_multiyear_2005_2013_2018_2023.jpg",
                "S03_lidar_2018_3dep_dsm_and_sections.jpg",
                "S04_labmanager_modern_north_courtyard_full.jpg",
                "S05_labmanager_courtyard_detail_crops_sheet.jpg",
                "S06_ecn_cam92_2026_mjis_to_herl_south_se.jpg",
                "S07_earchives_pb582_1978_nw_elevated_aerial.jpg",
                "S08_earchives_pb577_north_street_elevation.jpg",
                "S09_earchives_pb581_portico_and_colonnade_closeup.jpg",
                "S10_earchives_pb578_579_580_courtyard_views.jpg",
                "S11_earchives_1919_1942_original_horse_barn.jpg",
                "S12_purdue_herrick_history_and_2012_context.jpg",
                "S13_interior_glazing_and_reverberation_context.jpg",
                "S14_baseline_r2_renders_vs_evidence_audit.jpg",
            ],
            "forensic_report": "audit/massing_herrick_laboratories_2138103/second_pass/review_r01/inspection_report.json",
            "forensic_metrics": {
                "blender_version": rep["blender_version"],
                "mesh_count": rep["mesh_count"],
                "light_count": rep["light_count"],
                "total_polys": rep["total_polys"],
                "material_count": rep["material_count"],
                "image_count": rep["image_count"],
                "bounds_world": rep["bounds_world"],
                "sat_aabb_2d_4mm_count": rep["sat_aabb_2d_4mm_count"],
                "sat_aabb_2d_6mm_count": rep["sat_aabb_2d_6mm_count"],
                "non_manifold_edges": rep["non_manifold_edges"],
                "inverted_shells_count": rep["inverted_shells_count"],
                "bfs_floating_count": rep["bfs_floating_count"],
                "sky_leaks": rep["sky_leaks"],
                "east_vestibule_rays": rep["east_vestibule_rays"],
                "west_pipe_islands": rep["west_pipe_islands"],
            },
        },
        "reviewed_views": {
            "builder_revision_r01": [
                "ext_01_north_courtyard_hero.png",
                "ext_02_portico_hayhood_cupola.png",
                "ext_03_ne_courtyard_colonnade_east.png",
                "ext_04_nw_courtyard_colonnade_west.png",
                "ext_05_nw_elevated_aerial.png",
                "ext_06_west_elevation_10bays.png",
                "ext_07_sw_south_reverb_skylight.png",
                "ext_08_se_south_plaque_reverb.png",
                "ext_09_east_vestibule_rtus.png",
                "ext_10_top_down_roof_plan.png",
                "cut_01_floor1_complex.png",
                "cut_02_floor2_hayloft.png",
                "int_01_f1_lobby_crest_desk.png",
                "int_02_f1_lobby_lounge_stair.png",
                "int_03_f1_conference_room.png",
                "int_04_f1_west_faculty_office.png",
                "int_05_f1_ada_restroom.png",
                "int_05b_f1_ada_vanity.png",
                "int_06_f1_west_psychrometric_lab.png",
                "int_07_f1_west_calorimeter_gantry.png",
                "int_08_f1_east_anechoic_wedge_chamber.png",
                "int_09_f1_east_control_room_window.png",
                "int_10_f1_east_vibration_lab.png",
                "int_11_f1_sw_skylit_machine_shop.png",
                "int_12_f1_se_skylit_chiller_lab.png",
                "int_13_f1_south_reverb_chamber.png",
                "int_14_f2_hayloft_lounge_stair.png",
                "int_15_f2_hayloft_grad_offices.png",
            ],
            "independent_review_r01_probes": [
                "renders/probe_01_portico_hayhood_eave_poke.png",
                "renders/probe_02_f2_hayloft_roof_gap_and_dormer.png",
                "renders/probe_03_f1_central_corridor_and_restroom_nodoor.png",
                "renders/probe_04_sw_machine_shop_blocky_equipment.png",
                "renders/probe_05_west_lab_pipe_midair_and_joists.png",
                "renders/probe_06_south_reverb_floor_and_vault_door.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "East Vestibule (V24..V27) exact exterior door leaf style is partially tree-occluded in public ortho imagery; a standard Purdue 1957 dark-bronze service door with glazing lite on the East or North face plus an interior corridor connection to the East Wing Vibration Lab is appropriate.",
            "Interior room layouts inside F1 Central Barn Stem (Mass A2) and F2 Graduate Offices are reconstructed from the 2026 BEP room inventory and Purdue e-Archives pbuildings:575/576 since full modern architectural floorplans are restricted; plausible research lab/office furnishing and proper doors/ceilings are expected.",
        ],
        "gates": gates,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"RESULT_WRITTEN: {RESULT_PATH} (ext={ext_score}, int={int_score}, overall={overall_score}, accepted={accepted})")


if __name__ == "__main__":
    build_result()
