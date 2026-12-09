import datetime
import json
import os

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_house_301841331_735e92f/second_pass/review_r01"
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")

with open(REPORT_PATH, "r", encoding="utf-8") as f:
    report = json.load(f)

criteria = {
    "windows_openings_fenestration": {
        "score": 2.3,
        "max_score": 3.0,
        "notes": (
            "Faithful 4-4-2 / 4-2 / 2-4-2 recessed L3-L4 waffle-grid fenestration and NE 5-bay arched L1 dining arcade "
            "with 0/606 blocked exterior glazing. Deducted -0.7 because the exterior courtyard concrete stair side wall, "
            "landing column, and guardrail slash directly across the lower half of the L1 courtyard window and lower L2 window "
            "(r01_ext_05, r01_v_ext_02_courtyard_stair_window.png), and L3/L4 communal bathroom stall partitions rise directly "
            "across the frosted exterior windows (r01_int_12, r01_v_int_04_l3_bath_stalls_sinks.png)."
        ),
    },
    "signature_architecture_ornament": {
        "score": 2.0,
        "max_score": 2.5,
        "notes": (
            "Authentic Mid-Century Collegiate Modern / New Formalist L-shaped chapter house with horizontally-scored cream CMU "
            "stair towers, SE porte-cochere, NE cantilevered dining terrace balcony, and circular firepit patio. Deducted -0.5 for "
            "the detached floating crossbar and un-mitered apex on the SE bronze 'A' letter (Ext_Signage at uvz=(28.21,21.82,8.68), "
            "r01_v_ext_01_se_sign_shrubs.png), abrupt inward triangular notch/beak on the firepit seat wall opening (r01_ext_10), "
            "and cartoonish smooth-ball boxwoods / pure-white marshmallow hydrangea blob (r01_ext_01, 02, 08)."
        ),
    },
    "proportions_roof_silhouette": {
        "score": 1.9,
        "max_score": 2.0,
        "notes": (
            "Accurate 4-story footprint/massing (43.7m x 31.4m x 14.9m), crisp stair tower dark-bronze crown bands, and faithful "
            "charcoal EPDM roof with 4+3 condenser bank, central RTU, and roof curbs matching Bing Bird's Eye z21. "
            "Deducted -0.1 for firepit seat-wall opening geometry pinch and courtyard stair massing clash with L1 fenestration."
        ),
    },
    "materials_color_depth": {
        "score": 1.3,
        "max_score": 1.5,
        "notes": (
            "Clean 59-material PBR library (0 flat 2-node shaders, 10/10 packed RGBA textures) with convincing scored cream CMU "
            "and dark bronze contrast. Deducted -0.2 for plasticky smooth-blob shrubbery/hydrangea shaders and chalky low-contrast "
            "precast concrete on the courtyard stair."
        ),
    },
    "whole_building_consistency": {
        "score": 0.9,
        "max_score": 1.0,
        "notes": (
            "Cohesive 4-sided mid-century architectural language with 0/0/0 BVH SAT overlaps and 0 inverted shells. "
            "Deducted -0.1 for floating Ext_Signage geometry and courtyard stair-to-facade fenestration collision."
        ),
    },
}

