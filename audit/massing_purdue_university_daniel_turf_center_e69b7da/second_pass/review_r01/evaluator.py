import datetime
import json
import os

ASSET_ID = "massing_purdue_university_daniel_turf_center_e69b7da"
OUT_DIR = f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/review_r01"
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(OUT_DIR, "result.json")


def main():
    with open(REPORT_PATH, "r") as f:
        rep = json.load(f)

    ext_criteria = {
        "windows_and_openings": {"score": 2.8, "max": 3.0, "notes": "Clear glazing, South entry/sidelight, West 3.8x3.0m overhead door with 4 lites, and North overlook windows match S01/aerials; -0.2 for blank unlouvered solid-grey West & East gable attic vent boxes."},
        "signature_architecture": {"score": 2.2, "max": 2.5, "notes": "Centered South gabled porch, bronze plaque, ribbed putty-beige steel siding, and East sheltered alcove match S01 well; -0.3 for low-poly triangulated blob boxwood hedges, flat gable vents, and minor porch ridge/post-shoe finish."},
        "proportions_roof_silhouette": {"score": 1.9, "max": 2.0, "notes": "Accurate 45.4x18.6m footprint, 4:12 cream ribbed metal roof, deep 0.55m eave overhang & ridge/downspouts; -0.1 for 3 mirrored-UV faces on metal_roof."},
        "materials_color_depth": {"score": 1.3, "max": 1.5, "notes": "72 multi-node PBR materials (0 flat 2-node, 0 TEX_WAVE, 0 Object-TexBrick) and crisp siding/roof ribs; -0.2 for pale/flat exterior concrete/mulch contrast and minimal porch door hardware."},
        "whole_building_consistency": {"score": 0.9, "max": 1.0, "notes": "Clean 360-degree envelope with 0 SAT, 0 BFS floating, and 0 sky leaks; -0.1 for close-up exterior detail gaps on gable vents and foundation shrubs."},
    }
    int_criteria = {
        "architectural_layout_circulation": {"score": 1.8, "max": 2.0, "notes": "Well-zoned 9-room single-story layout with ACT ceilings, oak window casings, and vaulted high-bay steel trusses; -0.2 for wide open restroom doors exposing interior from corridor (int_02), Classroom West double-door meeting gap (r01_v_int_03), and missing tile wainscot cap at Z=1.42m."},
        "furnishings_fixtures_equipment_realism": {"score": 0.8, "max": 2.0, "notes": "Severe Blender 5.3 concave ziggurat bevel bug on Lobby club armchairs (r01_v_int_06) & stepped chair slabs; Minecraft-blocky riding mowers + 6-bar stripe pegboard (r01_v_int_04); literal square-box ADA toilet, sharp box sink & colliding plain cube dispensers (r01_v_int_07); faceted 12-sided lab stools, bare oven cube & empty fume hood (r01_v_int_05)."},
        "materials_lighting_trim_signage": {"score": 1.4, "max": 2.0, "notes": "Good Cycles lighting (33/33 ray-invisible AREA lights) and crisp screens; -0.6 for Lobby framed field-map title cropped by frame ('ILLIAM H. DANIEL TURFGRASS CENTE' in r01_v_int_01), plain stacked-block USGA vitrine, repetitive striped bookcases, and extensive bare drywall expanses."},
        "zero_clipping_floating_errors": {"score": 1.7, "max": 2.0, "notes": "All automated topology/SAT/BFS/sky-leak gates pass (0 NM, 0 INV, 0 SAT 4/6mm, 0 BFS 18/25mm, 0 sky leaks); -0.3 for visually corner-colliding paper-towel & soap dispenser cubes in Men's ADA Restroom (r01_v_int_07) and 3 mirrored-UV faces on metal_roof."},
        "cutaway_room_by_room_polish": {"score": 1.2, "max": 2.0, "notes": "Strong plan clarity in cut_01, but close-up room polish falls far short of 10.0/10.0 across Lobby, ADA Restrooms, Mower Shop, Diagnostic Lab, Classroom, and Offices."},
    }

    exterior_score = round(sum(v["score"] for v in ext_criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in int_criteria.values()), 2)
    overall_score = round(0.5 * (exterior_score + interior_score), 2)

    findings = [
        {
            "id": "R01-F01",
            "scope": "exterior",
            "severity": "major",
            "location": "West & East gable attic vents (X=-1408.5 & -1364.9, Z~4.9m), South porch boxwood hedges (Y~1610.6), metal_roof UVs",
            "issue": "West and East gable-end attic vents are solid flat-grey blank rectangles inside white frames with zero horizontal louver slats/recessed depth (r01_v_ext_02); South porch boxwood hedges are low-poly triangulated single blobs with stark polygonal shading facets (r01_v_ext_01); metal_roof has 3 faces with mirrored/negative UV winding; South porch posts lack base plinth shoes and front entry door hardware lacks visible contrast.",
            "required_fix": "Model angled horizontal louver blades inside recessed dark backing for both West and East gable vents; rebuild foundation hedges as organic multi-lobed smooth/subdivided foliage clusters over darker textured mulch; flip/normalize UV winding on the 3 metal_roof faces so mirrored_uv_faces=0; add clean post base trim shoes and bronze/chrome lever pull hardware on the South entry door."
        },
        {
            "id": "R01-F02",
            "scope": "interior",
            "severity": "critical",
            "location": "Reception Lobby green club armchairs (X=-1388.4, Y=1614.0), Classroom/Conference/Office seating",
            "issue": "Classic Blender 5.3 concave/stepped ziggurat bevel bug (bmesh.ops.bevel without profile=0.5): both Lobby green club armchairs exhibit severe jagged staircase/ziggurat cutouts along arms, backrest, and seat base (r01_v_int_06_lobby_ziggurat_chair.png) and rest on solid brown wooden boxes instead of tapered legs; Classroom, Conference, and Office chairs also exhibit stepped/notched thin slab edges (r01_v_int_03, int_03-int_07).",
            "required_fix": "Explicitly pass profile=0.5 (convex rounded bevel) with >=3 segments to every bmesh.ops.bevel call across all upholstered furniture and seating; rebuild Lobby club armchairs with plush convex-rounded cushions, rolled/tapered armrests, and 4 tapered walnut legs; upgrade Classroom, Conference, and Office chair seats/backs to smooth contoured convex profiles."
        },
        {
            "id": "R01-F03",
            "scope": "interior",
            "severity": "critical",
            "location": "West High-Bay Equipment & Mower Shop (X=-1408.1..-1397.5, Y=1612.2..1626.8)",
            "issue": "Both riding turfgrass mowers read as crude Minecraft-style flat boxes with unrounded cube hoods/fenders, an oversized flat rectangular ROPS frame, visibly faceted 12-sided polygon tires, and a solid flat pancake disc on a slanted stick for a steering wheel; the North wall pegboard is merely 6 plain vertical white bars on a dark rectangle (r01_v_int_04_mower_shop_mowers.png, int_11, int_12).",
            "required_fix": "Resculpt both riding mowers with beveled/sloped cowlings and fenders (profile=0.5), contoured bolstered operator seats, smooth 24-32-segment turf tires with lug rims/hubs, spoked steering wheel with toroidal rim, tubular arched ROPS, and articulated multi-blade cutting deck with side discharge chute and rollers; populate the pegboard with recognizable tool silhouettes (wrenches, screwdrivers, shears, grease gun, coiled hose, turf cup-cutter) and add benchtop tools/vise detail."
        },
        {
            "id": "R01-F04",
            "scope": "interior",
            "severity": "critical",
            "location": "Men's & Women's Commercial ADA Restrooms (X=-1397.4..-1392.2, Y=1612.1..1617.6)",
            "issue": "ADA toilets are literal 2-box rectangular blocks (0.26x0.26m cube pedestal + 0.38x0.54x0.08m sharp rectangular slab seat/bowl, confirmed in forensic bounds & int_08); vanity sinks are sharp 5-slab rectangular boxes; paper-towel and soap dispensers visually collide at their corners as plain unfeatured grey cubes (r01_v_int_07_ada_restroom_closeup.png); subway tile wainscot ends abruptly at Z=1.42m with no bullnose cap; wide-open restroom doors expose interior directly from the central corridor (int_02).",
            "required_fix": "Replace toilets with smooth 24-segment contoured commercial porcelain bowls, rounded torus seats/lids, and chrome Sloan flushometer valves + supply pipes; refine sinks with contoured recessed basins, gooseneck faucets, and wall-entering P-traps; separate paper-towel and soap dispensers cleanly with dispensing slots, pump nozzles, and beveled housings; add a continuous white porcelain/stone bullnose wainscot cap at Z=1.42m around all tiled walls; set restroom entry doors closed or modestly ajar (~15-20 deg) with tactile ADA plaques."
        },
        {
            "id": "R01-F05",
            "scope": "interior",
            "severity": "major",
            "location": "Turfgrass Diagnostic & Soil Pathology Lab (X=-1397.5..-1389.0, Y=1619.4..1626.8)",
            "issue": "Rolling lab stools have visibly faceted 12-sided octagonal cushions (r01_v_int_05_diag_lab_stools_oven.png); the soil-drying oven is a bare white cube with a flat grey rectangle (no handle, control panel, or digital readout); the chemical fume hood lacks a sash pull handle, airflow gauge, utility controls, and interior glassware; binocular microscopes are overly blocky.",
            "required_fix": "Increase lab stool cushion radial segments to 24-32 with convex beveled edges (profile=0.5); detail the drying oven with recessed stainless door trim, latch handle, digital temperature display, and rotary dials; add fume hood sash handle, airflow pressure gauge, deck valves, and interior Erlenmeyer flasks/beakers/soil trays; refine microscope arms, eyepieces, nosepiece objectives, and stage clips."
        },
        {
            "id": "R01-F06",
            "scope": "interior",
            "severity": "major",
            "location": "Lobby framed map & USGA vitrine (X=-1386.4, Y=1617.6), Offices, Classroom West double doors (X=-1377.5)",
            "issue": "Lobby framed field-map texture (danl_plot_map) header text is clipped on BOTH left and right edges by the walnut frame, reading 'ILLIAM H. DANIEL TURFGRASS CENTE' (missing 'W' and 'R' in r01_v_int_01_lobby_chair_vitrine.png); USGA display vitrine holds only plain flat stacked rectangular blocks; office bookcases repeat uniform identical 2-color striped blocks while walls remain bare cream expanses (r01_v_int_02, r01_v_int_06); Classroom West double doors show a wide center vertical gap with visible corridor bleed (r01_v_int_03).",
            "required_fix": "Add safe horizontal margins inside danl_plot_map so 'WILLIAM H. DANIEL TURFGRASS CENTER' sits cleanly centered inside the frame; upgrade USGA vitrine interior with textured pea-gravel/sand/root-zone cylinders, fine turfgrass canopy, labeled strata plaques, and seed specimen jars; randomize bookcase book heights/depths/palette and add framed turf/research wall art, wall switches/thermostats, coffee-table magazines, and office desk accessories; tighten Classroom West double-door meeting stile/astragal clearance."
        },
    ]

    gates = {
        "scene_collection_root_exact": rep["scene_ok"] and rep["collection_ok"] and rep["root_exists"] and len(rep["unparented_strays"]) == 0,
        "portable_packed_images_zero_missing": len(rep["image_issues"]) == 0 and rep["image_count"] == 22,
        "multi_node_pbr_materials": len(rep["flat_2node_materials"]) == 0 and len(rep["wave_wood_materials"]) == 0 and len(rep["obj_brick_materials"]) == 0,
        "ray_invisible_area_lights": len(rep["visible_area_lights"]) == 0,
        "zero_non_manifold_edges": rep["non_manifold_edges"] == 0,
        "zero_inverted_closed_shells": rep["inverted_closed_shells"] == 0,
        "zero_smooth_gt65_edges": rep["smooth_gt65_edges"] == 0,
        "zero_mirrored_uvs": len(rep["mirrored_uv_faces_by_mat"]) == 0,
        "zero_sat_4mm_and_6mm": rep["sat_4mm_count"] == 0 and rep["sat_6mm_count"] == 0,
        "zero_bfs_floating_18mm_and_25mm": rep["floating_18mm_count"] == 0 and rep["floating_25mm_count"] == 0,
        "zero_sky_leaks": rep["sky_leak_count"] == 0,
        "visual_10_of_10_exterior": False,
        "visual_10_of_10_interior": False,
    }

    result = {
        "building_id": ASSET_ID,
        "building_name": "R222 William H. Daniel Turfgrass Research & Diagnostic Center (DANL)",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": rep["blend_path"],
        "asset_sha256": rep["sha256"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "criteria": ext_criteria,
        "interior_criteria": int_criteria,
        "evidence": {
            "forensic_report": REPORT_PATH,
            "file_size_bytes": rep["file_size_bytes"],
            "total_verts": rep["total_verts"],
            "total_polys": rep["total_polys"],
            "component_count": rep["component_count"],
            "material_count": rep["material_count"],
            "image_count": rep["image_count"],
            "light_count": rep["light_count"],
            "mirrored_uv_faces_by_mat": rep["mirrored_uv_faces_by_mat"],
            "sat_4mm_count": rep["sat_4mm_count"],
            "sat_6mm_count": rep["sat_6mm_count"],
            "floating_18mm_count": rep["floating_18mm_count"],
            "floating_25mm_count": rep["floating_25mm_count"],
            "sky_leak_count": rep["sky_leak_count"],
        },
        "reviewed_views": [
            "sources/daniel_center_exterior_2011_janddturf.jpg",
            "sources/esri_world_imagery_daniel_center.jpg",
            "sources/gis_fid208_aerial_overlay.png",
            "sources/purdue_expansion_concept.png",
            "revision_r01/ext_01_south_s01_hero.png",
            "revision_r01/ext_02_south_porch_sign_closeup.png",
            "revision_r01/ext_03_southwest_shop_overhead.png",
            "revision_r01/ext_04_west_elevation.png",
            "revision_r01/ext_05_northwest_turf_overlook.png",
            "revision_r01/ext_06_northeast_east_alcove.png",
            "revision_r01/ext_07_southeast_classroom_wing.png",
            "revision_r01/ext_08_aerial_iso_ne.png",
            "revision_r01/int_01_lobby_reception_vitrine.png",
            "revision_r01/int_02_corridor_east_vista.png",
            "revision_r01/int_03_classroom_wide_south.png",
            "revision_r01/int_04_classroom_wide_north.png",
            "revision_r01/int_05_conference_room.png",
            "revision_r01/int_06_office_manager.png",
            "revision_r01/int_07_office_extension.png",
            "revision_r01/int_08_ada_restroom_men.png",
            "revision_r01/int_09_diagnostic_lab_wide.png",
            "revision_r01/int_10_diagnostic_lab_sink_microscope.png",
            "revision_r01/int_11_mower_shop_wide.png",
            "revision_r01/int_12_mower_shop_bench_racks.png",
            "revision_r01/cut_01_floor1_plan.png",
            "review_r01/renders/r01_v_ext_01_south_porch_hedges.png",
            "review_r01/renders/r01_v_ext_02_west_gable_louver.png",
            "review_r01/renders/r01_v_int_01_lobby_chair_vitrine.png",
            "review_r01/renders/r01_v_int_02_restroom_toilet_sink.png",
            "review_r01/renders/r01_v_int_03_classroom_chairs_doors.png",
            "review_r01/renders/r01_v_int_04_mower_shop_mowers.png",
            "review_r01/renders/r01_v_int_05_diag_lab_stools_oven.png",
            "review_r01/renders/r01_v_int_06_lobby_ziggurat_chair.png",
            "review_r01/renders/r01_v_int_07_ada_restroom_closeup.png",
        ],
        "findings": findings,
        "uncertainties": [
            "No published interior floorplan CAD exists for DANL (1340 Cherry Ln); interior room zoning is grounded in Purdue HLA/MRTF public program descriptions and exterior window/door rhythm."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "accepted": False,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"[EVALUATOR DONE] ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={result['accepted']}")


if __name__ == "__main__":
    main()
