#!/usr/bin/env python3
"""
Independent Visual Reviewer #1 (verifier-1) evaluator for R202 Alpha Chi Omega (alpha_chi_omega_fid765) review_r01.
Generates audit/alpha_chi_omega_fid765/second_pass/review_r01/result.json from inspection_report.json
and visual inspection of all reference photos, builder renders, and independent Cycles METAL probes.
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/alpha_chi_omega_fid765/second_pass/review_r01"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    criteria = {
        "windows_and_openings": {
            "score": 2.2,
            "max": 3.0,
            "notes": (
                "1F and 2F window mullions, recessed brick openings, limestone keystones/sills, and large rear patio "
                "dining glazing are crisp and transparent (0 short-range exterior shell blocks). Deducted -0.8 because "
                "all 23/23 3rd-floor mansard dormer windows are completely blind/walled off behind both the uncut "
                "AXO_MansardRoof shell and a solid windowless AXO_F3_Structure drywall box 1.24-3.42 m inside, and the "
                "2F portico balcony lacks a walkable French door with threshold/hardware."
            ),
        },
        "signature_architecture": {
            "score": 2.3,
            "max": 2.5,
            "notes": (
                "Post-2017 cream classical portico (3 ground arches, 2F 4-column wrought-iron loggia, scarlet/gold lyre "
                "crest, dark pure-mesh ΑΧΩ Greek letters in triangular pediment), French Second Empire mansard roof with "
                "23 arched-hood dormers, twin chimneys, and NE rear brick patio with stacked-stone outdoor fireplace and "
                "crimson umbrellas closely match real references. Deducted -0.2 for a flat grey slab poking straight "
                "through the NE exterior back of the outdoor stone fireplace (probe_02, ext_06) and backless patio stools."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "T-shaped footprint, local origin/bounds (x=[-17.24, 19.88], y=[-20.04, 17.11], z=[0.0, 12.14]), "
                "steep charcoal-slate mansard, flat EPDM roof deck, and rooftop vents/chimneys faithfully match Purdue "
                "GIS FID 765 and Esri z20 aerial imagery."
            ),
        },
        "materials_color_depth": {
            "score": 1.4,
            "max": 1.5,
            "notes": (
                "Rich russet running-bond brick, dark slate shingles, cream portico stucco, verdigris cornice/gutters, "
                "Indiana limestone trim, herringbone patio pavers, and 0/75 flat 2-node materials. Deducted -0.1 for "
                "low-poly icosphere-cluster foundation shrubs and the grey back slab on the outdoor fireplace."
            ),
        },
        "whole_building_consistency": {
            "score": 0.9,
            "max": 1.0,
            "notes": (
                "Cohesive 360-degree exterior with 0/0/0 SAT coplanar overlaps at 4mm and 6mm, 12/12 packed textures, "
                "0 stray cameras/fonts/libraries, 0 massing leaks, and exact contract naming. Deducted -0.1 because the "
                "3F exterior dormers do not connect to the 3F interior shell."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_fidelity": {
            "score": 0.9,
            "max": 2.0,
            "notes": (
                "Strong 1F public suite layout homage (Grand Foyer, Formal Living, Rec/Billiard Lounge, Patio Dining, "
                "Library, House Director, Kitchen), but major defects across all 3 floors: 23/23 3F dormers completely "
                "walled off leaving windowless 3F bunker rooms (probe_08); unfinished ceiling hole with exposed hollow "
                "slab cavity in 1F Grand Foyer (probe_04); unsupported floating 2F->3F stair mid-landing and unguarded "
                "stairwell floor drop-offs on 2F & 3F (probe_09, probe_10); missing 3F ceiling slab; barren ~160 m2 "
                "central 3F corridor and empty/bedless 2F rooms (probe_08, probe_09)."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 0.8,
            "max": 2.0,
            "notes": (
                "Severe low-detail/placeholder fixtures in multiple key rooms: 1F Commercial Kitchen has monolith "
                "cabinetless counters, flat un-recessed white rectangle plate 'sink', and a monolith refrigerator "
                "blocking ~50% of the rear window (probe_03); 2F/3F Carnation Bathrooms have featureless white-box "
                "vanities, flat un-recessed sinks, and completely fixtureless shower stalls with 0 showerheads/valves/"
                "drains/curtains (probe_06, int_09); 1F Formal Living baby grand piano is a flat hexagonal box on 3 "
                "cylinders with no keys/lid/bench (probe_05); bedroom dressers are blank cubes with zero drawers; "
                "3F Laundry has two giant solid pink/white brick blocks on a table and plain washer cubes (probe_07); "
                "Rec Lounge red pendants occlude chalkboard text and snack bar niche is flat/empty (int_03)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.1,
            "max": 2.0,
            "notes": (
                "12/12 custom packed artwork/rug/signage textures (0 mirrored UVs) and 55/55 invisible AREA lights are "
                "strong positives, but raw exterior red brick is exposed inside interior rooms (1F Formal Living bay in "
                "probe_05; 2F corridor pillar in probe_10), 3F floors use wall plaster (AXO_Int_CreamPlaster), 2F "
                "Gallery and 1F Rec Lounge floors render flat white, baseboards are missing across 3F/bathrooms/kitchen/"
                "gallery/living bay, and 1F Chapter Library has a dark top-left ceiling crown gap (int_05)."
            ),
        },
        "zero_clipping_floating_errors": {
            "score": 0.8,
            "max": 2.0,
            "notes": (
                "SAT coplanar audit passes cleanly (0/0/0 at 4mm & 6mm), but independent Blender audits caught: "
                "2 giant framed Red Carnation artworks floating 0.933 m in mid-air on 2F (probe_10), 9 3F ceiling lights "
                "floating 24 mm below the roof deck, 9 wall frames detached 20-56 mm off walls, 5 inverted closed door-"
                "handle shells (4 on AXO_F2_Structure, 1 on AXO_F3_Structure), and the 1F kitchen fridge blocking ~50% "
                "of the rear exterior window (probe_03)."
            ),
        },
        "cutaway_and_room_by_room_polish": {
            "score": 0.8,
            "max": 2.0,
            "notes": (
                "1F cutaway and Dining/Library/Foyer have promising framing, but 2F & 3F cutaways and close-up interior "
                "probes expose unguarded stair holes, floating artworks, walled-off dormers, exposed interior brick, "
                "empty 2F/3F rooms, and placeholder box appliances/fixtures well below the 10.0/10.0 standard."
            ),
        },
    }

    exterior_score = round(sum(c["score"] for c in criteria.values()), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "severity": "critical",
            "scope": "exterior+interior",
            "location": "3rd Floor Perimeter — all 23 mansard dormers (AXO_ExteriorGlazing z≈8.49 m, AXO_MansardRoof, AXO_F3_Structure)",
            "summary": "All 23/23 3rd-floor mansard dormer windows are completely walled off and blind.",
            "details": (
                "Independent inward raycasts from all 23 3F dormer glazing panes hit BOTH the uncut solid "
                "AXO_MansardRoof shell (23/23) AND a solid windowless AXO_F3_Structure drywall bunker inset 1.24 m "
                "(21 dormers) to 3.42 m (2 central front dormers) behind the glass. Every 3F room (Cold-Air Dorms, "
                "Laundry Room, 3F Bath, NW rooms) is a windowless white bunker (probe_08, int_11, int_12)."
            ),
            "required_fix": (
                "Cut real window openings for all 23 mansard dormers through AXO_MansardRoof and AXO_F3_Structure, "
                "construct recessed interior dormer window alcoves with sills/jambs/casings opening directly into the "
                "3F rooms, and verify 0/23 blocked dormer panes on deep 5 m inward raycasts."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "critical",
            "scope": "interior",
            "location": "2F Gallery/Corridor (9.189, 0.587, 5.37) & (-3.896, -2.099, 5.37); 3F Ceiling Lights (z=9.882); 9 Wall Frames",
            "summary": "2 framed artworks float 0.933 m in mid-air on 2F; 9 3F ceiling lights float 24 mm; 9 wall frames detached 20-56 mm.",
            "details": (
                "Independent BVH floating audit found 20 furnishing groups > 18 mm from any support: two large Red "
                "Carnation framed artworks literally hover 0.933 m in open air in the 2F gallery/corridor (visually "
                "confirmed in probe_10); all 9 3F flush-mount ceiling lights float 24 mm below the mansard roof deck "
                "because AXO_F3_Structure has no interior ceiling slab (0 m2 AXO_Int_CeilingPlaster, also causing a "
                "dark hairline wall-ceiling gap in int_11/int_12); and 9 wall art/chalkboard frames sit 20-56 mm off walls."
            ),
            "required_fix": (
                "Mount the two floating 2F Red Carnation artworks cleanly onto real walls (or remove if no wall exists), "
                "snap all wall frames/chalkboards flush (<= 5 mm) to wall surfaces, add a complete AXO_Int_CeilingPlaster "
                "3F ceiling slab at z=9.92 m with flush-mounted ceiling lights, and verify 0 floating groups > 18 mm."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "critical",
            "scope": "interior",
            "location": "1F Grand Foyer Stairwell Ceiling (~(1.5, -5.0, 3.45)); 2F/3F Stairwells & Landings (probe_04, probe_09, probe_10)",
            "summary": "Unframed stairwell ceiling cavity, exposed zig-zag stair undersides, unsupported floating 2F->3F landing, and missing guardrails.",
            "details": (
                "In 1F Grand Foyer (probe_04), the upper flight penetrates an unfinished rectangular ceiling cut exposing "
                "a dark hollow floor-slab cavity and hangs over the foyer with an exposed stepped underside; on 2F "
                "(probe_10), the 2F->3F mid-landing slab hovers in mid-air with zero wall or post support; open floor "
                "stairwell cutouts on 2F and 3F lack continuous perimeter guardrails (probe_09, probe_10); and the rear "
                "1F->2F stair lacks a handrail on its open Rec Lounge edge (cutaway_f1) and terminates abruptly at 2F."
            ),
            "required_fix": (
                "Trim all stairwell ceiling cutouts with solid drywall fascia headers closing the floor-slab cavity, "
                "enclose stair undersides with smooth sloped drywall soffits and wood stringers, support every mid-"
                "landing on proper framed walls/columns, and install code-height guardrails/balustrades around every "
                "open stairwell drop-off on 1F, 2F, and 3F."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "major",
            "scope": "interior",
            "location": "1F Commercial Kitchen (LT_1F_Kit_W (7.41, 7.03) to LT_1F_Kit_E (10.87, 10.64); probe_03, int_06)",
            "summary": "Commercial refrigerator blocks ~50% of rear exterior window; monolith cabinetless counters; flat un-recessed sink plate.",
            "details": (
                "The double stainless refrigerator box sits directly across the left half of the NE rear exterior window "
                "with zero door seams/louvers and two thin vertical rods; the right counter and center prep island are "
                "featureless seamless stainless monoliths with zero cabinet doors, drawers, oven door, toe-kick, or "
                "undershelves; the 'prep sink' is a flat raised white plate sitting on top of the counter; the range "
                "hood is a plain upside-down box; walls lack tile backsplash and baseboards."
            ),
            "required_fix": (
                "Move the commercial double-door refrigerator clear of the window and detail recessed doors/gaskets/"
                "handles/top compressor grille; model recessed 3D double-basin commercial sink with gooseneck faucet; "
                "add stainless cabinet doors/drawers/oven door/burner grates/baffle-filter range hood/open-leg prep "
                "island with undershelf; add subway-tile backsplash and quarry-tile cove baseboards."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "major",
            "scope": "interior",
            "location": "2F & 3F Carnation Bathrooms (LT_2F_Carn_N/S (-2.41, 6.74)..(-0.25, 4.66), LT_3F_Bath (-1.54, 5.48); probe_06, int_09)",
            "summary": "Featureless solid-box vanity with flat un-recessed sinks and completely fixtureless shower stalls.",
            "details": (
                "The bathroom vanity is a plain white cube with zero cabinet doors, drawers, pulls, or toe-kick, topped "
                "by flat white rectangular slabs instead of recessed sink basins; the subway-tile shower stalls contain "
                "zero showerheads, mixer valves, drains, shower curtain rods/curtains, or glass doors; toilet stalls "
                "lack top headrails; walls lack baseboards."
            ),
            "required_fix": (
                "Carve true recessed undermount sink basins into the quartz vanity top, add shaker cabinet doors/drawers/"
                "brass pulls and toe-kick, install full shower fixtures (chrome showerheads, mixer handles, drains, and "
                "curtain rods with linen curtains or glass doors), add stall headrails, and add ceramic baseboards."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "major",
            "scope": "interior",
            "location": "1F Living Bay (probe_05), 2F Corridor Pillar (probe_10), 1F Chapter Library (int_05), 1F Rec Lounge, 2F Gallery, All 3F Floors",
            "summary": "Raw exterior red brick exposed inside rooms, wall plaster used as 3F floor, missing baseboards, and Library crown gap.",
            "details": (
                "Exterior red brick is exposed inside the 1F Formal Living front bay return wall (probe_05) and a 2F "
                "corridor/bedroom pillar (probe_10); AXO_F3_Structure assigns wall plaster (AXO_Int_CreamPlaster) to all "
                "3F floors; 2F Gallery (int_08) and 1F Rec Lounge (cutaway_f1) floors render blinding flat white; "
                "baseboards are missing across 3F rooms, 2F Gallery, Bathrooms, Kitchen, and 1F Living bay; and 1F "
                "Chapter Library shows a dark strip/gap along the top-left crown molding (int_05)."
            ),
            "required_fix": (
                "Line all interior faces of exterior walls/pilasters with cream drywall + continuous baseboards/crown "
                "molding; assign textured warm hardwood/carpet/tile floor materials to 3F floors, 2F Gallery, and 1F "
                "Rec Lounge; add baseboards to all rooms; close the 1F Chapter Library top-left ceiling/crown gap."
            ),
        },
        {
            "id": "R01-F07",
            "severity": "major",
            "scope": "interior",
            "location": "1F Formal Living (probe_05), 1F Rec Lounge (int_03), 2F Bedrooms & Empty Rooms (probe_09), 3F Hall & Laundry (probe_07, probe_08)",
            "summary": "Placeholder box piano/dressers/laundry bricks, Rec Lounge pendant occlusion, and barren/empty 2F & 3F spaces.",
            "details": (
                "1F Formal Living baby grand piano is a flat hexagonal dark box on 3 cylinders with no keyboard/lid/"
                "music desk/pedals/bench and SW fireplace firebox is empty black (probe_05, int_02); bedroom dressers "
                "are featureless beige cubes with zero drawers/pulls and stick-mounted mirrors (int_07, int_10); 3F "
                "Laundry folding table holds two giant solid pink/white brick blocks alongside plain washer cubes "
                "(probe_07, int_12); 1F Rec Lounge red billiard pendants directly block the chalkboard mural quote and "
                "the snack bar alcove is rectangular/empty instead of arched (int_03); potted plants are low-poly "
                "icospheres on sticks (int_08, probe_10); the ~160 m2 central 3F hall (probe_08), 2F right-center room, "
                "and 2F corner/NW bedrooms (SW_End, NE_End, upper NW in probe_09) are barren or missing beds/furniture."
            ),
            "required_fix": (
                "Detail the baby grand piano (88-key bed, open lid + prop, music desk, pedal lyre, bench) and light the "
                "SW parlor hearth; add drawer fronts/pulls/trim to all dressers and desks, draped blankets/pillows to "
                "beds, and realistic multi-leaf indoor plants; replace 3F laundry bricks with woven baskets/folded cloth "
                "and add washer controls/detergent shelves/utility sink; raise/reposition Rec Lounge billiard pendants "
                "clear of the chalkboard text and arch/equip the snack bar; fully furnish the 3F central lounge/hall "
                "and all empty/sparse 2F rooms."
            ),
        },
        {
            "id": "R01-F08",
            "severity": "minor",
            "scope": "interior",
            "location": "AXO_F2_Structure z=4.61 (4 handles); AXO_F3_Structure z=7.91 (1 handle)",
            "summary": "5 closed door-handle shells have inverted outward normals.",
            "details": (
                "Independent centroid-referenced signed-volume audit found 5 inverted closed 6-face shells (vol = -8e-06) "
                "at (-8.059, -12.45, 4.61), (-5.897, -11.836, 4.61), (12.072, 6.955, 4.61), (-7.865, 7.648, 4.61) in "
                "AXO_F2_Structure and (-8.35, 5.838, 7.91) in AXO_F3_Structure."
            ),
            "required_fix": (
                "Recalculate outward normals (bmesh.ops.recalc_face_normals) across all meshes and verify "
                "closed_shells_inverted == 0 at 1e-7 volume threshold."
            ),
        },
        {
            "id": "R01-F09",
            "severity": "minor",
            "scope": "exterior",
            "location": "NE Patio Outdoor Fireplace Back (probe_02, ext_06); 2F Portico Balcony (6.35, -5.96, 4.91); Front Shrubs (probe_01)",
            "summary": "Flat grey slab protrudes through back of outdoor stone fireplace; backless patio stools; fixed 2F balcony windows; blobby shrubs.",
            "details": (
                "A plain flat grey slab (rear firebox plate) pokes through the NE exterior stacked-stone back face of "
                "the patio fireplace (probe_02, ext_06); patio dining tables use backless square stools; the 2F front "
                "portico loggia has fixed 4-pane window mullions without a walkable French balcony door/threshold/handle; "
                "and front foundation boxwood shrubs read as low-poly icosphere blobs."
            ),
            "required_fix": (
                "Recess/cover the grey slab inside the outdoor fireplace masonry so the NE exterior back is clean "
                "continuous stacked stone, replace patio stools with wrought-iron patio dining chairs, convert the "
                "central 2F portico opening into a walkable French balcony door with threshold & brass hardware, and "
                "refine the foundation shrub foliage."
            ),
        },
    ]

    gates = {
        "fresh_open_blender_5_3": True,
        "sha256_verified": insp["asset_sha256"] == "6db3576f1a1be8fb0e44de513755afc2e4337224f501c90b1d51e49af67ffd39",
        "scene_collection_root_contract": (
            insp["scene_name"] == "Building_alpha_chi_omega_fid765"
            and "Asset_alpha_chi_omega_fid765" in insp["collections"]
            and "AssetRoot_alpha_chi_omega_fid765" in insp["root_objects"]
        ),
        "zero_massing_leaks": len(insp["massing_leaks"]) == 0,
        "zero_missing_or_unpacked_images": len(insp["unpacked_images"]) == 0 and len(insp["packed_images"]) == 12,
        "zero_stray_cameras_fonts_libraries": (
            insp["pre_render_cameras"] == 0 and insp["pre_render_fonts"] == 0 and insp["pre_render_libraries"] == 0
        ),
        "all_lights_invisible_to_camera": insp["invisible_lights"] == insp["light_count"],
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_mirrored_image_uvs": insp["image_uv_quads_mirrored"] == 0,
        "zero_sat_coplanar_4mm_6mm": (
            sum(insp["sat_4mm_sameN"].values()) == 0 and sum(insp["sat_6mm_sameN"].values()) == 0
        ),
        "zero_inverted_closed_shells": insp["closed_shells_inverted"] == 0,
        "zero_floating_groups_gt18mm": insp["floating_groups_gt18mm_count"] == 0,
        "zero_blocked_exterior_glazing_including_3f_dormers": (
            insp["glazing_and_3f_dormers"]["short_range_ext_blocked"] == 0
            and insp["glazing_and_3f_dormers"]["dormer_3f_blocked_by_solid_f3_wall"] == 0
            and insp["glazing_and_3f_dormers"]["dormer_3f_blocked_by_roof"] == 0
        ),
        "all_gates_pass": False,
    }

    result = {
        "building_id": "alpha_chi_omega_fid765",
        "revision": "revision_r01",
        "review_revision": "review_r01",
        "asset_path": "modular/buildings/alpha_chi_omega_fid765.blend",
        "asset_sha256": insp["asset_sha256"],
        "asset_bytes": insp["asset_bytes"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "reference_sources": [
                "audit/alpha_chi_omega_fid765/second_pass/sources/README.md",
                "audit/alpha_chi_omega_fid765/second_pass/sources/axo_real_front_crop.png",
                "audit/alpha_chi_omega_fid765/second_pass/sources/axo_2016_ext_crop.png",
                "audit/alpha_chi_omega_fid765/second_pass/sources/axo_2015_ext_crop.png",
                "audit/alpha_chi_omega_fid765/second_pass/sources/axo_2016_lounge_crop.png",
                "audit/alpha_chi_omega_fid765/second_pass/sources/axo_2016_dining_crop.png",
                "audit/alpha_chi_omega_fid765/second_pass/sources/esri_z20_aerial.png",
                "audit/alpha_chi_omega_fid765/second_pass/sources/esri_z20_gis_fid765_overlay.png",
            ],
            "independent_audit_report": "audit/alpha_chi_omega_fid765/second_pass/review_r01/inspection_report.json",
            "independent_audit_script": "audit/alpha_chi_omega_fid765/second_pass/review_r01/inspect_and_render.py",
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r01/renders_exterior/ext_01_front_se_hero.png",
                "revision_r01/renders_exterior/ext_02_sw_oblique_hero.png",
                "revision_r01/renders_exterior/ext_03_ne_oblique_patio.png",
                "revision_r01/renders_exterior/ext_04_nw_rear_golf.png",
                "revision_r01/renders_exterior/ext_05_sw_end_elev.png",
                "revision_r01/renders_exterior/ext_06_ne_end_elev.png",
                "revision_r01/renders_exterior/ext_07_closeup_portico_pediment.png",
                "revision_r01/renders_exterior/ext_08_closeup_rear_patio_fireplace.png",
                "revision_r01/renders_exterior/ext_09_aerial_oblique_se.png",
                "revision_r01/renders_exterior/ext_10_aerial_oblique_nw.png",
                "revision_r01/renders_exterior/ext_11_aerial_nadir_top.png",
            ],
            "builder_interior_renders": [
                "revision_r01/renders_interior/int_01_1f_grand_foyer.png",
                "revision_r01/renders_interior/int_02_1f_formal_living.png",
                "revision_r01/renders_interior/int_03_1f_rec_billiard_lounge.png",
                "revision_r01/renders_interior/int_04_1f_dining_room_patio.png",
                "revision_r01/renders_interior/int_05_1f_chapter_library.png",
                "revision_r01/renders_interior/int_06_1f_commercial_kitchen.png",
                "revision_r01/renders_interior/int_07_1f_house_director.png",
                "revision_r01/renders_interior/int_08_2f_gallery_balcony.png",
                "revision_r01/renders_interior/int_09_2f_carnation_bathroom.png",
                "revision_r01/renders_interior/int_10_2f_bedroom_suite.png",
                "revision_r01/renders_interior/int_11_3f_cold_air_dorm.png",
                "revision_r01/renders_interior/int_12_3f_laundry_room.png",
                "revision_r01/renders_interior/cutaway_f1.png",
                "revision_r01/renders_interior/cutaway_f2.png",
                "revision_r01/renders_interior/cutaway_f3.png",
            ],
            "independent_verification_probes": [
                "review_r01/renders/probe_01_ext_front_portico_hero.png",
                "review_r01/renders/probe_02_ext_rear_patio_fireplace.png",
                "review_r01/renders/probe_03_int_1f_kitchen_monolith_sink.png",
                "review_r01/renders/probe_04_int_1f_foyer_stair_ceiling_gap.png",
                "review_r01/renders/probe_05_int_1f_living_box_piano.png",
                "review_r01/renders/probe_06_int_2f_carnation_bath_fixtures.png",
                "review_r01/renders/probe_07_int_3f_laundry_bricks_windowless.png",
                "review_r01/renders/probe_08_int_3f_cutaway_walled_off_dormers.png",
                "review_r01/renders/probe_09_int_2f_cutaway_stairs_and_rooms.png",
                "review_r01/renders/probe_10_int_2f_floating_carnation_art.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "No published official architectural floorplan for 851 David Ross Rd exists; 2F/3F private suite room divisions are schematic-informed, while 1F public rooms and patio are grounded in 2016/2017 chapter renovation renderings and aerial imagery."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": False,
        "accepted": False,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={result['accepted']}")


if __name__ == "__main__":
    main()