interior_criteria = {
    "architectural_layout_circulation_fidelity": {
        "score": 1.3,
        "max_score": 2.5,
        "notes": (
            "Sound 4-level programmatic zoning (L1 dining/kitchen/foyer/study; L2 living/sunroom/library/terrace; L3-L4 bedrooms/"
            "communal baths/study lounges). Deducted -1.2 for: (1) missing partition wall & door on BOTH L3 and L4 between the "
            "SW Landing Study Lounge and adjacent 2-bed sorority bedroom, leaving beds exposed inside the public stair lounge "
            "(r01_cut_03, r01_cut_04); (2) zero door leaves, hardware, or room plaques on any L3/L4 bedroom corridor opening "
            "(r01_int_10, r01_v_int_03); (3) unsupported floating central stair mid-landing crossing courtyard glazing with zero "
            "perimeter guardrail (r01_int_07, r01_v_int_01); and (4) L3/L4 bathroom stalls crossing exterior windows (r01_v_int_04)."
        ),
    },
    "furnishings_fixtures_equipment_realism": {
        "score": 1.1,
        "max_score": 2.5,
        "notes": (
            "Deducted -1.4 because hero appliances, fixtures, and furnishings read as coarse placeholder blocks: "
            "L1 commercial kitchen featureless grey range box with 6 black bricks, bare T-box hood, un-hollowed flat black sink slabs "
            "sitting on top of a solid counter, and bare cylinder stockpot (r01_int_03, r01_v_int_02); L3/L4 bath un-hollowed flat "
            "white puck sinks on a blank vanity box and bare stall panels without headrails/hardware (r01_v_int_04); L2 sunroom "
            "angular blocky L-box piano with uncut solid keyboard, firebox-less corrugated marble mantel block, and rigid flat-plank "
            "draperies (r01_int_05, 06); cube sofas with upright brick pillows, 2-plank stick chairs, doorless box wardrobes, slab beds, "
            "and bare dining tables across L1-L4 (r01_int_01, 02, 08, 09, 11, r01_v_int_03)."
        ),
    },
    "materials_lighting_trim_signage": {
        "score": 1.3,
        "max_score": 2.0,
        "notes": (
            "79/79 invisible native Cycles AREA lights, 0 flat 2-node shaders, 0 mirrored art UVs, warm natural illumination. "
            "Deducted -0.7 for exposed raw exterior CMU strip inside the SE Entry Vestibule glass threshold (r01_int_04) and raw "
            "interior CMU walls visible in background rooms/mirrors (r01_v_int_01, r01_v_int_04), blank L3/L4 corridors without room "
            "plaques/sconces/art (r01_int_10), and overly coarse corrugated wood striping on treads/wardrobes."
        ),
    },
    "zero_clipping_floating_errors": {
        "score": 0.7,
        "max_score": 1.5,
        "notes": (
            "Passes 0/0/0 BVH SAT (4mm & 6mm), 0/6540 inverted closed shells, 0 non-manifold edges, 0 sky leaks. "
            "Deducted -0.8 for 132 truly floating disconnected components (>18mm) in Int_Artwork wall-offset frames/panels, "
            "Int_Stairs_Railings, Int_Furnishings, and Ext_Signage, plus intersecting/spearing handrail tips and unsupported "
            "floating mid-landing on the central grand staircase (r01_v_int_01_floating_stair_landing.png)."
        ),
    },
    "cutaway_room_by_room_polish": {
        "score": 1.0,
        "max_score": 1.5,
        "notes": (
            "Clean 4-level architectural cutaways (r01_cut_01..04) demonstrate complete programmatic coverage. Deducted -0.5 because "
            "r01_cut_03 and r01_cut_04 expose the missing L3/L4 bedroom-to-lounge walls, and close-up interiors suffer from bare "
            "consoles, doorless corridors, and blocky placeholder assets."
        ),
    },
}

ext_score = round(sum(c["score"] for c in criteria.values()), 2)
int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
overall_score = round((ext_score + int_score) / 2.0, 2)

