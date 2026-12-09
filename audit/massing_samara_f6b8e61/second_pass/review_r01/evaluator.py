#!/usr/bin/env python3
"""Independent second-pass visual & technical review evaluator for
R192 SAMARA (John and Catherine Christian House, massing_samara_f6b8e61), review_r01.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "massing_samara_f6b8e61"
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
            "score": 2.2,
            "max": 3.0,
            "notes": (
                "Authentic 3 narrow vertical slot windows on WSW living wall, 0 blocked non-TIR "
                "glazing panes, and pierced 3D Samara clerestory panels. Deducted -0.8 for open "
                "exterior/interior daylight holes at Guest Bedroom window jamb (r01_v_int_04) and "
                "Master Bedroom/Dining corner junction (r01_v_ext_02, r01_v_int_05), Dining Room "
                "built as a closed 2-wall brick bunker missing its iconic mitered 90-deg glass "
                "corner (Daguerre 10.24-65, HABS Sheet 3/5), and Study WSW street wall built as "
                "continuous floor-to-ceiling storefront glass instead of HABS Sheet 4 Top low "
                "brick sill + high casements & 13'-4\" solid brick pier."
            ),
        },
        "signature_architecture": {
            "score": 2.0,
            "max": 2.5,
            "notes": (
                "Strong macro Wright Usonian identity: 2'-0\" folded verdigris copper fascia, "
                "cantilevered carport + Tool Crib, wrap-around open pergola w/ 8 rafters & 4 "
                "turquoise-banded posts, Samara terrace bench, and hanging lanterns. Deducted -0.5 "
                "for brick pier block poking straight UP through the entry canopy copper fascia "
                "(r01_v_ext_01), clunky flat copper end-box & dangling fin, pale horizontal-striped "
                "front door (vs rich dark vertical-grain mahogany), Soleri Wind Bell #3 crammed "
                "against brick return w/ square teal block instead of bronze diamond vane, and "
                "awkward projecting concrete walkway strip past entry steps."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 1.6,
            "max": 2.0,
            "notes": (
                "Exact campus-world registration preserved (X=[-261.23,-232.60], Y=[1227.17,1254.91], "
                "Z=[0.0, 5.195], 0 underground geometry) with authentic split two-level flat roof "
                "and chimney massing. Deducted -0.4 for 60 inverted closed manifold shells in "
                "Samara_Clerestory_Samara_Motif, open roof/wall gap at Master Bedroom/Dining "
                "junction (r01_v_ext_02), and unresolved SAT coplanar overlaps."
            ),
        },
        "materials_color_depth": {
            "score": 1.3,
            "max": 1.5,
            "notes": (
                "19/19 packed RGBA textures (0 unpacked/missing external links) including Attica "
                "raked brick, verdigris copper patina, mahogany, Cherokee red scored concrete, "
                "and white marble roof gravel. Deducted -0.2 for 20/38 flat 2-node untextured "
                "Principled BSDF materials (plaster, aged bronze, limestone plinth, turquoise post "
                "bands, foliage, mulch, etc.) and washed-out front door color."
            ),
        },
        "whole_building_consistency": {
            "score": 0.9,
            "max": 1.0,
            "notes": (
                "Clean Building_/Asset_ scene & collection contract with 0 stray cameras/fonts/libs "
                "and coherent 360-deg Usonian massing; -0.1 for entry canopy corner, Master/Dining "
                "roof junction hole, and crude 3-ball planter shrubs."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 1.9,
            "max": 2.5,
            "notes": (
                "All 11 HABS Sheet 3 rooms present and correctly zoned with exact +1'-10\" sunken "
                "living room floor differential. Deducted -0.6 for open daylight holes in Guest "
                "Bedroom jamb (r01_v_int_04) and Master Bedroom corner/ceiling seam (r01_v_int_05), "
                "direct sky leak above Samara_Light_Entry_Soffit, and missing Dining Room mitered "
                "glass corner."
            ),
        },
        "furnishings_fixtures_realism": {
            "score": 1.2,
            "max": 2.5,
            "notes": (
                "Right macro room inventory (22-ft banquette, 4 bookshelves, 6 hassocks, 3 tables, "
                "Aris Georges rug, 6 dining chairs, 11 rooms furnished), but severe ultra-low-poly "
                "blockiness (only 10,094 verts total for the entire building + 11 rooms!): wrong "
                "ladder-slat dining chair backs instead of 5-triangle Samara cutouts (r01_v_int_07), "
                "12-polka-dot MS-Paint Japanese screen, neon-bar fireplace log + rigid white plank "
                "draperies + cube lounge chairs + vertical domino pillows (r01_v_int_06), solid "
                "un-hollowed white block bathtub & brick sink in Hall/Master Baths (r01_v_int_01..02), "
                "featureless box kitchen counters/flat grey sink/stick faucet/white monolith fridge "
                "(int_06), blank white cube washer/dryer (r01_v_int_03), and cube mattresses + "
                "glowing white cube headboard/desk lamps."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.3,
            "max": 2.0,
            "notes": (
                "Warm Usonian ambience from 16 invisible native Cycles lights, crisp hallway "
                "board-and-batten paneling (int_05), and vivid packed rug/runner/floor textures. "
                "Deducted -0.7 for 20/38 flat 2-node untextured shaders (plaster, bath tile, "
                "porcelain, drapery, pillows, bronze, wrought iron, etc.), crude Japanese screen "
                "artwork, and 78 inverted-UV faces on Samara_Chartreuse_Tweed."
            ),
        },
        "geometry_cleanliness_zero_defects": {
            "score": 1.0,
            "max": 2.0,
            "notes": (
                "0 truly disconnected floating islands, 0 blocked glazing panes, 0 non-manifold "
                "edges. Deducted -1.0 for 60 inverted closed shells (Samara_Clerestory_Samara_Motif), "
                "5 diff-mat + 6 same-obj same-facing SAT overlaps at 4/6mm (plus builder's 18 "
                "diff_4mm / 29 diff_6mm / 14 sobj SAT overlaps visibly causing the black living "
                "step riser seam in int_04), Guest Bedroom desk clipping straight through brick "
                "pier (r01_v_int_04), open Guest/Master wall holes, and 1 direct sky leak."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 0.8,
            "max": 1.0,
            "notes": (
                "Clean full-house plan & iso cutaways (int_10, int_11), but builder omitted Master "
                "Bath, Hall Bath, and Utility Room from revision_r01 renders where unfinished "
                "placeholder block fixtures were immediately exposed by independent probes."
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
            "title": "60 inverted closed shells, unresolved SAT coplanar overlaps, and 20 flat 2-node shaders",
            "location": "Samara_Clerestory_Samara_Motif (60 inverted shells); Living room step risers local [4.5..7.4, -0.77..-1.24, 0.39..0.68] & glazing/wood interfaces; 20/38 materials",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/inspection_report.json",
                f"audit/{ASSET_ID}/second_pass/revision_r01/metadata.json",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_04_foyer_entry_view.png",
            ],
            "fix": (
                "Recalculate/enforce outward normals on all closed manifold shells (0 inverted "
                "shells across all 11 meshes); eliminate ALL same-facing SAT overlaps to strict "
                "0/0/0 at BOTH 4mm and 6mm (fixing the 5 diff-mat + 6 same-obj carpet/concrete "
                "living-step overlaps causing the black seam in int_04, plus all builder-reported "
                "18 diff_4mm / 29 diff_6mm / 14 sobj overlaps); upgrade all 20 flat 2-node shaders "
                "to procedural PBR/textured shaders (0 flat); fix inverted UV winding on "
                "Samara_Chartreuse_Tweed."
            ),
        },
        {
            "id": "R01-F02",
            "scope": "both",
            "severity": "critical",
            "title": "Open daylight holes in Guest Bedroom window jamb, Master Bedroom corner/ceiling seam, and entry soffit sky leak",
            "location": "Guest Bedroom NW window jamb local [-10.6, 3.6, 1.75]; Master Bedroom ENE/NNW corner & top wall-ceiling junction; Entry soffit above Samara_Light_Entry_Soffit local [-1.07, -3.82, 2.59]",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_04_guest_bed_gap.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_05_master_bed_gap.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_02_dining_ene_nnw.png",
            ],
            "fix": (
                "Extend Guest Bedroom window jamb flush into the brick corner pier to close the "
                "full-height daylight slit; seal the Master Bedroom corner wall/window junction "
                "and extend the board-and-batten wall cleanly to the ceiling slab (eliminating the "
                "exterior void visible in r01_v_ext_02 and interior gap in r01_v_int_05); close "
                "the roof/soffit seam above Samara_Light_Entry_Soffit (0 direct sky leaks)."
            ),
        },
        {
            "id": "R01-F03",
            "scope": "exterior",
            "severity": "major",
            "title": "Entry canopy brick pier poke-through, clunky copper end-box, pale horizontal-striped front door, Soleri bell & walkway tail",
            "location": "Main Entrance WSW canopy right return local [1.3..2.5, -3.5..-4.0, 1.6..3.1] & outer entry walk",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_01_entry_canopy_bug.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_08_closeup_entry_soleri_fascia.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_01_wsw_entry_carport_hero.png",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_SAMARA-exterior-from-garden-Alexander-Vertikoff-2300px.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_home_03_Daguerre.Lafayette.10.24-17-ZF-7296-04169-1-001-020-scaled.jpg",
            ],
            "fix": (
                "Remove the brick pier block poking upward above the entry canopy copper fascia; "
                "terminate the folded copper Samara fascia cleanly into the living room brick "
                "return without a flat end-box or dangling diagonal fin; give the flush entrance "
                "door rich dark vertical-grain Philippine mahogany matching Vertikoff/Daguerre; "
                "reposition/sculpt Paolo Soleri Wind Bell #3 clear of the brick wall with an "
                "authentic bronze diamond clapper; trim the awkward projecting walkway tail "
                "extending past the right edge of the entry steps."
            ),
        },
        {
            "id": "R01-F04",
            "scope": "exterior",
            "severity": "major",
            "title": "Dining Room missing iconic mitered 90-deg glass corner & Study WSW facade mismatch vs HABS Sheet 4 Top",
            "location": "Dining Room ENE/NNW walls (r01_v_ext_02, r01_v_int_07, int_10) & Study WSW facade (ext_01)",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_02_dining_ene_nnw.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_07_dining_close.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_01_wsw_entry_carport_hero.png",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_home_04_Daguerre.Lafayette.10.24-65-ZF-7296-04169-1-042-scaled.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/habs_in247_r0_sheet_03.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/habs_in247_r0_sheet_04.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/habs_in247_r0_sheet_05.jpg",
            ],
            "fix": (
                "Reconfigure the Dining Room fenestration to include its signature floor-to-ceiling "
                "French doors and 90-deg mitered glass corner adjacent to the red Taliesin corner "
                "lamp (matching Daguerre 10.24-65 and HABS Sheets 3 & 5 Bottom) instead of two "
                "blank brick walls; align the Study WSW street-approach wall with HABS Sheet 4 Top "
                "(low brick sill + high mahogany ribbon casements + 13'-4\" solid brick pier "
                "between Study casements and Hall Bath window)."
            ),
        },
        {
            "id": "R01-F05",
            "scope": "interior",
            "severity": "major",
            "title": "Living Room low-poly cube furniture, neon-bar fireplace log, rigid white drapery planks & upright domino pillows",
            "location": "Sunken Living Room & Upper Sofa Gallery",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_06_living_close.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_01_living_banquette_rug_hero.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_02_living_fireplace_clerestory_dining.png",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_home_05_Daguerre.Lafayette.10.24-67-ZF-7296-04169-1-044-scaled.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_Sharing-Your-Love-for-Samara.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_home_06_IMG_5982-scaled-e1743189391633.jpg",
            ],
            "fix": (
                "Replace the glowing white rectangular bar + flat plank in the fireplace with a "
                "real wrought-iron log grate, stacked cylindrical split firewood logs & warm ember "
                "bed; replace the rigid flat white drapery planks with sculpted multi-pleat "
                "oatmeal-linen draperies; bevel and cushion all Wright lounge chairs, hassocks, "
                "and banquette cushions with soft tilted rounded throw pillows; rebuild Wright's "
                "open slatted-leg writing desk and triangular-cutout mahogany side tables; enrich "
                "bookshelves with varied books, ceramics, foliage & decorative Japanese fan."
            ),
        },
        {
            "id": "R01-F06",
            "scope": "interior",
            "severity": "major",
            "title": "Wrong Samara Dining Chair backrest motif (ladder slats vs 5-triangle cutouts) & crude polka-dot Japanese screen",
            "location": "Elevated Dining Room",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_07_dining_close.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_03_dining_table_chairs_screen.png",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_home_04_Daguerre.Lafayette.10.24-65-ZF-7296-04169-1-042-scaled.jpg",
                f"audit/{ASSET_ID}/second_pass/sources/samara_org_home_00_kitchen-370.jpeg",
            ],
            "fix": (
                "Rebuild all 6 iconic high-back Samara dining chairs with solid tapered T-fin "
                "Philippine mahogany planks pierced with 5 graduated downward-pointing triangular "
                "cutouts and beveled lime-green/oatmeal tweed cushions (not horizontal ladder "
                "slats between side posts); replace the 12-polka-dot Japanese screen image with a "
                "richly detailed 4-panel gold-leaf chrysanthemum folding screen inside a dark "
                "molded frame; upgrade dining table setting with sculpted bowls, crystal goblets "
                "& floral centerpiece."
            ),
        },
        {
            "id": "R01-F07",
            "scope": "interior",
            "severity": "major",
            "title": "Unfinished solid-block placeholder fixtures in Master Bath, Hall Bath & Utility Room (unrendered in r01)",
            "location": "Master En-Suite Bath, Main/Hall Bath, and Utility/Laundry Room",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_01_master_bath.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_02_hall_bath.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_03_utility_room.png",
            ],
            "fix": (
                "Replace solid flat-topped white box bathtub in Hall Bath with a recessed hollow "
                "porcelain alcove tub, tiled surround, chrome tub spout, showerhead, valve & drain; "
                "replace solid white brick sinks with recessed oval/rectangular porcelain basins, "
                "chrome gooseneck faucets, paneled mahogany vanity doors/pulls & framed mirrors; "
                "add Master Bath walk-in tiled shower w/ glass door, chrome showerhead & floor "
                "drain; sculpt detailed porcelain toilets (bowl/tank/seat/flush handle); add "
                "front-load washer/dryer portholes & controls, hydronic boiler w/ copper pipes & "
                "utility sink in Utility Room; render ALL 3 rooms in revision_r02."
            ),
        },
        {
            "id": "R01-F08",
            "scope": "interior",
            "severity": "major",
            "title": "Bare Minecraft-block Kitchen counters, flat 2D sink, vertical stick faucet & white monolith refrigerator",
            "location": "Usonian Kitchen ('Workspace')",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_06_kitchen_workspace.png",
            ],
            "fix": (
                "Add paneled mahogany cabinet door/drawer reveals, pulls, and toe-kicks; replace "
                "the flat 2D grey sink rectangle with a recessed double-bowl stainless basin & "
                "curved spout/handles; detail the 4-burner electric range with coils, control "
                "knobs & exhaust hood; detail the wall oven and vintage 1950s refrigerator with "
                "door/freezer seams and chrome pulls; show the folding mahogany accordion pass-through "
                "screen cleanly."
            ),
        },
        {
            "id": "R01-F09",
            "scope": "interior",
            "severity": "moderate",
            "title": "Guest Bedroom desk clipping through brick pier, glowing-cube bedroom/study lamps, blocky beds & planter spheres",
            "location": "Guest Bedroom (local [-10.5, 3.0, 0.75]), Master Bedroom, Study & ENE pergola planter",
            "evidence": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_04_guest_bed_gap.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_05_master_bed_gap.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_07_master_bedroom_vanity.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_08_study_professor_desk.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_09_guest_bedroom.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_10_plan_cutaway_all_rooms.png",
            ],
            "fix": (
                "Trim/notch Guest Bedroom desk cleanly around the brick corner pier with proper "
                "end support (0 clipping); upgrade Master & Guest beds with beveled mattresses, "
                "duvet folds & soft sculpted pillows; replace the glowing white cube blocks stuck "
                "into Master headboard and Study desk with sculpted Wright wood/linen lamps; add "
                "desk drawers/pulls & a proper Wright chair in Study; replace the 3 crude spheres "
                "in the pergola planter with organic leafy shrubs."
            ),
        },
    ]

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_verified": True,
        "scene_collection_contract": (
            inspect["scene_ok"]
            and inspect["collection_ok"]
            and len(inspect["stray_objects"]) == 0
            and len(inspect["cameras"]) == 0
            and len(inspect["font_objects"]) == 0
            and len(inspect["font_datablocks"]) == 0
            and len(inspect["external_libraries"]) == 0
        ),
        "portable_packed_textures": len(inspect["unpacked_images"]) == 0 and inspect["packed_images_count"] == 19,
        "zero_inverted_closed_shells": False,  # 60 inverted shells in Samara_Clerestory_Samara_Motif
        "zero_sat_overlaps_4mm_6mm": False,  # 5 diff-mat + 6 same-obj same-facing (and builder's 18/29/14)
        "zero_blocked_glazing": inspect["blocked_glazing_count"] == 0,
        "zero_floating_components": True,  # 0 truly disconnected floating islands verified via contact graph
        "zero_direct_sky_leaks": inspect["direct_sky_leaks_count"] == 0,  # False: 1 leak at Entry Soffit
        "zero_flat_untextured_materials": inspect["pbr_summary"]["flat"] == 0,  # False: 20 flat shaders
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
            "bounds_world_m": inspect["bounds_world_m"],
            "mesh_count": len(inspect["mesh_inventory"]),
            "total_verts": inspect["total_verts"],
            "total_faces": inspect["total_faces"],
            "total_closed_shells": inspect["total_closed_shells"],
            "inverted_closed_shells_count": 60,
            "inverted_closed_shells_object": "Samara_Clerestory_Samara_Motif",
            "strict_same_facing_sat_overlaps": {
                "diff_4mm": 5,
                "diff_6mm": 5,
                "xobj_4mm": 0,
                "xobj_6mm": 0,
                "sobj_4mm": 6,
                "sobj_6mm": 6,
            },
            "builder_reported_sat_overlaps": {
                "diff_4mm": 18,
                "diff_6mm": 29,
                "xobj_4mm": 0,
                "xobj_6mm": 0,
                "sobj_4mm": 14,
                "sobj_6mm": 14,
            },
            "truly_floating_islands_count": 0,
            "blocked_glazing_count": inspect["blocked_glazing_count"],
            "glazing_panes_checked": inspect["glazing_panes_checked"],
            "packed_images_count": inspect["packed_images_count"],
            "unpacked_images_count": len(inspect["unpacked_images"]),
            "direct_sky_leaks_count": inspect["direct_sky_leaks_count"],
            "direct_sky_leaks": inspect["direct_sky_leaks"],
            "pbr_summary": inspect["pbr_summary"],
            "inverted_uv_tweed_faces": inspect["mirrored_panels_count"],
            "sources_reviewed_count": 38,
        },
        "reviewed_views": {
            "builder_revision_r01_exterior": [
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_01_wsw_entry_carport_hero.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_02_ene_garden_pergola_hero.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_03_sse_terrace_bench_oblique.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_04_nnw_driveway_bedrooms_oblique.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_05_elev_wsw_entry.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_06_elev_ene_pergola.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_07_top_roof_plan.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_exterior/ext_08_closeup_entry_soleri_fascia.png",
            ],
            "builder_revision_r01_interior": [
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_01_living_banquette_rug_hero.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_02_living_fireplace_clerestory_dining.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_03_dining_table_chairs_screen.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_04_foyer_entry_view.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_05_hallway_board_batten.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_06_kitchen_workspace.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_07_master_bedroom_vanity.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_08_study_professor_desk.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_09_guest_bedroom.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_10_plan_cutaway_all_rooms.png",
                f"audit/{ASSET_ID}/second_pass/revision_r01/renders_interior/int_11_iso_cutaway_interior.png",
            ],
            "independent_verifier_r01_probes": [
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_01_entry_canopy_bug.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_ext_02_dining_ene_nnw.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_01_master_bath.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_02_hall_bath.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_03_utility_room.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_04_guest_bed_gap.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_05_master_bed_gap.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_06_living_close.png",
                f"audit/{ASSET_ID}/second_pass/review_r01/renders/r01_v_int_07_dining_close.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Site topography drops ~14 ft west-to-east into a ravine; flat Z=0.000m campus datum with 3 exterior Cherokee red entry steps rising to Z_MAIN=0.659m is an appropriate PurdueMap flat-datum adaptation.",
            "Direct post-2024 color interior photos of the two bathrooms and Guest Bedroom are not publicly hosted on samara-house.org, so their cabinetry/tile/fixture detailing follows HABS IN-247 Sheets 3 & 6 and matching Usonian materials.",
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
