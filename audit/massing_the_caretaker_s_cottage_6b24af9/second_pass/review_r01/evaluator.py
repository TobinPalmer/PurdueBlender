#!/usr/bin/env python3
"""Independent Review Evaluator — R226 The Caretaker's Cottage (massing_the_caretaker_s_cottage_6b24af9) review_r01."""

import json
import os
from datetime import datetime, timezone

BASE = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BID = "massing_the_caretaker_s_cottage_6b24af9"
OUT_DIR = os.path.join(BASE, "audit", BID, "second_pass", "review_r01")
INSP_PATH = os.path.join(OUT_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(OUT_DIR, "result.json")

INDEPENDENT_PROBES = [
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_ext_01_nw_bay_porch_gable.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_ext_02_ne_porch_plaque_ada_ramp.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_ext_03_aerial_roof_valleys_crickets.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_01_main_bay_gallery.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_02_samara_wall_vitrines.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_03_south_reading_desk_archive.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_04_ada_restroom_closeup.png",
]


def main():
    with open(INSP_PATH, "r", encoding="utf-8") as f:
        insp = json.load(f)

    for rel in INDEPENDENT_PROBES:
        abs_p = os.path.join(BASE, rel)
        assert os.path.isfile(abs_p) and os.path.getsize(abs_p) > 40_000, f"Missing/tiny probe: {abs_p}"

    c = insp["contract"]
    m = insp["materials"]
    s4 = insp["sat_coplanar_audit"]["4mm"]
    s6 = insp["sat_coplanar_audit"]["6mm"]
    ts = insp["topology_and_shells_audit"]
    fl18 = insp["floating_audit"]["18mm_ground_12cm"]
    fl25 = insp["floating_audit"]["25mm_ground_12cm"]
    uv = insp["uv_mirror_audit"]
    sk = insp["sky_leak_audit"]

    gates = {
        "sha256_verified": insp["asset_sha256"] == "d5e7c1edcd3defa8806f98c06d7642180580c3ef832cebb35fcdf35649e7ad44",
        "sole_collection_and_identity_root": bool(c["sole_collection_ok"] and c["root_ok"]),
        "min_z_ge_0": bool(insp["bounds_world_m"]["min_z_ge_0"]),
        "zero_strays_cameras_fonts_curves_ext_libs": (
            len(c["unparented_objects"]) == 0
            and len(c["camera_objects"]) == 0
            and len(c["font_objects"]) == 0
            and len(c["curve_objects"]) == 0
            and len(c["font_datablocks"]) == 0
            and len(c["external_libraries"]) == 0
        ),
        "zero_visible_camera_lights": len(c["visible_camera_lights"]) == 0,
        "portable_packed_textures_all_valid": (
            len(c["packed_images"]) == 20
            and len(c["unpacked_images"]) == 0
            and len(c["bad_packed_image_paths"]) == 0
        ),
        "zero_flat_2node_and_bad_procedural_shaders": (
            m["flat_2node_count"] == 0
            and len(m["brick_tex_object_coord_materials"]) == 0
            and len(m["wave_wood_materials"]) == 0
        ),
        "zero_non_manifold_and_smooth_gt65_edges": ts["non_manifold_edges"] == 0 and ts["smooth_gt65_edges"] == 0,
        "zero_inverted_closed_shells": ts["inverted_count"] == 0,
        "zero_floating_islands_18mm_and_25mm": fl18["floating_count"] == 0 and fl25["floating_count"] == 0,
        "zero_mirrored_image_uv_faces": uv["mirrored_uv_face_count"] == 0,
        "zero_sky_leaks": sk["sky_leaks_count"] == 0,
        "zero_sat_overlaps_4mm_and_6mm": (
            s4["diff_mat_same_normal"] == 0
            and s4["cross_obj_same_mat_same_normal"] == 0
            and s4["same_obj_same_mat_same_normal"] == 0
            and s6["diff_mat_same_normal"] == 0
            and s6["cross_obj_same_mat_same_normal"] == 0
            and s6["same_obj_same_mat_same_normal"] == 0
        ),
        "zero_visual_and_architectural_defects": False,
    }

    exterior_criteria = {
        "massing_silhouette_proportions": {
            "score": 8.2,
            "max": 10.0,
            "notes": (
                "Exact 10-vertex OSM footprint, campus world placement, NW canted bay, NE stone gable, paired stone "
                "piers, two porches, and S01-grounded EPDM truncated-hip roofs. Deducted for protruding SW porch "
                "roof ridge step above the continuous NW slope, boxy dark sheet-metal bay hat box (vs S06), and "
                "open dark triangular soffit gap under the NE gable fascia beam."
            ),
        },
        "facade_fenestration_openings": {
            "score": 8.2,
            "max": 10.0,
            "notes": (
                "Real punched windows, canted bay window, attic gable window, limestone sills, and copper gutters/downspouts. "
                "Deducted for NE gable double-beam soffit slit and protruding dark metal bay header box."
            ),
        },
        "roofing_entries_site_details": {
            "score": 7.0,
            "max": 10.0,
            "notes": (
                "Good terracotta S-tile relief, front concrete steps/handrails, and SE ADA ramp. Deducted for "
                "un-tilted vertical dedication plaque (vs ~35 deg tilted lectern mount in S08), NE gable soffit "
                "gap, SW roof step collision, and 7 smooth dimpled green apple/gumdrop foundation shrubs."
            ),
        },
        "materials_textures_signage": {
            "score": 7.3,
            "max": 10.0,
            "notes": (
                "53 multi-node PBR shaders, 20/20 portable packed RGBA textures, 0 mirrored UVs. Deducted for "
                "oversized cartoony 40-50cm Voronoi fieldstone cobbles (heavy dark-blue/orange stained-glass look "
                "vs S06/S08 natural 12-25cm cobbles) and a visible horizontal UV tile seam line across the porch knee wall."
            ),
        },
        "geometry_hygiene_contract": {
            "score": 6.8,
            "max": 10.0,
            "notes": (
                "Clean contract, 0 non-manifold, 0 smooth >65 deg, 0 inverted, 0/857 BFS floating, 0 sky leaks. "
                "Deducted for 100 diff-mat + 59 same-obj strict 2D-clipped SAT overlaps at 4mm (138 + 73 at 6mm), "
                "including a 7,290 cm2 (0.73 m2) floor/fieldstone overlap at 3.01mm and 0.1-0.2mm stone/ceiling/limestone hits."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan_fidelity": {
            "score": 8.6,
            "max": 10.0,
            "notes": (
                "Faithful 4-zone 2024 West Lafayette Local History Center floorplan (Main Bay Gallery, SAMARA Wall, "
                "West Heritage Gallery, South Reading/Archive Room, Tiled ADA Restroom). Deducted for sparse West "
                "Heritage gallery missing Red Devils display case and cutaway chimney flue artifact."
            ),
        },
        "architectural_enclosure_and_continuity": {
            "score": 6.0,
            "max": 10.0,
            "notes": (
                "Critical enclosure defects: raw exterior fieldstone cobbles & wide dark gaps exposed on BOTH angled "
                "interior jambs of the NW canted bay window (int_01, r01_probe_int_01); TWO full-width see-through "
                "horizontal slits slicing right through the 3-panel ADA Restroom door leaf (int_06, r01_probe_int_04); "
                "full-height dark vertical seam on South Reading Room wall; and East ceiling hairline crack."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 6.4,
            "max": 10.0,
            "notes": (
                "Nice ash trestle table, Oriental rug, slant-top desk, and stocked bookcases. Deducted for invisible "
                "acrylic vitrine hoods, 3-brick chair & 3-slab house placeholder SAMARA models, 2-cylinder trophy & "
                "2-cylinder potted plant, boxy solid red toolbox, blank white lectern slab, sharp-edged mid-century "
                "armchair, and stepped cylindrical drum toilet base."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 6.9,
            "max": 10.0,
            "notes": (
                "Warm museum lighting and blonde ash floors, but ALL horizontal baseboards, window header casings, "
                "and horizontal door rails have 90-deg rotated vertical wood-grain stripes; 8 SAMARA plaques are a "
                "2-image A/B checkerboard reused again in West Heritage gallery; Main Gallery panels reuse identical "
                "cartoon house graphics; and 1903 Cemetery Map is nearly blank."
            ),
        },
        "cutaway_and_room_visual_polish": {
            "score": 6.6,
            "max": 10.0,
            "notes": (
                "Clean 1F cutaway plan overview, deducted for bay-window stone leak, restroom door slits, invisible "
                "vitrines, placeholder exhibit blocks, and horizontal trim grain orientation."
            ),
        },
    }

    findings = [
        {
            "id": "R01-F01",
            "severity": "CRITICAL",
            "scope": "interior",
            "location": "NW canted bay window interior jambs, 3-panel ADA Restroom door, South Reading Room wall & East ceiling edge",
            "summary": "Exposed raw exterior fieldstone & dark gaps inside NW canted bay window; TWO full-width see-through horizontal slits slicing through 3-panel ADA Restroom door leaf; vertical wall seam & East ceiling crack.",
            "required_fix": (
                "Wrap all 3 NW canted bay window jambs, angled mullions, head soffit, and sill tightly in continuous "
                "blonde-ash casing/drywall with zero exposed exterior fieldstone or black gaps (matching S11); close "
                "all rails, stiles, and recessed panels of the 3-panel ADA Restroom door into a solid gap-free leaf "
                "(eliminating both full-width horizontal see-through slits); weld the South Reading Room vertical wall "
                "seam and East wall-to-ceiling hairline crack."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "CRITICAL",
            "scope": "exterior+interior",
            "location": "Global mesh set (Fieldstone/Floor/Ceiling/Limestone, Folding Chairs, Brushed Chrome Standoffs, Roof RidgeCaps)",
            "summary": "100 diff-mat + 59 same-obj strict 2D-clipped SAT overlaps at 4mm (138 + 73 at 6mm), including a 7,290 cm2 (0.73 m2) floor/fieldstone overlap missed by builder audit.",
            "required_fix": (
                "Eliminate ALL coplanar/near-coplanar overlaps to literal 0/0/0 at both 4mm and 6mm: Fieldstone vs "
                "Blonde_Ash_Floor (3 at 3.01mm, 7,290 cm2 at [391.58,1475.77,0.39]), Dark_Walnut folding chair crossed "
                "legs (59/71 at 2.21mm), Brushed_Chrome standoff studs vs Walnut/SAMARA/Plaster/Last_Scrap (87/124 at "
                "1.0-4.83mm), Fieldstone vs Ceiling (4 at 0.2mm), Terracotta RidgeCap vs RoofTile (4/5 at 1.18mm), and "
                "Fieldstone vs Bedford_Limestone (2 at 0.1mm)."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "HIGH",
            "scope": "exterior",
            "location": "NE stone gable soffit, SW Salisbury porch roof transition, NW canted bay header, & NE porch dedication plaque",
            "summary": "Open dark triangular soffit void under NE gable beam, protruding SW porch roof step above NW slope, boxy dark sheet-metal bay hat box, and dead-vertical dedication plaque (vs tilted lectern in S08).",
            "required_fix": (
                "Seal the NE stone gable soffit return cleanly with crisp dark espresso gable bargeboards and single "
                "clean fascia matching S06 (eliminating double-beam bright slit & dark overhang void); integrate the "
                "SW porch roof slope smoothly with the NW front slope (zero protruding mid-slope ridge step); remove "
                "the boxy dark sheet-metal hat box over the NW bay window so it tucks cleanly under the eave soffit "
                "(S06); tilt the NE porch black dedication plaque back ~35-40 deg on its pedestal post matching S08."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "HIGH",
            "scope": "exterior",
            "location": "Exterior fieldstone walls (COTT_Fieldstone_Albedo.png) & all 7 foundation shrub beds",
            "summary": "Oversized cartoony 40-50cm Voronoi fieldstone cobbles with horizontal UV tile seam line across porch knee wall + 7 smooth dimpled green apple/gumdrop foundation shrubs.",
            "required_fix": (
                "Regenerate COTT_Fieldstone_Albedo/Bump.png with authentic smaller 12-25cm natural glacial fieldstone "
                "cobbles (varied rounded/split tan, buff, granite-grey, ochre & charcoal cobbles in warm sandy-buff "
                "beaded mortar matching S06/S08) with seamless tiling and zero horizontal UV seam lines; replace all "
                "7 smooth dimpled gumdrop shrubs with multi-clustered organic leafy evergreen boxwoods (14-22 varied "
                "lobes per shrub in 2-3 natural green shades w/ leaf bump relief)."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "HIGH",
            "scope": "interior",
            "location": "SAMARA Exhibit Wall (int_02), West Heritage Gallery (int_03), Main Gallery frames (int_01), & South Archive Map (int_05)",
            "summary": "Invisible acrylic vitrine hoods, 3-brick chair & 3-slab house placeholder models, 2-cylinder trophy, 2-image checkerboard SAMARA plaques reused in West Heritage gallery, blank lectern, & sparse 3-arc 1903 map.",
            "required_fix": (
                "Give all 3 museum acrylic vitrine hoods visible thin glossy glass/acrylic beveled edge seams + subtle "
                "Fresnel sheen & small 'Please Do Not Touch' tent card (S14); sculpt recognizable miniature Wright "
                "mahogany chair (4 legs, seat, backrest) + textured green hassock, detailed Usonian SAMARA scale model "
                "(cantilevered roof planes, chimney, clerestory), and West Side Red Devils sports trophy/memorabilia "
                "vitrine + wall display case (S13); replace 2-image checkerboard across the 8 SAMARA plaques with 4-8 "
                "distinct panels (photos, Usonian plan, Wright portrait, text per S14); add distinct West Heritage "
                "panels in West Gallery, distinct Race & Housing / Local Archives graphics in Main Gallery, an open "
                "3-ring binder w/ metallic rings & printed pages on the walnut lectern, and detailed historic road/lot "
                "cartography on the 1903 Grand View Cemetery Map."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "MEDIUM",
            "scope": "interior",
            "location": "All horizontal ash millwork trim, NW bay sill plant, red caretaker's toolbox, & West Gallery armchair",
            "summary": "90-deg rotated vertical wood-grain stripes on ALL horizontal baseboards/window headers/door rails; 2-cylinder potted plant; blocky red toolbox; sharp 90-deg armchair arms.",
            "required_fix": (
                "Rotate UVs 90 deg on all horizontal baseboards, window header casings, stools, and horizontal door "
                "rails so blonde Indiana ash grain runs longitudinally along every board; replace 2-cylinder bay-sill "
                "plant with a multi-leaf organic potted plant; articulate the red metal caretaker's toolbox (beveled "
                "hip-roof hinged lid, clasp, handle matching S15); bevel the geometric mid-century armchair arms & "
                "enrich West Heritage gallery seating/display density."
            ),
        },
        {
            "id": "R01-F07",
            "severity": "MEDIUM",
            "scope": "interior",
            "location": "1F Cutaway Plan (chimney zone) & ADA Restroom toilet/tile",
            "summary": "Chimney flue silhouette appears inside Main Gallery cutaway footprint; stepped cylindrical drum transition on ADA toilet base & horizontal tile grout banding.",
            "required_fix": (
                "Keep chimney mass cleanly above the Z=3.25m ceiling plane (zero cutaway overhang into Main Gallery "
                "floorplan) and smooth/taper the ADA porcelain toilet bowl-to-pedestal curve and subway-tile grout "
                "alignment behind the toilet."
            ),
        },
    ]

    exterior_score = round(sum(v["score"] for v in exterior_criteria.values()) / len(exterior_criteria), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)
    accepted = False

    result = {
        "building_id": BID,
        "building_name": "The Caretaker's Cottage (1903 Grand View Cemetery Lodge / 2024 Local History Center)",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": f"modular/buildings/{BID}.blend",
        "asset_sha256": insp["asset_sha256"],
        "file_size_bytes": insp["file_size_bytes"],
        "reviewer": "verifier-3 (Independent Visual Reviewer #3, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "blender_version": insp["blender_version"],
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "gates": gates,
        "evidence": {
            "inspection_report": f"audit/{BID}/second_pass/review_r01/inspection_report.json",
            "independent_probes": INDEPENDENT_PROBES,
            "builder_renders_reviewed_count": 15,
            "primary_sources_reviewed_count": 16,
            "technical_metrics": {
                "object_count": c["object_count"],
                "mesh_count": c["mesh_count"],
                "light_count": c["light_count"],
                "total_verts": c["total_verts"],
                "total_polys": c["total_polys"],
                "triangles_evaluated": insp["sat_coplanar_audit"]["triangles_evaluated"],
                "materials_count": m["total_materials"],
                "packed_images_count": len(c["packed_images"]),
                "non_manifold_edges": ts["non_manifold_edges"],
                "smooth_gt65_edges": ts["smooth_gt65_edges"],
                "inverted_closed_shells": ts["inverted_count"],
                "floating_18mm": fl18["floating_count"],
                "floating_25mm": fl25["floating_count"],
                "sat_4mm": [s4["diff_mat_same_normal"], s4["cross_obj_same_mat_same_normal"], s4["same_obj_same_mat_same_normal"]],
                "sat_6mm": [s6["diff_mat_same_normal"], s6["cross_obj_same_mat_same_normal"], s6["same_obj_same_mat_same_normal"]],
                "mirrored_uv_faces": uv["mirrored_uv_face_count"],
                "sky_leaks": sk["sky_leaks_count"],
            },
        },
        "reviewed_views": [
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_01_nw_front_hero_s06.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_02_sw_salisbury_approach.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_03_ne_gable_plaque_ada_s08.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_04_se_rear_watertower_wing.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_05_nw_oblique_aerial.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_06_se_oblique_aerial.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_07_top_ortho_roof_s01.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_08_ne_porch_overlook_s04.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_01_main_bay_table_s11.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_02_samara_exhibit_wall_s14.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_03_west_heritage_gallery_s13_s15.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_04_south_reading_desk_s07.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_05_south_archive_bookcases.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_06_ada_restroom_tiled.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_07_full_1f_cutaway_plan.png",
        ] + INDEPENDENT_PROBES,
        "findings": findings,
        "uncertainties": [],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}, int={interior_score}, overall={overall_score}, accepted={accepted}")


if __name__ == "__main__":
    main()