findings = [
    {
        "id": "R01-F01",
        "severity": "critical",
        "scope": "exterior_and_interior",
        "title": "132 truly floating components (>18 mm) including detached SE 'A' crossbar and wall-offset artwork",
        "location": "Ext_Signage uvz=(28.21, 21.82, 8.68); Int_Artwork across L1-L4; Int_Furnishings L1 kitchen uvz=(0.8-2.6, 18.8-22.7); Int_Stairs_Railings SW tower uvz=(3.96, 1.2-1.9)",
        "evidence": [
            "review_r01/inspection_report.json (truly_floating_18mm_count=132)",
            "review_r01/renders/r01_v_ext_01_se_sign_shrubs.png",
            "revision_r01/renders/r01_ext_03_se_entry_closeup.png",
        ],
        "required_fix": (
            "Attach the 'A' crossbar cleanly between both diagonal legs and close the top apex cleanly; add brushed-bronze wall-mount "
            "standoffs connecting every letter and plaque in Ext_Signage to the facade wall. Seat all Int_Artwork frames/backplates "
            "flush against interior drywall (<=2 mm gap), ground/attach all floating kitchen/furnishing pieces and SW stair tower "
            "components so fresh-open BVH contact-graph floating count is literally 0 at 18 mm."
        ),
    },
    {
        "id": "R01-F02",
        "severity": "critical",
        "scope": "interior",
        "title": "Missing partition wall and door between L3 & L4 Landing Study Lounge and SW corner 2-bed bedroom",
        "location": "L3 (z=6.9-10.2m) & L4 (z=10.2-13.5m) SW wing between central stair study lounge and 2-bed sorority bedroom",
        "evidence": [
            "revision_r01/renders/r01_cut_03_level3_full_plan.png",
            "revision_r01/renders/r01_cut_04_level4_full_plan.png",
        ],
        "required_fix": (
            "Add full-height insulated drywall partition walls (with baseboards and crown trim) separating the SW 2-bed bedroom "
            "from the L3 and L4 Landing Study Lounges on both floors, with properly framed solid-core swinging oak bedroom doors "
            "opening off the corridor."
        ),
    },
    {
        "id": "R01-F03",
        "severity": "critical",
        "scope": "interior",
        "title": "Central floating grand staircase mid-landing unsupported across courtyard glazing, missing guardrail, and spearing/crossing handrails",
        "location": "Central Atrium Floating Staircase L1-L4 (uvz approx u=14.0-16.8, v=13.5-17.5)",
        "evidence": [
            "review_r01/renders/r01_v_int_01_floating_stair_landing.png",
            "revision_r01/renders/r01_int_07_l2_grand_floating_stair.png",
        ],
        "required_fix": (
            "Support the mid-landing slab structurally with concealed/exposed dark-steel header beams/posts tied cleanly into the "
            "side wall piers (never hovering loose across the window pane), install a continuous code-compliant wrought-iron/oak "
            "balustrade around the entire open landing drop-off perimeter, and cleanly miter/terminate all sloped handrails into "
            "vertical end posts/returns with zero floating spear tips or crossing collisions."
        ),
    },
    {
        "id": "R01-F04",
        "severity": "major",
        "scope": "exterior",
        "title": "Courtyard exterior concrete grand staircase slashes diagonally across L1 glazing and lower L2 window",
        "location": "Inner SE/SW L-courtyard facade (Ext_Site_Patio_Stairs & Ext_Glazing_Glass/Frames)",
        "evidence": [
            "review_r01/renders/r01_v_ext_02_courtyard_stair_window.png",
            "revision_r01/renders/r01_ext_05_courtyard_stairs_closeup.png",
        ],
        "required_fix": (
            "Re-coordinate the courtyard stair placement/stringer profile and adjacent L1/L2 courtyard window bays so the solid "
            "concrete stair wall, under-landing column, and steel railing do not slash diagonally across any L1 or L2 window pane."
        ),
    },
    {
        "id": "R01-F05",
        "severity": "major",
        "scope": "exterior",
        "title": "Cartoonish smooth-blob boxwoods/hydrangea and pinched triangular notch on circular firepit seat wall",
        "location": "SE porte-cochere & NE dining terrace patio / circular firepit (u=24-31, v=22-34, z=0-1.5m)",
        "evidence": [
            "revision_r01/renders/r01_ext_01_east_hero.png",
            "revision_r01/renders/r01_ext_02_ne_arcade_patio.png",
            "revision_r01/renders/r01_ext_08_terrace_firepit_closeup.png",
            "revision_r01/renders/r01_ext_10_topdown_roof_plan.png",
        ],
        "required_fix": (
            "Replace smooth spherical boxwoods and the oversized pure-white marshmallow hydrangea blob with layered multi-cluster "
            "leafy foliage shrubs and textured blossom clusters set in dark-mulch planter beds. Rebuild the circular firepit "
            "limestone seat wall as a clean uniform-thickness arc with proper squared end caps eliminating the inward triangular notch."
        ),
    },
    {
        "id": "R01-F06",
        "severity": "major",
        "scope": "interior",
        "title": "L1 Commercial Kitchen appliances, hood, sinks, and stockpot are featureless placeholder blocks",
        "location": "L1 Commercial Kitchen (NW corner, u=0.5-6.0, v=18.5-24.5, z=0.0-3.5m)",
        "evidence": [
            "review_r01/renders/r01_v_int_02_kitchen_blocks.png",
            "revision_r01/renders/r01_int_03_l1_commercial_kitchen.png",
        ],
        "required_fix": (
            "Detail the commercial 6-burner range with stainless oven door frames/handles, recessed control fascia with red/chrome "
            "burner knobs, cast-iron spider grates, and stainless backsplash/high-shelf; detail the exhaust hood with recessed angled "
            "baffle grease filters and under-hood vapor-tight lights; carve true recessed stainless double/3-comp sink basins into the "
            "window counter (not flat black slabs on top) with commercial gooseneck pre-rinse faucet and open under-shelf legs; "
            "replace the bare cylinder stockpot with a rimmed/handled stainless pot with lid plus cutting board/knife/utensil props "
            "and commercial wall shelving/reach-in cooler detail."
        ),
    },
    {
        "id": "R01-F07",
        "severity": "major",
        "scope": "interior",
        "title": "L3/L4 Communal Bathrooms have un-hollowed puck sinks, blank monolith vanity, bare stalls, and stall-window collision",
        "location": "L3 & L4 Communal Bathrooms (z=6.9-13.5m)",
        "evidence": [
            "review_r01/renders/r01_v_int_04_l3_bath_stalls_sinks.png",
            "revision_r01/renders/r01_int_12_l3_communal_bathroom.png",
        ],
        "required_fix": (
            "Carve true recessed undermount/oval porcelain sink bowls with chrome drains, curved faucets, and soap dispensers into "
            "a detailed vanity cabinet (framed doors/apron, recessed toe-kick, vanity light sconces, paper-towel dispenser, trash); "
            "add brushed-metal overhead headrails, hinges, latches, coat hooks, and ADA floor clearances to all toilet/shower stalls; "
            "re-bay the rear toilet stalls or exterior bathroom windows so no stall partition crosses in front of an exterior window."
        ),
    },
    {
        "id": "R01-F08",
        "severity": "major",
        "scope": "interior",
        "title": "L2 Sunroom piano, fireplace mantel, and window draperies read as rigid geometric blocks",
        "location": "L2 Formal Living Room & Piano Sunroom (z=3.6-6.9m)",
        "evidence": [
            "revision_r01/renders/r01_int_05_l2_formal_living.png",
            "revision_r01/renders/r01_int_06_l2_piano_sunroom.png",
        ],
        "required_fix": (
            "Rebuild the baby grand piano with an authentic S-curved rim, propped open lid + lid prop stick, music desk with sheet "
            "music, distinct white keys and raised black sharp keys, curved pedal lyre with 3 brass pedals, and tufted bench. "
            "Carve an actual recessed dark-brick/cast-iron firebox opening with stone hearth, wrought-iron grate, glowing logs/embers, "
            "and carved marble surround/mantel shelf (replacing the solid corrugated striped block). Replace rigid flat curtain planks "
            "with pleated/gathered fabric drapery panels hung on brass rods with finials."
        ),
    },
    {
        "id": "R01-F09",
        "severity": "major",
        "scope": "interior",
        "title": "Doorless L3/L4 corridors & bedrooms, blocky furniture/wardrobes across L1-L4, and exposed raw CMU strip in SE Entry Vestibule",
        "location": "L1 SE Entry Vestibule, L1 Dining/Study, L2 Living/Library, L3-L4 Corridors & Bedrooms",
        "evidence": [
            "revision_r01/renders/r01_int_01_l1_dining_hall.png",
            "revision_r01/renders/r01_int_02_l1_study_lounge.png",
            "revision_r01/renders/r01_int_04_l1_se_entry_vestibule.png",
            "revision_r01/renders/r01_int_08_l2_library.png",
            "revision_r01/renders/r01_int_10_l3_dorm_corridor.png",
            "revision_r01/renders/r01_int_11_l3_sorority_bedroom.png",
            "review_r01/renders/r01_v_int_03_l3_open_bedroom_lounge.png",
        ],
        "required_fix": (
            "Install paneled swinging oak doors with brass lever handles and room-number plaques (301-308, 401-408) on every L3/L4 "
            "bedroom doorway, plus corridor wall sconces and framed artwork. Upgrade rigid cube sofas/brick pillows, flat 2-plank "
            "stick chairs, bare slab mattresses/board duvets, and featureless box wardrobes into contoured cushioned furniture, "
            "tapered-leg chairs, paneled wardrobes with pulls/base plinths, layered bedding with soft pillows/throws, and dressed "
            "dining tables (place settings/centerpieces). Trim/furr over the raw exterior CMU masonry strip exposed at the SE Entry "
            "Vestibule interior glazing threshold (and interior CMU behind background rooms/mirrors) and add foyer floral/lamp props."
        ),
    },
]

