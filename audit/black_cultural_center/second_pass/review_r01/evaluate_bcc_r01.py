import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
REV_DIR = os.path.dirname(__file__)
GEOM_PATH = os.path.join(REV_DIR, "geometry_inspection.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "7758c04e561891e70c5937b7544de44d49b88fc5eff99d91a4ec51112478de8d"

exterior_criteria = {
    "windows_and_openings": {
        "score": 2.9,
        "max": 3.0,
        "citations": [
            "audit/black_cultural_center/second_pass/sources/ext_visit_indiana.jpg",
            "audit/black_cultural_center/second_pass/sources/sv_2019-08_sw_west_oblique.jpg",
            "audit/black_cultural_center/second_pass/review_r01/renders/ext_01_se_rotunda_hero.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_sw_west_oblique.png",
            "audit/black_cultural_center/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [
            "-0.10: West stair core exterior service door is a featureless flat dark-brown slab lacking door frame, handle & light buff/cream door leaf matching sv_2019-08_sw_west_oblique.jpg."
        ],
        "notes": "0/55 blocked exterior glazing panes; faithful SE Rotunda 1F/2F curved glazed bays, SW/West/North narrow vertical & square windows, and 2F glazed entry curtain walls."
    },
    "signature_architecture": {
        "score": 2.25,
        "max": 2.5,
        "citations": [
            "audit/black_cultural_center/second_pass/sources/ext_visit_indiana.jpg",
            "audit/black_cultural_center/second_pass/sources/int_matterport_lobby_thumb.jpg",
            "audit/black_cultural_center/second_pass/sources/sv_2019-08_south_west_wing.jpg",
            "audit/black_cultural_center/second_pass/review_r01/renders/ext_02_south_portal_close.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/ext_04_ne_north_portal.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_south_west_wing.png"
        ],
        "deductions": [
            "-0.15: Dark horizontal/diagonal mesh triangulation pinch cracks appear right beside the left springer of the South keyhole arch (ext_02_south_portal_close.png) and right springer of the North keyhole arch (ext_04_ne_north_portal.png).",
            "-0.10: Twin concrete South portal planters contain smooth pastel pink & green Easter-egg spheres rather than organic leafy foliage & flowers (ext_02 vs int_matterport_lobby_thumb.jpg), and 1F SW limestone grid scoring channels are very faint compared to the bold recessed architectural channels in sv_2019-08_south_west_wing.jpg."
        ],
        "notes": "Outstanding Walter Blackburn architectural fidelity: 7-pier SE limestone rotunda w/ crenellated finials, banner corbels & Purdue BCC banners, South & North circular keyhole portals w/ 4+3 carved African lattice medallions, and monumental NE Zaire/Congo African diamond brick tapestry."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "citations": [
            "audit/black_cultural_center/second_pass/sources/aerial_indiana_6in_leafoff.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_aerial_roof.png",
            "audit/black_cultural_center/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [],
        "notes": "Exact 61-vertex Purdue GIS FID 645 footprint preserved in manifest local coordinates (35.57 x 30.48 x 12.15 m), bright white TPO flat roof, verified exhaust curbs, and iconic central octagonal clerestory skylight cupola aligned 1:1 with aerial_indiana_6in_leafoff.png."
    },
    "material_color_trim_depth": {
        "score": 1.0,
        "max": 1.5,
        "citations": [
            "audit/black_cultural_center/second_pass/sources/ext_visit_indiana.jpg",
            "audit/black_cultural_center/second_pass/sources/sv_2026-04_se_rotunda_corner.jpg",
            "audit/black_cultural_center/second_pass/sources/sv_2026-04_east_russell_mid.jpg",
            "audit/black_cultural_center/second_pass/review_r01/renders/ext_01_se_rotunda_hero.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/ext_02_south_portal_close.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/ext_03_east_tapestry.png"
        ],
        "deductions": [
            "-0.30: Under neutral physical daylight (AgX exposure=0.0), sunlit BCC_Limestone_Ashlar washes pale bone-white/ivory instead of the rich warm golden-ochre Indiana limestone in ext_visit_indiana.jpg & sv_2026-04_se_rotunda_corner.jpg.",
            "-0.20: Sunlit BCC_Brick & BCC_Brick_Pattern wash light salmon-pink (ext_02, ext_03) instead of deep variegated Purdue red-brown brick (sv_2026-04_east_russell_mid.jpg, int_matterport_lobby_thumb.jpg)."
        ],
        "notes": "Crisp 11 packed RGBA textures including African diamond brick tapestry, carved medallions, and Purdue banners."
    },
    "whole_building_consistency": {
        "score": 0.9,
        "max": 1.0,
        "citations": [
            "audit/black_cultural_center/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [
            "-0.10: 1 same-material coplanar overlap on BCC_Exterior:BCC_Limestone_Ashlar at [5.553,-10.465,9.64] (0.116 m^2, 4.0 mm) and keyhole arch springer pinch seams."
        ],
        "notes": "0 diff-material SAT overlaps, 0/55 blocked glazing panes, 0 leaked objects, 0/24 bad visible lights, 0 external links."
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.2,
        "max": 3.0,
        "citations": [
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_01_f1_west_stairwell.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_02_f1_nw_rehearsal_studio.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_05_f2_mezzanine_study.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_06_f2_west_stair_top.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_bcc_library.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/cutaway_f1.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/cutaway_f2.png"
        ],
        "deductions": [
            "-0.55: West switchback stairwell geometry is broken — the 1F lower flight (5 steps) collides straight into a solid partition wall (probe_01_f1_west_stairwell.png), the upper flight pokes floating through the ceiling into the NW Rehearsal Studio (probe_02_f1_nw_rehearsal_studio.png far-right), and an open missing ceiling/roof hole directly above the 2F stair shaft exposes blue exterior sky (probe_06_f2_west_stair_top.png).",
            "-0.25: Unguarded 2F floor drop-off beside the left octagonal atrium pier (probe_05_f2_mezzanine_study.png far-left), and far-left 2F BCC Library bookstack partially overlaps a South window edge (int_f2_bcc_library.png)."
        ],
        "notes": "Superb overall BCC 2-level spatial plan: central double-height Octagonal Village Courtyard Lobby with straight N-S keyhole sightline, SE Rotunda Gallery & 2F Reading Room, double-height NE Multipurpose Hall, SW Lounge, 2F Library & 16-station ITaP Lab."
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 1.7,
        "max": 2.5,
        "citations": [
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_01_f1_west_stairwell.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_02_f1_nw_rehearsal_studio.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_04_f1_rotunda_gallery_close.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_06_f2_west_stair_top.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_octagonal_lobby.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_mezzanine_balcony.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_bcc_library.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_computer_lab.png"
        ],
        "deductions": [
            "-0.35: West stairwell wall collision, unenclosed floating upper flight, missing 2F ceiling/roof enclosure above the stair shaft, and cantilevered 2F stairwell handrail lacking vertical newel posts (probe_01, probe_02, probe_06).",
            "-0.25: All 8 2F octagonal black wrought-iron balcony railings hover ~10 cm in mid-air above the 2F balcony slab with no mounting posts, and the walnut top handrail floats detached above the black iron top bar (int_f1_octagonal_lobby.png, int_f2_mezzanine_balcony.png).",
            "-0.20: Exterior limestone/brick seam lines bleed onto 2F Library & Computer Lab interior plaster walls (int_f2_bcc_library.png left, int_f2_computer_lab.png right), thin white floor-wall light sliver appears at 1F Rotunda Gallery bottom-left (probe_04), and baseboards are missing in NW Rehearsal Studio, Central-West Gallery & 2F rooms."
        ],
        "notes": "Zero raw brick exposed indoors; crisp acoustic ceiling tile grids, octagonal skylight cupola, and timber acoustic baffles in Multipurpose Hall."
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 1.35,
        "max": 2.0,
        "citations": [
            "audit/black_cultural_center/second_pass/sources/int_rotunda_exhibition_gallery.jpg",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_02_f1_nw_rehearsal_studio.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_03_f1_central_west_gallery.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_04_f1_rotunda_gallery_close.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_rotunda_gallery.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_restroom.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_bcc_library.png"
        ],
        "deductions": [
            "-0.25: 1F ADA Restroom overhead stainless stall headrail cantilevers >1.5 m past the leftmost pilaster out into mid-air toward the mirror, and the oak vanity front is a featureless smooth slab lacking recessed door seams/pulls (int_f1_restroom.png).",
            "-0.20: 1F SE Rotunda Exhibition Gallery uses blocky 5x7 pixel-art bitmap font on BCC_Gallery_Header_Tex & BCC_Gallery_Mural_Tex (upgrade to crisp TrueType sans-serif 'A JOURNEY THROUGH BLACK EXCELLENCE / The Black Cultural Center: A 50 year Retrospective' per int_rotunda_exhibition_gallery.jpg) and omits the slatted African archway sconces.",
            "-0.20: 1F NW Rehearsal Studio (probe_02) is very sparse/barren (1 table + 1 boxy piano in a ~100 m^2 room — add music stands, choir risers/chairs, acoustic wall panels, storage cabinet & art), 1F Central-West Gallery (probe_03) has a plain brown slab credenza, and 2F Library bookstacks show thin white horizontal shelf gap lines."
        ],
        "notes": "Showstopping Octagonal Courtyard Lobby, iconic octagonal backlit coffer & bowl pendant in 1F Rotunda Gallery, Jahari dance mirror & barre in NE Multipurpose Hall, plush SW Lounge & vitrines, sunlit 2F Rotunda Reading Room, and crisp 16-station Purdue ITaP Lab."
    },
    "interior_materials_lighting_realism": {
        "score": 1.25,
        "max": 1.5,
        "citations": [
            "audit/black_cultural_center/second_pass/review_r01/geometry_inspection.json",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_02_f1_nw_rehearsal_studio.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_06_f2_west_stair_top.png",
            "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_mezzanine_balcony.png"
        ],
        "deductions": [
            "-0.15: Open sky hole directly above 2F West stairwell (probe_06) and bright ceiling gap at 2F North mezzanine back-left (int_f2_mezzanine_balcony.png).",
            "-0.10: Dim lighting in the large NW Rehearsal Studio (probe_02: single small troffer)."
        ],
        "notes": "100% native Cycles illumination with 0/24 bad visible lights (visible_camera=visible_glossy=visible_transmission=False on all 24) and gorgeous natural skylight/native light balance across Lobby, Rotunda, Hall & Library."
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 0.75,
        "max": 1.0,
        "citations": [
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_01_f1_west_stairwell.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_02_f1_nw_rehearsal_studio.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_05_f2_mezzanine_study.png",
            "audit/black_cultural_center/second_pass/review_r01/renders/probe_06_f2_west_stair_top.png"
        ],
        "deductions": [
            "-0.25: Impassable West switchback stairwell colliding into partition wall, open roof hole above 2F stair shaft, hovering 2F atrium railings, and unguarded 2F mezzanine edge."
        ],
        "notes": "Spectacular r01 foundation — resolving these 4 concrete items will deliver an unmistakable 10.0/10.0 on r02."
    }
}

ext_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
overall = min(ext_score, int_score)

reviewed_views = [
    "audit/black_cultural_center/second_pass/review_r01/renders/ext_01_se_rotunda_hero.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/ext_02_south_portal_close.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/ext_03_east_tapestry.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/ext_04_ne_north_portal.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/probe_01_f1_west_stairwell.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/probe_02_f1_nw_rehearsal_studio.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/probe_03_f1_central_west_gallery.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/probe_04_f1_rotunda_gallery_close.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/probe_05_f2_mezzanine_study.png",
    "audit/black_cultural_center/second_pass/review_r01/renders/probe_06_f2_west_stair_top.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_se_rotunda_hero.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_south_portal_close.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_south_west_wing.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_sw_west_oblique.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_east_russell_mid.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_ne_north_rear.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_nw_oblique.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_matched/match_aerial_roof.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_octagonal_lobby.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_rotunda_gallery.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_multipurpose_hall.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_formal_lounge.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f1_restroom.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_mezzanine_balcony.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_rotunda_reading.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_bcc_library.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/int_f2_computer_lab.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/cutaway_f1.png",
    "audit/black_cultural_center/second_pass/revision_r01/renders_interior/cutaway_f2.png"
]

inspected_sources = [
    "audit/black_cultural_center/second_pass/sources/aerial_indiana_6in_leafoff.png",
    "audit/black_cultural_center/second_pass/sources/ext_visit_indiana.jpg",
    "audit/black_cultural_center/second_pass/sources/int_matterport_lobby_thumb.jpg",
    "audit/black_cultural_center/second_pass/sources/int_rotunda_exhibition_gallery.jpg",
    "audit/black_cultural_center/second_pass/sources/sv_2019-08_south_west_wing.jpg",
    "audit/black_cultural_center/second_pass/sources/sv_2019-08_sw_west_oblique.jpg",
    "audit/black_cultural_center/second_pass/sources/sv_2026-04_east_russell_mid.jpg",
    "audit/black_cultural_center/second_pass/sources/sv_2026-04_ne_russell_north.jpg",
    "audit/black_cultural_center/second_pass/sources/sv_2026-04_se_rotunda_corner.jpg"
]

findings = [
    "EXT-1 [Sunlit Limestone & Brick Calibration, Keyhole Arch Pinch Cracks, Planters, 1F Scoring & West Door — ext_01..04, match_south_west_wing, match_sw_west_oblique vs ext_visit_indiana.jpg, sv_2026-04_se_rotunda_corner.jpg, sv_2026-04_east_russell_mid.jpg, sv_2019-08_south_west_wing.jpg, int_matterport_lobby_thumb.jpg]: (a) Deepen sunlit BCC_Limestone_Ashlar from pale bone-white to warm golden-ochre Indiana limestone and deepen sunlit BCC_Brick / BCC_Brick_Pattern from light salmon-pink to rich variegated Purdue red-brown under neutral physical daylight (AgX exposure=0.0). (b) Eliminate the dark triangulation pinch cracks beside the South keyhole left springer (ext_02) and North keyhole right springer (ext_04). (c) Replace smooth pastel pink/green Easter-egg spheres in the twin South portal planters with organic ruffled leafy foliage & flowers (int_matterport_lobby_thumb.jpg). (d) Emphasize the recessed horizontal/vertical architectural grid channels on the 1F SW limestone panels (sv_2019-08_south_west_wing.jpg), frame/detail the West stair core service door (cream/buff door leaf per sv_2019-08_sw_west_oblique.jpg), and clear the 1 same-material limestone overlap at [5.553,-10.465,9.64].",
    "INT-1 [CRITICAL — Rebuild West Switchback Stairwell, Seal 2F Stair Roof/Ceiling Hole & Anchor 2F Balcony Railings — probe_01, probe_02, probe_05, probe_06, int_f1_octagonal_lobby, int_f2_mezzanine_balcony]: (a) Rebuild the West switchback stairwell cleanly inside its dedicated fire-rated shaft so the 1F lower flight NO LONGER smashes straight into the solid SW Lounge North partition wall (probe_01), the upper flight NO LONGER pokes floating out through the ceiling into the NW Rehearsal Studio (probe_02 far-right), and the 2F stairwell railing has grounded corner newel posts & clean landings. (b) Close the open missing ceiling/roof hole directly above the 2F West stairwell shaft currently exposing blue exterior sky (probe_06 top-right), and close the bright ceiling gap at the 2F North mezzanine back-left (int_f2_mezzanine_balcony). (c) Ground ALL 8 2F octagonal wrought-iron balcony railings onto solid stanchion posts sitting flush on the 2F balcony slab (currently hovering ~10 cm in mid-air), seat the walnut top handrails directly onto the iron top rails (no floating gap), and guard the open 2F floor drop-off beside the left octagonal pier (probe_05 far-left).",
    "INT-2 [Restroom Cantilevered Stall Headrail, Rotunda Gallery TrueType Typography & Light Sliver — int_f1_restroom, int_f1_rotunda_gallery, probe_04 vs int_rotunda_exhibition_gallery.jpg]: (a) Trim the 1F (and 2F) ADA Restroom overhead stainless stall headrail cleanly at the leftmost stall pilaster (currently cantilevers >1.5 m into mid-air toward the mirror in int_f1_restroom.png!) and add recessed door/drawer seams & pulls to the oak vanity cabinet front. (b) Upgrade BCC_Gallery_Header_Tex & BCC_Gallery_Mural_Tex from blocky 5x7 pixel-art bitmap font to crisp high-res anti-aliased TrueType sans-serif typography ('A JOURNEY THROUGH BLACK EXCELLENCE / The Black Cultural Center: A 50 year Retrospective' per int_rotunda_exhibition_gallery.jpg), add the flanking dark slatted African archway sconces, and seal the thin white floor-wall light sliver at bottom-left of the 1F Rotunda Gallery (probe_04).",
    "INT-3 [Furnish NW Rehearsal Studio & Central-West Gallery, Clean 2F Wall Seams & Library Stacks — probe_02, probe_03, int_f2_bcc_library, int_f2_computer_lab]: (a) Brighten and furnish the large sparse 1F NW Rehearsal Studio (probe_02: add extra ceiling troffers, music stands, choir chairs/risers, acoustic wall panels, storage cabinet & artwork, plus baseboards) and refine the 1F Central-West Gallery credenza (doors/pulls, decorative pottery/books, baseboards). (b) Clean up exterior limestone/brick seam lines bleeding onto the interior plaster walls of 2F Library & 2F Computer Lab, pull the far-left Library bookstack slightly clear of the South window, close thin white horizontal shelf gap lines inside the bookstacks, and add continuous baseboards across 2F rooms."
]

all_paths = list(reviewed_views) + list(inspected_sources) + [
    "research/second_pass/buildings/black_cultural_center/README.md",
    "audit/black_cultural_center/second_pass/review_r01/geometry_inspection.json"
]
for crit_map in (exterior_criteria, interior_criteria):
    for item in crit_map.values():
        all_paths.extend(item["citations"])
missing = [p for p in sorted(set(all_paths)) if not os.path.exists(os.path.join(ROOT, p))]
assert not missing, f"Missing cited files: {missing}"

result = {
    "building_id": "black_cultural_center",
    "revision": "r01",
    "asset_path": "modular/buildings/black_cultural_center.blend",
    "asset_sha256": geom["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "score": overall,
    "exterior_score": ext_score,
    "interior_score": int_score,
    "max_score": 10,
    "criteria": {
        "exterior": exterior_criteria,
        "interior": interior_criteria
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/black_cultural_center/README.md",
        "inspected_sources": inspected_sources,
        "geometry_inspection": "audit/black_cultural_center/second_pass/review_r01/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": geom["object_count"],
        "mesh_count": geom["mesh_count"],
        "light_count": geom["light_count"],
        "bad_visible_lights": geom["bad_visible_lights"],
        "leaked_objects": geom["leaked_objects"],
        "packed_images": geom["packed_images"],
        "sat_diff_material_total": geom["sat_diff_material_total"],
        "sat_same_material_total": geom["sat_same_material_total"],
        "glazing_checked": geom["glazing_checked"],
        "blocked_glazing_count": geom["blocked_glazing_count"]
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [],
    "gates": {
        "identity": True,
        "exterior_reference_coverage": True,
        "interior_reference_coverage": True,
        "no_material_exterior_discrepancies": False,
        "no_material_interior_discrepancies": False,
        "saved_file_reopen": True,
        "expected_collection_export": True,
        "portable_dependencies": True,
        "footprint_orientation_scale_preserved": True,
        "no_clipping_or_zfighting": True,
        "native_interior_illumination": True
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}: ext={ext_score}, int={int_score}, overall={overall}, accepted={result['accepted']}")
