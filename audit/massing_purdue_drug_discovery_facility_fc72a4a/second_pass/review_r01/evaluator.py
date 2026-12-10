#!/usr/bin/env python3
"""Independent Review r01 Evaluator for R132 Purdue Drug Discovery Facility (massing_purdue_drug_discovery_facility_fc72a4a)."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r", encoding="utf-8") as f:
        insp = json.load(f)

    assert insp["sha256"] == "f5184c725f3082f29e57dfff2be32141672204a7d89c0fd9acf578698005b4a9", (
        f"Unexpected SHA-256: {insp['sha256']}"
    )

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_matches_metadata": insp["sha256"] == "f5184c725f3082f29e57dfff2be32141672204a7d89c0fd9acf578698005b4a9",
        "scene_collection_root_contract_ok": (
            insp["scene_name"] == "Building_massing_purdue_drug_discovery_facility_fc72a4a"
            and insp["all_scenes"] == ["Building_massing_purdue_drug_discovery_facility_fc72a4a"]
            and insp["collections"] == ["Asset_massing_purdue_drug_discovery_facility_fc72a4a"]
            and insp["root_exists"] is True
            and len(insp["unparented_objects"]) == 0
        ),
        "zero_stray_cameras_fonts_curves_libs": (
            insp["cameras_count"] == 0
            and insp["fonts_count"] == 0
            and insp["curves_count"] == 0
            and insp["libraries_count"] == 0
        ),
        "all_textures_packed_rgba_portable": (
            insp["packed_images_count"] == 4
            and len(insp["unpacked_images"]) == 0
            and len(insp["broken_images"]) == 0
            and len(insp["non_empty_image_paths"]) == 0
        ),
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_obj_coord_tex_brick": len(insp["obj_coord_tex_brick"]) == 0,
        "zero_visible_area_lights": len(insp["visible_lights"]) == 0,
        "zero_inverted_closed_shells": insp["inverted_closed_shells"] == 0,
        "zero_non_manifold_edges": insp["non_manifold_edges"] == 0,
        "zero_mirrored_image_tex_panels": insp["mirrored_img_uvs_count"] == 0,
        "zero_sat_4mm_overlaps": sum(insp["sat_4mm"].values()) == 0,
        "zero_sat_6mm_overlaps": sum(insp["sat_6mm"].values()) == 0,
        "zero_floating_gt_18mm": insp["floating_gt_18mm_count"] == 0,
        "zero_blocked_exterior_glazing": (
            insp["blocked_glazing_structural_count"] == 0
            and insp["window_blocked_by_furniture_count"] == 0
        ),
        "zero_direct_sky_leaks": insp["sky_leaks_count"] == 0,
    }

    criteria = {
        "windows_openings": {
            "score": 2.8,
            "max": 3.0,
            "notes": (
                "Authentic BSA 4-lite recessed lab windows w/ dual frosted upper transoms, 9-blade SW Commons "
                "sunshade curtainwall, South precast stair glazing slot, South Core 3-lite clerestory ribbons, and "
                "independently verified 0/1,216 blocked exterior glazing panes. Deducted -0.2 for plain featureless "
                "SE receiving doors lacking frames/hardware (r01_ext_05), overly small/narrow North stair egress door "
                "(r01_ext_06), and interior perimeter window openings exposing raw exterior brick jambs (R01-F01)."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Spot-on BSA LifeStructures 2014 Drug Discovery landmark matching P01, P02, P05, and A01: asymmetric "
                "L-shaped V-butterfly champagne ACM roof canopy, 5 monumental cream precast structural piers w/ "
                "twin-blade capitals, F3 outdoor terrace w/ frameless glass rail, F4 glazed clerestory monitor, West "
                "tie-rod suspended glass canopy, South Precast Stair Tower, SE 1-story receiving wing, NW projecting "
                "block, West basement areaway, and central vertically ribbed mechanical penthouse w/ 4 Strobic stacks."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact +1.391692 deg GIS orientation, calibrated height bounds Z=[0.000, 20.280] m, and dead-on "
                "planimetric match to A01 leaf-off ortho & D1 LiDAR heightmap (r01_ext_07)."
            ),
        },
        "materials_color_depth": {
            "score": 1.2,
            "max": 1.5,
            "notes": (
                "Strong variegated red-brown brick, limestone precast, champagne ACM, white ribbed penthouse, 0/59 "
                "flat 2-node shaders, 0 Object-coord TexBrick, and 4/4 portable packed RGBA textures. Deducted -0.3 "
                "for heavy splotchy/mottled noise on brushed anodized aluminum and stainless steel materials that "
                "reads like dirty galvanized zinc across mullions, canopies, elevator doors & hardware (R01-F05)."
            ),
        },
        "whole_building_consistency": {
            "score": 0.9,
            "max": 1.0,
            "notes": (
                "Clean scene/collection/root contract and literal zeroes on SAT 4/6mm, inverted shells, BFS floating "
                ">18 mm, blocked glazing, sky leaks & mirrored UVs; -0.1 for 446 non-manifold edges on 41 open "
                "non-closed islands and exposed brick jambs inside perimeter window reveals (R01-F01)."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation": {
            "score": 1.8,
            "max": 2.5,
            "notes": (
                "Faithful BSA PLAN1/PLAN2 floor zoning across F1-F3 (SW double-height Commons Atrium, F2 Mezzanine, "
                "Reception Lobby, F1 Main Conference w/ frosted-stripe Movable Glass Wall, 3 floors of open wet labs "
                "& perimeter PI offices, ADA restrooms, SE elevator, N/S stairwells). Deducted -0.7 for: (1) raw "
                "exterior red brick exposed along vertical window reveals + dark sill cracks in PI Offices & SE/NW "
                "Conference Rooms (r01_v_int_05, r01_int_06, R01-F01); (2) South Stairwell pitch-black unlit upper "
                "wall/ceiling void chasm above white drywall liner (r01_int_09, R01-F02); (3) pitch-dark unlit SE "
                "Elevator Lobby foreground (r01_int_08, R01-F02); (4) empty unfurnished SE Receiving/Mail & service rooms."
            ),
        },
        "furnishings_fixtures_realism": {
            "score": 1.0,
            "max": 2.5,
            "notes": (
                "Good wet-lab drawer banks, drying pegboards w/ 15 pegs, and hollowed epoxy sinks. Deducted -1.5 for: "
                "(1) giant rectangular notch cut straight through the front facade of every ADA Restroom vanity "
                "cabinet exposing the sink basin underside + doorless open-front toilet stalls + faceted 8-sided "
                "cone toilet bowls w/ slab tank & no seat/flush valve (r01_v_int_04, R01-F03); (2) razor-sharp 90-deg "
                "un-beveled slab club armchairs in Commons Atrium & angular 12-seg polygon halo rings (r01_v_int_01), "
                "flat L-bracket conference chairs on solid hexagonal grey pucks & blank grey slab AV podium blocking "
                "TV (r01_v_int_02, r01_v_int_05), open exposed sink underside notch & blank doorless fume-hood bases "
                "+ 8-sided cone/cylinder glassware & blank white instrument boxes in wet labs (r01_v_int_03, r01_int_04, "
                "R01-F04); (3) bare sterile PI Offices & SE/NW Conference Rooms containing only 1 plain desk, thick slab "
                "monitor & L-bracket chair (r01_int_06, r01_v_int_05, R01-F06)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.0,
            "max": 2.0,
            "notes": (
                "Crisp gold-framed Purdue Drug Discovery Lobby plaque (r01_int_02), frosted-stripe Movable Glass Wall, "
                "74/74 invisible AREA lights, 0 flat shaders, 0 mirrored UVs. Deducted -1.0 for: (1) UV atlas bleed on "
                "ALL chemical fume-hood FLAMMABLE placards where the green SAFETY SHOWER banner slices across the "
                "bottom of FLAMMABLE / KEEP FIRE AWAY (r01_v_int_03, R01-F05); (2) right-edge text clipping on F1 Main "
                "Conference 85-inch TV ('HTS A...' cut off) + podium monitor blocking bottom center (r01_v_int_02, "
                "R01-F05); (3) blotchy galvanized-zinc mottled noise across anodized aluminum & stainless steel "
                "(elevator doors, mullions, mirror frames, stall pilasters, pegboards, table legs, R01-F05); (4) unlit "
                "pitch-dark SE Elevator Lobby & unlit elevator call buttons/floor indicator (r01_int_08, R01-F02)."
            ),
        },
        "zero_clipping_floating_purity": {
            "score": 1.4,
            "max": 1.5,
            "notes": (
                "Outstanding literal zeroes on exact BVH SAT (0/0/0 at 4 & 6 mm), inverted closed shells (0/7,505), "
                "component-graph BFS floating >18 mm from Z<=0.12 m (0/7,546), blocked glazing (0/1,216), and direct "
                "sky leaks (0/74). Deducted -0.1 for 446 non-manifold edges across 41 open non-closed islands."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.0,
            "max": 1.5,
            "notes": (
                "Clean uncropped 3-floor cutaways and strong double-height SW Commons Atrium composition; deducted -0.5 "
                "for bare sterile perimeter PI offices, unlit elevator lobby, dark stairwell void, and empty service rooms."
            ),
        },
    }

    ext_score = round(sum(v["score"] for v in criteria.values()), 2)
    int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)
    accepted = bool(ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

    findings = [
        {
            "id": "R01-F01",
            "severity": "critical",
            "scope": "exterior_and_interior",
            "location": "All Perimeter PI Office & SE/NW Conference Room Windows (r01_int_06, r01_v_int_05) + SE Receiving & North Egress Doors (r01_ext_05, r01_ext_06)",
            "summary": (
                "Raw exterior red brick is visibly exposed along the vertical interior window jamb reveals of perimeter "
                "PI Offices and SE/NW Conference Rooms, paired with a dark crack/gap along the entire interior window "
                "sill (r01_int_06_f1_pi_office.png, r01_v_int_05_f3_se_conf_brick_jamb.png). On the exterior, SE 1-story "
                "receiving steel doors lack frames/pulls/pushbars and the North stair egress door (r01_ext_06) appears "
                "undersized/narrow."
            ),
            "evidence": [
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_05_f3_se_conf_brick_jamb.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_int_06_f1_pi_office.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_ext_05_se_east_facade.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_ext_06_ne_north_penthouse.png",
            ],
            "required_fix": (
                "Wrap every interior perimeter window opening with full-depth warm drywall jamb/header returns and "
                "solid interior sills/aprons covering 100% of exterior brick and closing the dark sill crack. Add "
                "proper steel frames, center mullions, and pull hardware to SE receiving doors and size the North "
                "egress door to standard 2.15 m × 1.00 m height/width."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "critical",
            "scope": "interior",
            "location": "South Precast Fire Stairwell (r01_int_09) & F1-F3 SE Elevator Lobby (r01_int_08)",
            "summary": (
                "In the South Fire Stairwell (r01_int_09_south_stairwell.png), the white interior drywall liner stops "
                "short of the upper floor slab, leaving a gaping pitch-black unlit ceiling/wall void chasm directly "
                "above the stair landing and upper flight. In the SE Elevator Lobby (r01_int_08_f1_elevator_corridor.png), "
                "the entire foreground around the elevator doors is pitch-dark/unlit and the hall call panel & floor "
                "indicator lack illuminated buttons/digits."
            ),
            "evidence": [
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_int_09_south_stairwell.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_int_08_f1_elevator_corridor.png",
            ],
            "required_fix": (
                "Extend continuous white stairwell enclosure walls cleanly up to every floor slab/soffit across both "
                "North and South stairwells and add bright stairwell wall-pack/ceiling AREA lights so zero dark voids "
                "appear (verifying >=2.15 m door headroom on all landings). Add dedicated overhead LED troffers + "
                "invisible AREA lights in the F1-F3 SE Elevator Lobbies plus glowing green up/down call buttons and "
                "illuminated digital floor indicators."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "critical",
            "scope": "interior",
            "location": "F1-F3 Men's & Women's ADA Restrooms (r01_int_07, r01_v_int_04)",
            "summary": (
                "Every ADA Restroom oak vanity has a giant rectangular notch cut straight out of the front cabinet "
                "facade exposing the underside of the porcelain sink basin; toilet stalls are completely doorless "
                "(open fronts with zero stall doors or hinges); toilets use coarse 8-sided faceted cones with giant "
                "un-beveled slab tanks and no toilet seat ring or flush valve/lever."
            ),
            "evidence": [
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_04_f1_ada_restroom_notch.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_int_07_f1_ada_restroom.png",
            ],
            "required_fix": (
                "Close the front vanity cabinet facade completely with an ADA knee-clearance apron or framed cabinet "
                "doors (recessing the sink bowl strictly inside the cabinet interior with zero front cutout hole); "
                "add hinged privacy toilet stall doors w/ twin chrome barrel hinges & latches; upgrade toilets to "
                "smooth 24-seg contoured commercial porcelain bowls w/ seat rings, chrome flushometer valves (or "
                "beveled tanks w/ chrome levers) and properly wall-mounted side ADA grab bars & toilet paper dispensers."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "major",
            "scope": "interior",
            "location": "F1 SW Commons Atrium (r01_v_int_01), F1 Main Conference Room (r01_v_int_02), F1-F3 Wet Labs (r01_v_int_03, r01_int_04)",
            "summary": (
                "Hero seating and lab fixtures look overly blocky/low-poly compared to BSA primary photos P11-P15: "
                "Commons Atrium club armchairs are sharp 90-deg flat slab boxes and the 3 LED halo rings are angular "
                "12-segment polygons (compare smooth curved chairs & circular rings in P11); Conference Room chairs "
                "are flat 90-deg L-brackets on solid hexagonal grey pucks (compare 5-star caster chairs in P14) and "
                "the AV podium is a plain featureless grey box; Wet Lab island sink bowls sit exposed over an open "
                "cabinet cutout, fume-hood lower cabinets are blank doorless boxes (compare recessed steel doors & "
                "louvers in P15), reagent glassware is 8-sided cones/cylinders, and central instrument core devices "
                "are plain blank white cubes."
            ),
            "evidence": [
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_01_commons_atrium_chairs.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_02_f1_conference_tv_chairs.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_03_f1_lab_fume_placard.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_int_04_f1_wet_lab_benches.png",
            ],
            "required_fix": (
                "Upgrade Commons Atrium club armchairs with smooth convex profile=0.5 beveled cushions/arms & 2-tone "
                "fabric matching P11, and increase LED halo rings to 36-48 smooth segments; upgrade Conference & "
                "Office chairs to contoured beveled seats/backs on 5-spoke caster bases & detail the dark AV lectern "
                "(matching P14); enclose the Wet Lab epoxy sink aprons cleanly, add recessed steel cabinet doors, "
                "louvers & handles under every fume hood (matching P15), upgrade reagent flasks/beakers to smooth "
                "16-24 seg profiles, and detail the central HPLC/Mass-Spec & Biosafety Cabinet equipment."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "major",
            "scope": "exterior_and_interior",
            "location": "F1-F3 Fume-Hood FLAMMABLE Placards (r01_v_int_03), F1 Main Conference 85-inch TV (r01_v_int_02), and All Aluminum/Stainless Materials (r01_int_08, r01_v_int_01, r01_v_int_04, r01_v_int_05)",
            "summary": (
                "Texture UV/layout and metallic shader defects: (1) EVERY chemical fume-hood FLAMMABLE placard suffers "
                "from UV atlas bleed, slicing the top half of the green 'SAFETY SHOWER' banner into the bottom of "
                "'FLAMMABLE / KEEP FIRE AWAY' (r01_v_int_03); (2) F1 Main Conference Room 85-inch TV clips the right "
                "edge of its title ('LIGAND DOCKING & HTS A...') AND the AV podium monitor overlaps/blocks the bottom "
                "center of the TV (r01_v_int_02); (3) anodized aluminum and stainless steel shaders use heavy blotchy "
                "cloud noise that renders like mottled dirty galvanized zinc on elevator doors, mullions, mirror "
                "frames, stall pilasters, pegboards & table legs."
            ),
            "evidence": [
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_03_f1_lab_fume_placard.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_02_f1_conference_tv_chairs.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_int_08_f1_elevator_corridor.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_01_commons_atrium_chairs.png",
            ],
            "required_fix": (
                "Add clean padding margins & exact UV bounds on drug_posters_atlas.png (or dedicated FLAMMABLE/ACID "
                "decals) so zero neighboring atlas tiles bleed into any placard; fit the Conference TV title cleanly "
                "within safe margins and offset the AV podium to the left of the TV (matching P14) so the monitor "
                "never blocks the screen; replace the heavy blotchy noise on aluminum/stainless shaders with subtle "
                "fine directional anisotropic/stretched brushed-metal roughness variation."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "moderate",
            "scope": "interior",
            "location": "F1-F3 Perimeter PI Offices (r01_int_06), F2/F3 SE & NW Conference Rooms (r01_v_int_05), SE Receiving/Mail & Open Non-Manifold Edges (r01_cut_01..03)",
            "summary": (
                "All perimeter PI Offices and SE/NW Conference Rooms look sterile and bare (PI Offices hold only a "
                "single plain desk, thick slab monitor & L-chair with zero guest chairs, bookcases, file cabinets, "
                "lamps, keyboards, or wall whiteboards/art; SE Conference Rooms hold only a table & blocky chairs); "
                "SE Receiving/Mail and South service rooms are empty; and 41 open non-closed shells create 446 "
                "non-manifold edges."
            ),
            "evidence": [
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_int_06_f1_pi_office.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/renders/r01_v_int_05_f3_se_conf_brick_jamb.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/revision_r01/renders/r01_cut_01_floor1.png",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/inspection_report.json (non_manifold_edges=446)",
            ],
            "required_fix": (
                "Furnish perimeter PI Offices with stocked bookcases/credenzas, 2 guest chairs, keyboard/mouse/desk "
                "lamp, and framed wall whiteboard/art; add wall-mounted display/whiteboard & credenza to SE/NW "
                "Conference Rooms; add steel shelving/mailboxes & work table in SE Receiving/Mail; and close all 41 "
                "open single-sided shells into thin watertight solids so non_manifold_edges == 0."
            ),
        },
    ]

    result = {
        "building_id": "massing_purdue_drug_discovery_facility_fc72a4a",
        "building_name": "Purdue Drug Discovery Facility (DRUG, 720 Clinic Drive)",
        "revision": "revision_r01",
        "review_revision": "review_r01",
        "asset_path": "modular/buildings/massing_purdue_drug_discovery_facility_fc72a4a.blend",
        "asset_sha256": insp["sha256"],
        "asset_size_bytes": insp["size_bytes"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10.0,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "sources_inspected": [
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P01_bsa_n33_wnw_daylight_hero.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P02_bsa_n35_sw_dusk_atrium_south_core.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P05_d27_jul30_west_entry_closeup.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P08_purdue_2018_elevated_se_east_facade.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P09_purdue_2020_abe_drone_ne_penthouse.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/A01_igio_2023_3in_leafoff_ortho.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P11_bsa_n25_int_commons_north_glazing.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P12_bsa_n30_int_lab_east_window_abe.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P14_d27_jul30_int_conference_frosted_wall.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/P15_d27_imag0460_interior_commons.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/PLAN1_bsa_2011_first_floor_plan.jpg",
                "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/PLAN2_bsa_2011_second_floor_plan.jpg",
            ],
            "independent_audit_report": "audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/review_r01/inspection_report.json",
            "key_metrics": {
                "mesh_objects": insp["mesh_objects_count"],
                "verts": insp["total_verts"],
                "polys": insp["total_polys"],
                "tris": insp["total_tris"],
                "islands": insp["islands_total"],
                "closed_islands": insp["closed_islands"],
                "non_manifold_edges": insp["non_manifold_edges"],
                "lights": insp["lights_total"],
                "visible_lights": len(insp["visible_lights"]),
                "packed_rgba_images": insp["packed_images_count"],
                "non_empty_image_paths": len(insp["non_empty_image_paths"]),
                "materials": insp["materials_total"],
                "flat_2node_materials": len(insp["flat_2node_materials"]),
                "obj_coord_tex_brick": len(insp["obj_coord_tex_brick"]),
                "mirrored_img_uvs": insp["mirrored_img_uvs_count"],
                "sat_4mm": insp["sat_4mm"],
                "sat_6mm": insp["sat_6mm"],
                "inverted_closed_shells": insp["inverted_closed_shells"],
                "floating_gt_18mm": insp["floating_gt_18mm_count"],
                "exterior_panes_checked": insp["exterior_panes_checked"],
                "blocked_glazing_structural": insp["blocked_glazing_structural_count"],
                "window_blocked_by_furniture": insp["window_blocked_by_furniture_count"],
                "sky_leaks": insp["sky_leaks_count"],
            },
        },
        "reviewed_views": {
            "builder_exterior": [
                "revision_r01/renders/r01_ext_01_wnw_hero.png",
                "revision_r01/renders/r01_ext_02_sw_butterfly_hero.png",
                "revision_r01/renders/r01_ext_03_west_entry_closeup.png",
                "revision_r01/renders/r01_ext_04_south_clinic_dr.png",
                "revision_r01/renders/r01_ext_05_se_east_facade.png",
                "revision_r01/renders/r01_ext_06_ne_north_penthouse.png",
                "revision_r01/renders/r01_ext_07_aerial_nadir.png",
            ],
            "builder_interior": [
                "revision_r01/renders/r01_int_01_f1_commons_atrium.png",
                "revision_r01/renders/r01_int_02_f1_entry_reception.png",
                "revision_r01/renders/r01_int_03_f1_main_conference.png",
                "revision_r01/renders/r01_int_04_f1_wet_lab_benches.png",
                "revision_r01/renders/r01_int_05_f1_fume_hoods.png",
                "revision_r01/renders/r01_int_06_f1_pi_office.png",
                "revision_r01/renders/r01_int_07_f1_ada_restroom.png",
                "revision_r01/renders/r01_int_08_f1_elevator_corridor.png",
                "revision_r01/renders/r01_int_09_south_stairwell.png",
                "revision_r01/renders/r01_int_10_f2_mezzanine_gallery.png",
                "revision_r01/renders/r01_int_11_f3_se_conference.png",
                "revision_r01/renders/r01_cut_01_floor1.png",
                "revision_r01/renders/r01_cut_02_floor2.png",
                "revision_r01/renders/r01_cut_03_floor3.png",
            ],
            "independent_probes": [
                "review_r01/renders/r01_v_ext_01_sw_butterfly_hero.png",
                "review_r01/renders/r01_v_int_01_commons_atrium_chairs.png",
                "review_r01/renders/r01_v_int_02_f1_conference_tv_chairs.png",
                "review_r01/renders/r01_v_int_03_f1_lab_fume_placard.png",
                "review_r01/renders/r01_v_int_04_f1_ada_restroom_notch.png",
                "review_r01/renders/r01_v_int_05_f3_se_conf_brick_jamb.png",
            ],
        },
        "findings": findings,
        "uncertainties": [],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": "FAIL - requires revision_r02 resolving R01-F01..F06 (wrap perimeter window reveals & close sill cracks, seal South stairwell void & light SE Elevator Lobby, fix ADA vanity front notch + add stall doors & smooth toilets, upgrade boxy armchairs/conference chairs/halo rings/lab cabinets & equipment, fix FLAMMABLE atlas bleed + TV text clip + mottled aluminum/stainless shaders, furnish PI offices/conference/receiving rooms & close 41 non-manifold shells).",
        "accepted": accepted,
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"WROTE {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={accepted}")


if __name__ == "__main__":
    main()