gates = {
    "fresh_open_ok": True,
    "sha256_verified": bool(report["sha256_match"]),
    "scene_collection_root_ok": bool(report["scene_ok"] and report["collection_ok"] and report["root_ok"]),
    "zero_stray_or_unparented": len(report["stray_objects"]) == 0 and len(report["unparented_objects"]) == 0,
    "zero_cameras_and_fonts": len(report["cameras"]) == 0 and len(report["font_objects"]) == 0 and len(report["font_datablocks"]) == 0,
    "zero_external_or_unpacked_images": len(report["external_libraries"]) == 0 and report["unpacked_images_count"] == 0,
    "zero_visible_area_lights": len(report["bad_visible_lights"]) == 0,
    "zero_flat_2node_shaders": report["flat_2node_materials_count"] == 0,
    "zero_inverted_closed_shells": report["inverted_closed_shells"] == 0,
    "zero_non_manifold_edges": all(m["non_manifold_edges"] == 0 for m in report["mesh_inventory"]),
    "zero_sat_overlaps_4mm_6mm": (
        report["sat_overlaps_sameN_ge20cm2"]["diff_4mm"] == 0
        and report["sat_overlaps_sameN_ge20cm2"]["diff_6mm"] == 0
        and report["sat_overlaps_sameN_ge20cm2"]["xobj_4mm"] == 0
        and report["sat_overlaps_sameN_ge20cm2"]["xobj_6mm"] == 0
        and report["sat_overlaps_sameN_ge20cm2"]["sobj_4mm"] == 0
        and report["sat_overlaps_sameN_ge20cm2"]["sobj_6mm"] == 0
    ),
    "zero_truly_floating_18mm": report["truly_floating_18mm_count"] == 0,
    "zero_blocked_exterior_glazing": report["blocked_exterior_glazing_count"] == 0,
    "zero_mirrored_art_uvs": report["mirrored_art_count"] == 0,
    "zero_direct_sky_leaks": report["direct_sky_leaks_count"] == 0,
    "exterior_10_0": ext_score == 10.0,
    "interior_10_0": int_score == 10.0,
}

