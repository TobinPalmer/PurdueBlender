#!/usr/bin/env python3
"""Independent second-pass visual & technical review evaluator for
R190 McCutcheon Hall (mccutcheon_hall), review_r01.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "mccutcheon_hall"
ASSET_PATH = REPO / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = REPO / "audit" / ASSET_ID / "second_pass" / "review_r01"
INSPECT_PATH = OUT_DIR / "inspection_report.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    assert ASSET_PATH.is_file(), f"Missing asset: {ASSET_PATH}"
    blend_sha = sha256_file(ASSET_PATH)
    inspect = json.loads(INSPECT_PATH.read_text(encoding="utf-8"))
    assert inspect["blend_sha256"] == blend_sha, "SHA mismatch vs inspection_report.json"

    criteria = {
        "windows_openings": {
            "score": 2.4,
            "max": 3.0,
            "notes": (
                "Exact 16-bay outer, 12-bay inner, and 1-bay centered end tower window/spandrel "
                "ribbons; authentic 8-panel 3D pierced precast concrete solar screen with bronze "
                "storefront behind; symmetrical NW/SW glazed entrance pavilions. Deducted -0.6 "
                "for chalky opaque Principled glass shaders (alpha=0.2-0.3, transmission=0.0, "
                "flat 2-node) making tower & East windows look like pale-grey paint instead of "
                "dark reflective glass (sv_01, sv_06), 462 limestone/gypsum tower frame SAT "
                "overlaps + 68 bronze mullion overlaps, and flat white NE louver rectangles "
                "(r01_v_ext_02)."
            ),
        },
        "signature_architecture": {
            "score": 2.3,
            "max": 2.5,
            "notes": (
                "Outstanding Walter Scholer mid-century architecture: 256-block 3D solar screen, "
                "twin limestone entrance pavilions w/ sloped handrails, asymmetric 3-part rooftop "
                "penthouses w/ open steel pergola & RTUs, Central Commons ribbed-metal penthouse, "
                "3D MCCUTCHEON HALL lettering, and two carved open-air inner courtyards. Deducted "
                "-0.2 for cartoonish pale-mint balloon spheres on entrance hedges & courtyard trees "
                "(ext_10, cut_01), 53 rooftop steel-frame SAT overlaps, and non-manifold 3D text signs."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 1.9,
            "max": 2.0,
            "notes": (
                "Exact Purdue GIS FID 57 footprint alignment (theta=+0.326 deg), 4-source verified "
                "21.32m tower roofs & 25.95m penthouses, stepped East service wings, and 0 inverted "
                "closed shells across 41,877 closed manifold shells. Deducted -0.1 for minor roof "
                "EPDM/gypsum and East limestone base SAT overlaps."
            ),
        },
        "materials_color_depth": {
            "score": 1.1,
            "max": 1.5,
            "notes": (
                "19/19 packed RGBA textures (0 unpacked/external links) with warm Purdue brick, "
                "Indiana limestone ashlar, slate-blue porcelain spandrels, and precast concrete. "
                "Deducted -0.4 for 2 flat 2-node opaque milky glass shaders (MCUT_Exterior_Glass, "
                "MCUT_Clear_Storefront_Glass), flat white East NE louvers & garage door, and "
                "plastic-looking pale-mint balloon foliage."
            ),
        },
        "whole_building_consistency": {
            "score": 0.9,
            "max": 1.0,
            "notes": (
                "Clean Building_/Asset_/AssetRoot_ contract with 0 stray/unparented/cameras/fonts/"
                "libs/massing leaks; -0.1 because 80/80 AREA lights remain camera/glossy/transmission "
                "visible, casting bright white square glare into exterior window & lobby glass."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 2.0,
            "max": 2.5,
            "notes": (
                "Complete Commons zoning + all 8 floors of both towers (double dorm rooms, 16 "
                "community restrooms, 4 elevator banks, 4 fire stairwells) with 0 direct sky leaks. "
                "Deducted -0.5 for exterior red brick & blue spandrel leaking through an open "
                "header/clerestory gap above the Grand Lounge north wall (r01_v_int_02), structural "
                "column partially obstructing the Computer Lab doorway (int_03), bare SE Mechanical/"
                "Loading wing (cut_01), missing dorm baseboards, and raw exterior brick edges + "
                "sill notches inside dorm window jambs (r01_v_int_03)."
            ),
        },
        "furnishings_fixtures_realism": {
            "score": 1.4,
            "max": 2.5,
            "notes": (
                "Full amenity & tower room inventory modeled, but heavy boxy placeholder detailing: "
                "rigid un-beveled block sofas/armchairs & balloon ficus plants (r01_v_int_02), "
                "backwards Front Desk monitors (r01_v_int_01), empty billiards tables & solid white "
                "slab ping-pong nets (int_04), blank mustard Computer Lab art frames & white box "
                "printer (int_05), seamless slab kitchenette cabinets + single-pole disc stools "
                "(int_06), bare-cube laundry machines (int_07), backwards solid-box dorm desk "
                "hutches + brick-slab pillows + simplified closet units missing 3 drawers/upper "
                "cabinet/HVAC grille & handle-less dorm doors (r01_v_int_03..04), flat disc "
                "showerheads/valves + un-hollowed bump vanity sinks (r01_v_int_05), and blank "
                "elevator call plates/indicators (r01_v_int_06)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.2,
            "max": 2.0,
            "notes": (
                "Great dappled solar-screen daylighting and clean terrazzo/VCT/corridor dado "
                "palette, but -0.8 for 80/80 visible AREA lights (bright white square reflections "
                "in dorm windows, doors & lobby glass), illegible smashed 3D subtitle 'FRONT DESK • "
                "EST. 1963' (r01_v_int_01), dark gradient/gap artifacts on stainless elevator doors "
                "(r01_v_int_06), billiards pendant rods stabbing through a glowing ceiling troffer "
                "(int_04), and blank mustard art frames."
            ),
        },
        "geometry_cleanliness_zero_defects": {
            "score": 1.0,
            "max": 2.0,
            "notes": (
                "0 inverted closed shells across 41,877 closed shells and 0 direct sky leaks. "
                "Deducted -1.0 for 10,561 diff-mat + 1,000 same-obj SAT coplanar overlaps at 4mm "
                "& 6mm (7,776 oak/walnut dorm furniture + 2,163 oak/mirror coplanar overlaps "
                "visibly ghosting closet mirrors in r01_v_int_04), 1,141 truly floating components "
                "(>18mm: dorm vanity mirrors, restroom mirrors/counters, kitchen hood/faucets, lab "
                "frames), and 10,960 non-manifold edges on the 4 3D text sign meshes."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 0.8,
            "max": 1.0,
            "notes": (
                "Strong Commons & Tower cutaway renders (cut_01, cut_02) and 12 room views; -0.2 "
                "for omitting fire stairwell and Commons public restroom renders in revision_r01."
            ),
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "scope": "both",
            "severity": "critical",
            "title": "10,561 diff-mat + 1,000 same-obj SAT Z-fighting overlaps, 1,141 floating islands & 80/80 visible AREA lights",
            "location": "North & South Tower dorm furniture (7,776 oak/walnut + 2,163 oak/mirror overlaps), tower window sills/frames (462), bronze mullions (738), rooftop steel (53), 1,141 floating mirrors/fixtures, and all 80 AREA lights",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/inspection_report.json",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_04_dorm_closets_mirror.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_03_dorm_window_hutches.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_01_lobby_desk_plaque.png",
            ],
            "fix": (
                "Set visible_camera = visible_glossy = visible_transmission = False on ALL 80 AREA "
                "lights (0 bad_visible_lights); eliminate ALL SAT coplanar overlaps to strict 0/0/0 "
                "at BOTH 4mm and 6mm (offset dorm closet mirrors & walnut drawer faces cleanly off "
                "oak fronts, separate tower limestone/gypsum window frames, trim mullions & rooftop "
                "steel intersections); anchor all 1,141 floating components (<=18mm contact to "
                "walls/closets/counters/ceilings)."
            ),
        },
        {
            "id": "R01-F02",
            "scope": "exterior",
            "severity": "major",
            "title": "Opaque chalky milky-grey exterior glass shaders, flat white NE louvers/garage door & balloon foliage",
            "location": "MCUT_Exterior_Glass & MCUT_Clear_Storefront_Glass (all tower & East windows); NE louver bays & SE garage door (r01_v_ext_02); NW/SW entrance hedges & courtyard/indoor trees (ext_10, int_01, int_02)",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/inspection_report.json",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_01_west_hero.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_02_east_louvers_garage.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_04_south_frontal.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_10_closeup_nw_entrance_sign.png",
                f"audit/{ASSET_ID}/second_pass/sources/sv_01_W_center.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/sv_06_S_center.jpg",
            ],
            "fix": (
                "Replace the 2-node Principled alpha=0.2-0.3 / transmission=0.0 glass shaders with "
                "proper non-TIR architectural glazing (Transparent BSDF + Fresnel Glossy BSDF + "
                "Is Shadow Ray -> Transparent) calibrated to dark reflective mid-century glass "
                "matching sv_01 & sv_06 (also eliminates the 2 remaining flat 2-node shaders); add "
                "recessed slatted louver blades to the 3 East NE panels and sectional panel relief "
                "to the SE garage door; replace smooth pale-mint balloon spheres on entrance hedges, "
                "courtyard trees, and indoor ficus plants with organically displaced deep-green "
                "leafy clusters."
            ),
        },
        {
            "id": "R01-F03",
            "scope": "interior",
            "severity": "critical",
            "title": "Exterior red brick & blue spandrel leaking into Grand Lounge ceiling, column blocking Computer Lab door & troffer-stabbing pendant rods",
            "location": "Grand Lounge North upper wall/ceiling junction (r01_v_int_02); Piano Lounge -> Computer Lab doorway (int_03); Rec Room left billiards pendant (int_04)",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_02_lounge_chair_ceiling.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_03_piano_study_lounge.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_04_rec_room_billiards_pingpong.png",
            ],
            "fix": (
                "Extend the Grand Lounge North interior gypsum wall / soffit cleanly up to the ACT "
                "ceiling so exterior tower red brick and blue spandrel are completely sealed off; "
                "shift either the structural column or the Computer Lab doorway so the opening is "
                "100% unobstructed; align Rec Room billiards pendant rods to clean ACT ceiling tiles "
                "clear of glowing ceiling troffers."
            ),
        },
        {
            "id": "R01-F04",
            "scope": "interior",
            "severity": "major",
            "title": "Dorm room closet mirror Z-fighting, simplified closet cabinet, backwards desk hutches, brick pillows, missing baseboards & raw brick window jambs",
            "location": "North & South Tower Double Dorm Rooms (all 8 floors)",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_03_dorm_window_hutches.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_04_dorm_closets_mirror.png",
                f"audit/{ASSET_ID}/second_pass/sources/purdue_mcut-closet-dimensions.jpg",
            ],
            "fix": (
                "Rebuild the built-in honey-oak closet/vanity units per purdue_mcut-closet-dimensions.jpg "
                "with a recessed vanity niche (zero oak/mirror Z-fighting, flush anchored mirror), "
                "3 distinct stacked drawers w/ pulls, overhead cabinet door, full-height closet door "
                "w/ pull, and upper HVAC grille; orient desk hutches open-front facing the desk/chair "
                "with shelves & lamps (not blank solid wooden walls facing the beds); sculpt soft "
                "beveled pillows & bedding; add interior drywall window jamb casings sealing raw "
                "exterior brick + close sill notches above the fan-coil AC box; add continuous "
                "perimeter baseboards and a stainless lever handle/lockset on every dorm entry door."
            ),
        },
        {
            "id": "R01-F05",
            "scope": "interior",
            "severity": "major",
            "title": "Front Desk illegible smashed 3D subtitle, backwards monitors & non-manifold 3D text meshes",
            "location": "NW Lobby Front Desk (r01_v_int_01) & 4 3D text sign meshes",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_01_lobby_desk_plaque.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/inspection_report.json",
            ],
            "fix": (
                "Replace the smashed, overlapping 3D subtitle 'FRONT DESK • EST. 1963' with crisp, "
                "well-spaced legible lettering or a packed high-res RGBA brass-and-bronze plaque "
                "texture (also eliminating 10,960 non-manifold edges on the 4 sign meshes); add "
                "Front Desk base toe-kick, recessed front panel trim, desk chairs, keyboards & "
                "properly oriented staff workstations."
            ),
        },
        {
            "id": "R01-F06",
            "scope": "interior",
            "severity": "major",
            "title": "Community Restroom flat disc shower fixtures & un-hollowed bump vanity sinks; Elevator Lobby metallic door artifacts & blank buttons",
            "location": "Tower Community Restroom/Shower Suites (r01_v_int_05, int_10) & Tower Elevator Lobbies (r01_v_int_06, int_12)",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_05_restroom_detail.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_06_elevator_pillowing.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_10_community_restroom_showers.png",
            ],
            "fix": (
                "Replace flat wall discs in showers with sculpted chrome shower arms/nozzles, "
                "mixing valve levers, and shower curtains on rods; carve real recessed hollow "
                "porcelain vanity sink bowls with chrome faucets & seal the upper-right wall/tile "
                "gap; tighten elevator door top/center frames with crisp flat-shaded brushed "
                "stainless panels (fixing dark gradient smears), add illuminated up/down call "
                "buttons on the hall station plate, and display crisp floor digits on the elevator "
                "indicators."
            ),
        },
        {
            "id": "R01-F07",
            "scope": "interior",
            "severity": "major",
            "title": "Commons Lounge, Rec Room, Computer Lab, Kitchenette & Laundry boxy placeholder furniture and missing props",
            "location": "Central Commons rooms (int_02..int_07, cut_01)",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_02_lounge_chair_ceiling.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_04_rec_room_billiards_pingpong.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_05_computer_lab.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_06_kitchenette_cafe.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_07_central_laundry.png",
            ],
            "fix": (
                "Bevel and cushion Grand Lounge sofas/armchairs with seat/back cushions & throw "
                "pillows; add racked balls, cues, corner pockets & rails to billiards tables and "
                "mesh nets/posts/paddles to ping-pong tables; put packed Purdue campus artwork "
                "inside Computer Lab wall frames and detail the PaperCut printer; add cabinet door/"
                "drawer reveals, hollowed double sink, footrest-ring stools & wall decor in "
                "Kitchenette; add recessed drums, control dials, detergent shelves & laundry "
                "baskets in Central Laundry; furnish SE Mechanical/Loading bay with real HVAC "
                "equipment, shelving & service carts."
            ),
        },
        {
            "id": "R01-F08",
            "scope": "interior",
            "severity": "minor",
            "title": "Include Fire Stairwell and Commons Public Restroom interior verification views in revision_r02",
            "location": "Tower Fire Stairwells & Central Commons Public Restrooms",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/revision_r01/metadata.json",
            ],
            "fix": (
                "Add dedicated Cycles renders of a Tower Fire Stairwell (confirming continuous "
                "treads, risers, handrails & lighting) and Commons Public Restrooms in revision_r02."
            ),
        },
    ]

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_verified": inspect["sha256_match"],
        "scene_collection_root_contract": (
            inspect["scene_ok"]
            and inspect["collection_ok"]
            and inspect["root_ok"]
            and len(inspect["stray_objects"]) == 0
            and len(inspect["unparented_objects"]) == 0
            and len(inspect["cameras"]) == 0
            and len(inspect["font_objects"]) == 0
            and len(inspect["font_datablocks"]) == 0
            and len(inspect["external_libraries"]) == 0
            and len(inspect["massing_leaks"]) == 0
        ),
        "portable_packed_textures": inspect["unpacked_images_count"] == 0 and inspect["packed_images_count"] == 19,
        "zero_inverted_closed_shells": inspect["inverted_closed_shells"] == 0,
        "zero_direct_sky_leaks": inspect["direct_sky_leaks_count"] == 0,
        "zero_bad_visible_lights": False,  # 80/80 AREA lights left visible
        "zero_sat_overlaps_4mm_6mm": False,  # 10,561 diff-mat + 1,000 same-obj
        "zero_floating_components_18mm": False,  # 1,141 truly floating components
        "zero_flat_2node_materials": False,  # 2 opaque Principled glass shaders
        "exterior_10_0": False,
        "interior_10_0": False,
    }

    result = {
        "building_id": ASSET_ID,
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": blend_sha,
        "reviewer": "verifier-2 (Independent Visual Reviewer #2, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "blender_version": inspect["blender_version"],
            "bounds_local_m": inspect["bounds_local_m"],
            "mesh_count": inspect["mesh_count"],
            "total_verts": inspect["total_verts"],
            "total_faces": inspect["total_faces"],
            "total_closed_shells": inspect["total_closed_shells"],
            "inverted_closed_shells": inspect["inverted_closed_shells"],
            "light_count": inspect["light_count"],
            "bad_visible_lights_count": len(inspect["bad_visible_lights"]),
            "packed_images_count": inspect["packed_images_count"],
            "unpacked_images_count": inspect["unpacked_images_count"],
            "sat_overlaps_sameN_ge20cm2": inspect["sat_overlaps_sameN_ge20cm2"],
            "sat_top_pairs": inspect["sat_top_pairs"],
            "truly_floating_18mm_count": inspect["truly_floating_18mm_count"],
            "direct_sky_leaks_count": inspect["direct_sky_leaks_count"],
            "total_materials": inspect["total_materials"],
            "flat_2node_materials_count": inspect["flat_2node_materials_count"],
            "flat_2node_materials": inspect["flat_2node_materials"],
            "glass_shaders": inspect["glass_shaders"],
        },
        "reviewed_views": {
            "builder_revision_r01_renders": [
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_01_west_hero_frontal.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_02_sw_hero_oblique.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_04_south_frontal.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_06_east_ne_oblique.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_07_aerial_topdown.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_09_closeup_west_solar_screen.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/ext_10_closeup_nw_entrance_sign.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_01_nw_lobby_front_desk.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_02_grand_lounge_solar_screen.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_03_piano_study_lounge.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_04_rec_room_billiards_pingpong.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_05_computer_lab.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_06_kitchenette_cafe.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_07_central_laundry.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_08_tower_corridor_elevators.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_09_double_dorm_room.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_10_community_restroom_showers.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_11_dorm_built_in_closets.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/int_12_elevator_lobby.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/cut_01_commons_floorplan_cutaway.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/cut_02_tower_floors_cutaway.png",
            ],
            "independent_verifier_r01_probes": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_01_west_hero.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_02_east_louvers_garage.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_01_lobby_desk_plaque.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_02_lounge_chair_ceiling.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_03_dorm_window_hutches.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_04_dorm_closets_mirror.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_05_restroom_detail.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_06_elevator_pillowing.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Inner courtyard east-link windows and exact Central Commons interior partition coordinates are architectural reconstructions consistent with Purdue Housing amenity lists, Esri z19 aerials, and Walter Scholer's brick/storefront vocabulary.",
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "accepted": False,
    }

    out_path = OUT_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {out_path} | ext={exterior_score}/10 int={interior_score}/10 "
        f"overall={overall_score}/10 accepted=False findings={len(findings)}"
    )


if __name__ == "__main__":
    main()
