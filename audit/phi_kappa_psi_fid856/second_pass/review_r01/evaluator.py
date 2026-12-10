#!/usr/bin/env python3
"""
Independent Second-Pass Evaluation Script — R218 Phi Kappa Psi / Indiana Delta
Asset:   modular/buildings/phi_kappa_psi_fid856.blend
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
            "score": 2.70,
            "max": 3.0,
            "notes": (
                "180-deg Tower Drive orientation fix, twin 6-lite white French doors + sidelights + transom, smooth 2F oval window, "
                "paired 1F windows, 6-over-6 2F/3F windows w/ cast-stone sills & header blocks, SE cantilevered transoms, SW sun-porch "
                "glazing & SE service awning are strong. Deductions: over-door ΦΚΨ letters crowd top doorframe trim, and corner-jammed "
                "2F/3F windows create interior/exterior alignment artefacts (-0.30)."
            ),
        },
        "signature_architecture": {
            "score": 1.90,
            "max": 2.5,
            "notes": (
                "Stepped 4-column classical NW portico, solid paneled balcony parapet, raised 1307 & pediment ΦΚΨ relief, SE cantilevered "
                "white stucco bay on 3 corbel brackets, nested double rear gable, tall white chimney stack & curved SW sun-porch brackets "
                "match photo_1-photo_8 well. Deductions: oversized 2.4 m tall wire prison-grid SE rear fence instead of ~1.1 m black "
                "wrought-iron picket railing on curb (-0.25); sharp flat-faceted low-poly crystal shrubs & conifers causing 4 exterior SAT "
                "overlaps (-0.20); bare 2-pin tube handrails w/ unguarded CMU cheek walls on front entry steps & solid black cup portico lantern (-0.15)."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 1.90,
            "max": 2.0,
            "notes": (
                "Exact 12-vertex FID 856 footprint, 180-deg corrected orientation, 4-level massing, crisp charcoal hipped roof matching "
                "esri_aerial_1307_tower.jpg, and strict Z >= 0.000. Minor deduction for overly tall bare CMU front terrace stair projection (-0.10)."
            ),
        },
        "materials_color_depth": {
            "score": 1.00,
            "max": 1.5,
            "notes": (
                "Clean 4-level material hierarchy (CMU, UV red-brown brick, cream 3F stucco, charcoal shingles) and 0 flat 2-node / "
                "TEX_WAVE / Obj-TexBrick shaders. Deductions: pale washed-out sunlit brick/stucco contrast & flat-faceted crystal foliage "
                "(-0.25), plus 4 exterior coplanar SAT overlaps (1.25-4.40 mm, up to 114.3 cm2) (-0.25)."
            ),
        },
        "whole_building_consistency": {
            "score": 0.70,
            "max": 1.0,
            "notes": (
                "Preserved AssetRoot identity & placement_origin_xy_m, 0 massing/FONT/CURVE/stray datablocks, 0 visible AREA lights, "
                "3/3 portable packed RGBA, 0/5,351 exact BVH BFS floating, 0 non-manifold/inverted/sky-leaks/mirrored-UVs. Deducted for "
                "4 SAT overlaps at 4 mm and 8 at 6 mm (-0.30)."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 1.75,
            "max": 2.5,
            "notes": (
                "Coherent 4-level walkable program grounded in photo_5 & photo_6 (Foyer w/ upright floor crest mosaic & L-staircase, "
                "Formal Lounge w/ 12-segment segmental archway + twin narrow cutouts, Study/Office/ADA Bath, LL Dining/Kitchen/Rec/Sun-Porch, "
                "2F/3F suites & baths). Deductions: barren empty white tile 1F Rear SE Hall (-0.25); floating stub stair wall handrail on "
                "1F & 2F, unenclosed stair underside, and corner-jammed windows (-0.30); open doorless toilet stalls exposed to 3F corridor (-0.20)."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 0.85,
            "max": 2.5,
            "notes": (
                "Strong crest mosaic, lounge archway, composites & chapter banner. Heavy deductions: LL Commercial Kitchen built from "
                "solid blank silver metal coffin/cube blocks w/ zero doors/handles/knobs/grates/shelves/sink (probe_03) (-0.55); every chair "
                "across all 4 floors built as 2 flat right-angle cardboard L-slabs on 4 sticks, blocky sofa, Lego-block beds w/ brick "
                "pillows & bare green slab billiard table lacking pockets/balls/cues/pendant (-0.55); doorless toilet stalls lacking "
                "flushometers/TP/grab bars, solid closed concrete cube waste bin, unframed blurry mirrors & crystal-ball indoor ficus (-0.55)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.15,
            "max": 2.0,
            "notes": (
                "26/26 invisible AREA lights, crisp 2x RGBA crest mosaic, composites & chapter banner (0 mirrored UVs). Heavy deductions: "
                "entire exterior red brick wall & raw brick/CMU window cavity exposed inside 2F Communal Bathroom (probe_04), exposed red "
                "brick corner strip in 1F Formal Lounge (probe_02) & exposed dark CMU strip in LL Kitchen (probe_03) (-0.45); zero subway "
                "tile wet-walls in any bathroom, missing baseboards & crown molding across 2F/3F galleries/corridors/bedrooms/LL dining/rec, "
                "missing LL Dining wood wainscoting, and flat salmon-pink untextured Lounge rug (-0.40)."
            ),
        },
        "geometry_integrity_zero_errors": {
            "score": 0.95,
            "max": 1.5,
            "notes": (
                "0/5,351 exact BVH BFS floating, 0 non-manifold, 0 smooth >65 deg, 0 inverted shells, 0 sky leaks. Deductions: 4 ugly "
                "black hairline rectangular cutout slits framing the 2F Oval Window wall patch (probe_05, int_08), vertical recessed slot "
                "seam in 1F Formal Lounge (int_02) & hairline gap above 2F bedroom window (int_09) (-0.35); 4 interior SAT overlaps "
                "(1.94-6.00 mm on indoor foliage & stair carpet-vs-oak) (-0.20)."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 0.80,
            "max": 1.5,
            "notes": (
                "1F cutaway and Entry Foyer crest mosaic read well, but sparse Lego-furnished 2F/3F bedrooms, barren 1F Rear SE Hall, "
                "bare beige LL Dining Hall, and unfinished unrendered LL Commercial Kitchen & 2F Communal Bathroom heavily reduce polish (-0.70)."
            ),
        },
    }

    ext_score = round(sum(c["score"] for c in criteria.values()), 2)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "severity": "CRITICAL",
            "scope": "interior",
            "location": "2F Communal Men's Bathroom South Wall (probe_04), 1F Formal Lounge SE Corner (probe_02), and LL Commercial Kitchen East Wall (probe_03)",
            "summary": "Raw unfinished exterior red brick wall and deep raw brick/CMU window cavity are exposed across the entire South wall of the 2F Communal Bathroom; raw exterior red brick corner strip is exposed in the 1F Formal Lounge; raw dark CMU strip is exposed inside the LL Commercial Kitchen.",
            "evidence": [
                "review_r01/renders/probe_04_2f_bathroom_stalls_showers.png",
                "review_r01/renders/probe_02_1f_lounge_sofa_chairs_seam.png",
                "review_r01/renders/probe_03_ll_commercial_kitchen.png"
            ],
            "required_fix": "Line the entire 2F & 3F Communal Bathroom exterior walls and window reveals cleanly with painted drywall + glossy subway tile wainscot (0 exposed exterior brick/CMU anywhere indoors), seal the 1F Formal Lounge SE corner brick strip behind continuous drywall & baseboard, and wrap the LL Commercial Kitchen walls with clean sanitary tile/FRP/drywall.",
        },
        {
            "id": "R01-F02",
            "severity": "CRITICAL",
            "scope": "interior",
            "location": "LL Commercial Kitchen (U=+2.2..+12.5, V=-5.4..+1.2; probe_03)",
            "summary": "Commercial Kitchen is built from solid closed featureless silver metal cubes/coffin blocks (prep island, twin blank cube fridges, blank cube range) with zero legs, shelves, cabinet doors, handles, oven controls, burners/grates, or commercial sink.",
            "evidence": [
                "review_r01/renders/probe_03_ll_commercial_kitchen.png"
            ],
            "required_fix": "Rebuild the LL Commercial Kitchen with articulated stainless steel equipment: open-leg prep island w/ lower shelf & cutting board/prep pans, commercial 6-burner range w/ cast-iron grates, oven doors, chrome pulls & red control knobs beneath a baffled exhaust hood, double-door stainless reach-in refrigerators w/ door seams, vertical handles & top compressor grilles, carved hollow double-basin commercial scullery sink w/ pre-rinse sprayer, wall shelving, and dish pass-through counter.",
        },
        {
            "id": "R01-F03",
            "severity": "HIGH",
            "scope": "exterior",
            "location": "SE Rear Walkout Fence & Conifers (probe_01, ext_04-05), NW Front Foundation Shrubs & Entry Steps (ext_01-03), and Indoor Foyer/Lounge Ficus Plants (int_01-02)",
            "summary": "SE rear black fence is a giant 2.4 m tall wire prison-grid cage instead of a ~1.1 m black wrought-iron picket railing on a stepped curb (photo_3/4/7); all exterior conifers/shrubs and indoor ficus plants are sharp flat-faceted low-poly icosahedron crystals causing 6 of the 8 SAT overlaps (up to 114.3 cm2); front entry steps have bare 2-pin handrails and unguarded CMU cheek walls; portico lantern is a solid black cup.",
            "evidence": [
                "review_r01/renders/probe_01_se_rear_fence_shrubs_windows.png",
                "revision_r01/renders/ext_01_nw_front_hero_p1.png",
                "revision_r01/renders/ext_02_nw_portico_closeup.png",
                "revision_r01/renders/ext_03_nw_side_portico_p8.png",
                "revision_r01/renders/int_01_foyer_crest_stair_p6.png",
                "review_r01/inspection_report.json (sat_aabb_2d_4mm=4, 6mm=8)"
            ],
            "required_fix": "Replace the 2.4 m rear wire grid with an authentic ~1.1 m black wrought-iron picket railing (dense vertical pickets, top/bottom rails) on a stepped curb; replace ALL faceted crystal shrubs, conifers & indoor ficus trees with smooth multi-lobed organic foliage/tiered conifer meshes with >=7 mm separation (0 SAT); add black wrought-iron picket stair guardrails along the front entry steps & cheek walls; upgrade the hanging portico lantern with glazed panels & warm bulb and lift over-door ΦΚΨ ~0.08 m clear of door trim.",
        },
        {
            "id": "R01-F04",
            "severity": "HIGH",
            "scope": "interior",
            "location": "All 4 Floors — Formal Lounge (probe_02, int_02-03), Study Parlor (int_04), LL Dining & Rec Lounge (int_06-07), 2F Gallery & Member Suites (int_08-09), 3F Corridor (probe_06)",
            "summary": "Every chair across all 4 levels is a primitive 2-slab 90-deg cardboard L-plank on 4 sticks; Formal Lounge sofa is boxy and sits on a flat untextured bright salmon-pink slab rug; 2F/3F bedrooms are sparse with monolithic Lego-block beds (brick pillow, flat blue slab sheet) and zero dressers/closets/art/blinds; LL billiard table is a bare green slab on 4 dining legs.",
            "evidence": [
                "review_r01/renders/probe_02_1f_lounge_sofa_chairs_seam.png",
                "revision_r01/renders/int_02_formal_lounge_arch_p5.png",
                "revision_r01/renders/int_06_ll_dining_hall.png",
                "revision_r01/renders/int_07_ll_kitchen_rec.png",
                "revision_r01/renders/int_09_2f_member_suite.png",
                "review_r01/renders/probe_06_3f_corridor_and_suite.png"
            ],
            "required_fix": "Upgrade chairs to contoured/cushioned dining, leather lounge (w/ armrests & tufted seats matching photo_5) and ergonomic study chairs; replace the flat salmon-pink rug with a rich patterned deep crimson/burgundy woven area rug; upgrade the Formal Lounge sofa w/ rolled arms & tufted cushions; furnish 2F/3F member suites w/ contoured pillows/draped bedding, wood dressers w/ drawer pulls, closet doors, framed posters, desk monitors/keyboards & window blinds; detail the LL billiard table w/ corner/side pockets, billiard balls/rack, wall cue rack, overhead billiard pendant & furnished seating.",
        },
        {
            "id": "R01-F05",
            "severity": "HIGH",
            "scope": "interior",
            "location": "1F ADA Restroom (int_05) and 2F & 3F Communal Men's Bathrooms (int_10, probe_04, probe_06)",
            "summary": "2F and 3F communal toilet stalls have NO doors (exposing open toilet bowls directly to the 3F corridor in probe_06) and lack visible flushometers, TP dispensers & grab bars; all restrooms have bare white painted drywall behind sinks/mirrors with zero subway tile wet-walls, unframed blurry mirror slabs, zero paper towel/hand dryers, and a solid closed grey concrete cube waste bin in 1F ADA bath.",
            "evidence": [
                "review_r01/renders/probe_04_2f_bathroom_stalls_showers.png",
                "review_r01/renders/probe_06_3f_corridor_and_suite.png",
                "revision_r01/renders/int_05_1f_ada_restroom.png",
                "revision_r01/renders/int_10_2f_communal_bathroom.png"
            ],
            "required_fix": "Install hinged stall doors (closed or 25-45 deg ajar w/ chrome hinges & latches) plus chrome Sloan flushometers, TP dispensers & stainless ADA grab bars in all 2F/3F bathroom stalls; add glossy 3x6 white subway tile wet-wall wainscot behind vanities & stalls, crisp framed low-roughness mirrors (Roughness<=0.02) w/ overhead vanity sconces, wall-mounted soap & stainless paper towel dispensers, and hollow open-top waste bins.",
        },
        {
            "id": "R01-F06",
            "severity": "HIGH",
            "scope": "interior",
            "location": "2F Oval Window Wall Patch (probe_05, int_08), 1F Formal Lounge Partition Seam (int_02), and 2F Bedroom Corner Window (int_09)",
            "summary": "4 sharp black hairline rectangular cutout slits frame a square wall patch around the 2F Oval Window; a vertical floor-to-ceiling recessed slot seam cuts through the 1F Formal Lounge wall & baseboard next to the pass-through cutout; 2F bedroom/gallery corner windows sit jammed flush into perpendicular corners with hairline ceiling/head gaps and zero trim casings.",
            "evidence": [
                "review_r01/renders/probe_05_2f_oval_window_slits.png",
                "revision_r01/renders/int_08_2f_gallery_oval_window.png",
                "revision_r01/renders/int_02_formal_lounge_arch_p5.png",
                "revision_r01/renders/int_09_2f_member_suite.png"
            ],
            "required_fix": "Seal the 2F Oval Window interior wall surround seamlessly with flush continuous plaster & wide circular wood casing (0 dark rectangular patch slits); close the vertical slot seam in the 1F Formal Lounge wall; add full white wood window casings & sills around all interior windows and shift partition walls clear of window openings so no window jamb jams into a perpendicular wall corner.",
        },
        {
            "id": "R01-F07",
            "severity": "MEDIUM",
            "scope": "interior",
            "location": "1F/2F Grand Staircase (int_01, probe_05, int_08) and 1F/2F/3F/LL Interior Trim & Rear Hall (int_06, int_07, int_11, probe_06)",
            "summary": "Wall handrails on the 1F & 2F lower 3-step stair landings float as short disconnected horizontal stubs without wrapping the corner; underside of Grand Staircase is open/raw rather than enclosed drywall soffit (photo_6); baseboards & crown molding are missing across 2F/3F galleries, corridors, bedrooms & LL dining/rec; LL Dining Hall lacks wood wainscoting & buffet; 1F Rear SE Hall is a large empty bare tile room.",
            "evidence": [
                "revision_r01/renders/int_01_foyer_crest_stair_p6.png",
                "review_r01/renders/probe_05_2f_oval_window_slits.png",
                "revision_r01/renders/int_06_ll_dining_hall.png",
                "revision_r01/renders/int_07_ll_kitchen_rec.png",
                "revision_r01/renders/int_11_1f_cutaway_plan.png",
                "sources/contractor_photos/photo_6.jpg"
            ],
            "required_fix": "Connect wall handrails continuously around the 90-deg stair landing corner up the flight and enclose the Grand Staircase underside with a clean drywall soffit (matching photo_6); add continuous dark-oak baseboards (and crown molding on 1F/2F galleries) across all rooms & corridors; add wood wainscoting, buffet counter & framed art in LL Dining Hall; furnish the 1F Rear SE Hall with a console table, runner rug, mirror/artwork & accent seating.",
        },
        {
            "id": "R01-F08",
            "severity": "MEDIUM",
            "scope": "exterior+interior",
            "location": "PKP_Portico_And_Site (foliage), PKP_Interior_Furniture (indoor foliage), PKP_Interior_Stairs (carpet vs oak at Z=3.33 & 6.55)",
            "summary": "Independent true polygon AABB-sweep exact 2D-clipped SAT detected 4 overlaps at <=4 mm and 8 at <=6 mm (up to 114.3 cm2).",
            "evidence": [
                "review_r01/inspection_report.json (sat_aabb_2d_4mm_count=4, sat_aabb_2d_6mm_count=8)"
            ],
            "required_fix": "Offset the 2 stair carpet-vs-oak faces (Z=3.33 & Z=6.55, 6.00 mm) by +2 mm and separate overlapping exterior/interior foliage clusters >=7 mm so true polygon AABB-sweep SAT hits literal 0 at both 4 mm and 6 mm.",
        },
    ]

    gates = {
        "fresh_open_blender_5_3_1": True,
        "sha256_verified": True,
        "scene_collection_root_contract": bool(rep["collection_ok"] and rep["root_ok"]),
        "world_bounds_z_ge_0": bool(rep["z_ge_0_ok"]),
        "zero_massing_datablocks": len(rep["massing_datablocks"]) == 0,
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
        "zero_mirrored_image_uvs": rep["mirrored_img_uvs_count"] == 0,
        "zero_coplanar_sat_4mm_6mm": (
            rep["sat_aabb_2d_4mm_count"] == 0 and rep["sat_aabb_2d_6mm_count"] == 0
        ),
        "zero_exact_bvh_bfs_floating_18mm_25mm": (
            rep["bvh_bfs_floating_18mm_count"] == 0 and rep["bvh_bfs_floating_25mm_count"] == 0
        ),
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
        "rank": 218,
        "building_name": "Phi Kappa Psi / Indiana Delta (1307 Tower Drive)",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": "modular/buildings/phi_kappa_psi_fid856.blend",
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
                "contractor_photos/photo_1.jpg",
                "contractor_photos/photo_2.jpg",
                "contractor_photos/photo_3.jpg",
                "contractor_photos/photo_4.jpg",
                "contractor_photos/photo_5.jpg",
                "contractor_photos/photo_6.jpg",
                "contractor_photos/photo_7.jpg",
                "contractor_photos/photo_8.jpg",
                "esri_aerial_1307_tower.jpg",
                "aerial_footprint_overlay.jpg",
            ],
            "forensic_report": "audit/phi_kappa_psi_fid856/second_pass/review_r01/inspection_report.json",
            "forensic_metrics": {
                "blender_version": rep["blender_version"],
                "mesh_count": rep["mesh_count"],
                "light_count": rep["light_count"],
                "total_polys": rep["total_polys"],
                "material_count": rep["material_count"],
                "image_count": rep["image_count"],
                "bounds_local": rep["bounds_local"],
                "sat_aabb_2d_4mm_count": rep["sat_aabb_2d_4mm_count"],
                "sat_aabb_2d_6mm_count": rep["sat_aabb_2d_6mm_count"],
                "non_manifold_edges": rep["non_manifold_edges"],
                "inverted_shells_count": rep["inverted_shells_count"],
                "bvh_bfs_floating_18mm_count": rep["bvh_bfs_floating_18mm_count"],
                "bvh_bfs_floating_25mm_count": rep["bvh_bfs_floating_25mm_count"],
                "mirrored_img_uvs_count": rep["mirrored_img_uvs_count"],
                "sky_leaks": rep["sky_leaks"],
            },
        },
        "reviewed_views": {
            "builder_revision_r01": [
                "ext_01_nw_front_hero_p1.png",
                "ext_02_nw_portico_closeup.png",
                "ext_03_nw_side_portico_p8.png",
                "ext_04_se_rear_cantilever_p3.png",
                "ext_05_se_rear_oblique_p4.png",
                "ext_06_ne_3quarter.png",
                "ext_07_sw_3quarter.png",
                "ext_08_aerial_nadir.png",
                "int_01_foyer_crest_stair_p6.png",
                "int_02_formal_lounge_arch_p5.png",
                "int_03_formal_lounge_trophies.png",
                "int_04_west_study_parlor.png",
                "int_05_1f_ada_restroom.png",
                "int_06_ll_dining_hall.png",
                "int_07_ll_kitchen_rec.png",
                "int_08_2f_gallery_oval_window.png",
                "int_09_2f_member_suite.png",
                "int_10_2f_communal_bathroom.png",
                "int_11_1f_cutaway_plan.png",
            ],
            "independent_review_r01_probes": [
                "renders/probe_01_se_rear_fence_shrubs_windows.png",
                "renders/probe_02_1f_lounge_sofa_chairs_seam.png",
                "renders/probe_03_ll_commercial_kitchen.png",
                "renders/probe_04_2f_bathroom_stalls_showers.png",
                "renders/probe_05_2f_oval_window_slits.png",
                "renders/probe_06_3f_corridor_and_suite.png",
            ],
        },
        "findings": findings,
        "uncertainties": [],
        "gates": gates,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"RESULT_WRITTEN: {RESULT_PATH} (ext={ext_score}, int={int_score}, overall={overall_score}, accepted={accepted})")


if __name__ == "__main__":
    build_result()