result = {
    "building_id": "massing_house_301841331_735e92f",
    "building_name": "Alpha Phi (801 David Ross Rd, Purdue GIS FID 648 SOAF)",
    "queue_rank": "R200",
    "revision": "revision_r01",
    "asset_path": "modular/buildings/massing_house_301841331_735e92f.blend",
    "asset_sha256": report["blend_sha256"],
    "reviewer": "verifier-2 (Independent Visual Reviewer #2, Gemini)",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "score": overall_score,
    "exterior_score": ext_score,
    "interior_score": int_score,
    "max_score": 10.0,
    "criteria": criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "sources_inspected": [
            "audit/massing_house_301841331_735e92f/second_pass/sources/hplegacy_alpha_phi_exterior.png",
            "audit/massing_house_301841331_735e92f/second_pass/sources/panhellenic_alphaphi_02.jpg",
            "audit/massing_house_301841331_735e92f/second_pass/sources/bing_birdseye_z21_south_looking_north.jpg",
            "audit/massing_house_301841331_735e92f/second_pass/sources/bing_birdseye_z21_north_looking_south.jpg",
            "audit/massing_house_301841331_735e92f/second_pass/sources/bing_birdseye_z21_east_looking_west.jpg",
            "audit/massing_house_301841331_735e92f/second_pass/sources/esri_z20_gis_overlay.png",
            "research/second_pass/buildings/massing_house_301841331_735e92f/README.md",
        ],
        "inspection_report": "audit/massing_house_301841331_735e92f/second_pass/review_r01/inspection_report.json",
        "mesh_stats": {
            "mesh_count": report["mesh_count"],
            "total_verts": report["total_verts"],
            "total_faces": report["total_faces"],
            "total_closed_shells": report["total_closed_shells"],
            "light_count": report["light_count"],
            "packed_images_count": report["packed_images_count"],
            "total_materials": report["total_materials"],
            "bounds_world_m": report["bounds_world_m"],
        },
        "technical_audit_summary": {
            "sat_overlaps_sameN_ge20cm2": report["sat_overlaps_sameN_ge20cm2"],
            "inverted_closed_shells": report["inverted_closed_shells"],
            "truly_floating_18mm_count": report["truly_floating_18mm_count"],
            "blocked_exterior_glazing_count": report["blocked_exterior_glazing_count"],
            "mirrored_art_count": report["mirrored_art_count"],
            "direct_sky_leaks_count": report["direct_sky_leaks_count"],
            "flat_2node_materials_count": report["flat_2node_materials_count"],
            "bad_visible_lights_count": len(report["bad_visible_lights"]),
            "unpacked_images_count": report["unpacked_images_count"],
        },
    },
    "reviewed_views": [
        "revision_r01/renders/r01_ext_01_east_hero.png",
        "revision_r01/renders/r01_ext_02_ne_arcade_patio.png",
        "revision_r01/renders/r01_ext_03_se_entry_closeup.png",
        "revision_r01/renders/r01_ext_04_north_dining_arcade.png",
        "revision_r01/renders/r01_ext_05_courtyard_stairs_closeup.png",
        "revision_r01/renders/r01_ext_06_west_rear_waffle.png",
        "revision_r01/renders/r01_ext_07_sw_tower_oblique.png",
        "revision_r01/renders/r01_ext_08_terrace_firepit_closeup.png",
        "revision_r01/renders/r01_ext_09_south_courtyard_hero.png",
        "revision_r01/renders/r01_ext_10_topdown_roof_plan.png",
        "revision_r01/renders/r01_int_01_l1_dining_hall.png",
        "revision_r01/renders/r01_int_02_l1_study_lounge.png",
        "revision_r01/renders/r01_int_03_l1_commercial_kitchen.png",
        "revision_r01/renders/r01_int_04_l1_se_entry_vestibule.png",
        "revision_r01/renders/r01_int_05_l2_formal_living.png",
        "revision_r01/renders/r01_int_06_l2_piano_sunroom.png",
        "revision_r01/renders/r01_int_07_l2_grand_floating_stair.png",
        "revision_r01/renders/r01_int_08_l2_library.png",
        "revision_r01/renders/r01_int_09_l3_landing_study.png",
        "revision_r01/renders/r01_int_10_l3_dorm_corridor.png",
        "revision_r01/renders/r01_int_11_l3_sorority_bedroom.png",
        "revision_r01/renders/r01_int_12_l3_communal_bathroom.png",
        "revision_r01/renders/r01_cut_01_level1_full_plan.png",
        "revision_r01/renders/r01_cut_02_level2_full_plan.png",
        "revision_r01/renders/r01_cut_03_level3_full_plan.png",
        "revision_r01/renders/r01_cut_04_level4_full_plan.png",
        "review_r01/renders/r01_v_ext_01_se_sign_shrubs.png",
        "review_r01/renders/r01_v_ext_02_courtyard_stair_window.png",
        "review_r01/renders/r01_v_int_01_floating_stair_landing.png",
        "review_r01/renders/r01_v_int_02_kitchen_blocks.png",
        "review_r01/renders/r01_v_int_03_l3_open_bedroom_lounge.png",
        "review_r01/renders/r01_v_int_04_l3_bath_stalls_sinks.png",
    ],
    "findings": findings,
    "uncertainties": [
        "No public interior architectural blueprints are available for 801 David Ross Rd; interior layout grading relies on architectural code compliance, coherent room enclosure, and residential sorority chapter house realism informed by Panhellenic/HP Legacy photos."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": bool(ext_score == 10.0 and int_score == 10.0 and all(gates.values())),
}

with open(RESULT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={result['accepted']}")
