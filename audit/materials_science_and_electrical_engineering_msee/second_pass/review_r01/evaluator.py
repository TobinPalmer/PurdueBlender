"""Independent second-pass review r01 (primary) for MSEE - evaluator.

Hard-coded criteria and deductions from the reviewer's own renders and the
references listed in viewpoint_coverage.json. Sums the UNROUNDED awards and
writes result.json next to this file. Run from the repository root or anywhere:
    python audit/materials_science_and_electrical_engineering_msee/second_pass/review_r01/evaluator.py
"""
import hashlib
import json
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BID = "materials_science_and_electrical_engineering_msee"
ASSET_REL = "modular/buildings/%s.blend" % BID
EXPECTED_SHA = "3dbb22bfffbe5df20a0d5fa910c4665de3c7eacad38e7b19ec80e8cfb33c4aa6"
CACHE = ("C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/"
         "materials_science_and_electrical_engineering_msee/review_r01")
THRESHOLD = 9.5
THRESHOLD_APPROVAL = (
    "User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out "
    "how to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the "
    "highest you can make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 "
    "sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished "
    "as 'best achievable' (not accepted) per the same instruction.")


def D(points, reason, evidence, view):
    return {"points": points, "reason": reason, "evidence": evidence, "view": view}


EXTERIOR = {
    "windows_openings": {"max": 3.0, "deductions": [
        D(0.30, "NE (Northwestern Ave) face, 75 m and 18 bays x 3 floors, has no photographic reference; its "
                "18 / 18 / 10 + door schedule is a mirror of the SW face (labelled estimate) and cannot earn "
                "verified points.",
          "viewpoint_coverage.json faces.NE_northwestern_ave_face; EE_SV2025 shows only the NE corner band and "
          "eave; GIS entry MSEE2 supports only the door position (bay 8, +/-2 m)",
          "e_NE, o_N, o_E, x_ne_upper_glazing, x_ne_entrance"),
        D(0.20, "Neither end wall (SE toward EE, NW toward Physics) has a photographic reference; the "
                "7 / 5 + portal / 4 + door (SE) and 7 / 6 + portal / 4 + door (NW) schedules are estimates.",
          "viewpoint_coverage.json faces.SE_end_EE and NW_end_Physics; only GIS entries MSEE1/MSEE4 (doors) and "
          "LiDAR/Esri skybridge landings (+/-1 m) constrain them; M05 and DD19 show only the corners and hips",
          "e_SE, e_NW, x_se_end, x_nw_end, x_portal_se, x_portal_nw"),
        D(0.05, "SW 1st-floor opening/lintel schedule can only be partly verified: trees hide most of the row "
                "in M01 and M05, and M05 hints at longer continuous lintels than the paired units modelled.",
          "M01 (1F crop C/M01_crop_1F.jpg), M05 (cache, C/M05_crops2.jpg), M04 (entrance only)",
          "m_M01, m_M05, x_sw_gf_glazing, sheet_1F_M01"),
    ]},
    "signature_architecture": {"max": 2.5, "deductions": [
        D(0.10, "NE entrance (GIS MSEE2) surround, canopy/steps and any NE-side features are unverified; the "
                "model gives it a generic door in a mirrored bay.",
          "No NE photograph (viewpoint_coverage.json); GIS_ACCESSIBLE_ENTRIES position only",
          "x_ne_entrance, e_NE"),
        D(0.10, "Skybridge wall portals and end-wall treatment are unverified: the MSEE-side portal surrounds are "
                "generic framed openings placed from LiDAR (+/-1 m).",
          "No end-wall photograph; LIDAR2018/ESRI bridge landings; EE_SV2025 shows the bridge type only",
          "x_portal_se, x_portal_nw, o_E, o_W"),
    ]},
    "proportions_massing_roof": {"max": 2.0, "deductions": [
        D(0.10, "Penthouse PH1 spans Y' -3.0..+9.2 m; LiDAR roof_spec gives Y' -3.0..+6.5 m, so it extends "
                "about 2.7 m too far toward the NE.",
          "research/second_pass/buildings/materials_science_and_electrical_engineering_msee/data/lidar/roof_spec.json; "
          "ESRI z20",
          "p_roof, x_roof_oblique, x_roof_oblique_e; cmp_ESRI_aerial_vs_p_roof.jpg"),
        D(0.05, "Rooftop equipment is sparse compared with the cluttered NW half of the deck (many small units "
                "and stacks) in the Esri orthophoto and LiDAR.",
          "ESRI z20 (C/aerial_rot_NEup.jpg); LIDAR2018 'stacks and units'",
          "p_roof; cmp_ESRI_aerial_vs_p_roof.jpg"),
    ]},
    "materials_colour": {"max": 1.5, "deductions": [
        D(0.20, "Brick reads lighter and pinker/mauve than the warm, darker red-brown of the photographs.",
          "M01, DD19 (licensed), M05 and EE_SV2025 (cache only)",
          "m_M01, m_DD19, m_M05, o_E; cmp_M01_vs_m_M01.jpg, cmp_DD19_vs_m_DD19.jpg"),
        D(0.10, "Roof tile is a saturated orange-red; the orthophoto, DD19 and M05 show a more muted red-brown.",
          "ESRI z20, DD19, M05",
          "p_roof, m_DD19, x_roof_oblique; cmp_ESRI_aerial_vs_p_roof.jpg"),
    ]},
    "consistency_across_views": {"max": 1.0, "deductions": [
        D(0.10, "The three unreferenced faces are consistent with the SW face by construction but cannot be "
                "checked across views against the real building. No interior defect (void, clipping, slab "
                "across glass) was found through the glazing in any close-up.",
          "viewpoint_coverage.json gaps_reducing_points; bounds_r01.json probes (ceilings 3.6/9.31/13.64 above "
          "heads 2.75/8.79/12.93; no 2F slab across the atrium bays)",
          "official 13-view set, x_sw_upper_glazing, x_sw_gf_glazing, x_sw_bay8, x_ne_upper_glazing"),
    ]},
}


GATES = {
    "identity": {"result": "pass", "evidence": (
        "SHA-256 of %s equals %s at the start, at resume (C/sha_check2.txt, 2026-12-07T06:36-05:00) and when this "
        "evaluator runs (recomputed below). Fresh open of the cache copy: scene 'Scene', collection "
        "'Asset_%s', root 'AssetRoot' (C/fresh_open.json)." % (ASSET_REL, EXPECTED_SHA, BID))},
    "reference_coverage": {"result": "fail", "evidence": (
        "Only the SW (Mall) face and the roof have adequate references (M01, M05, DD19, M04; LiDAR 2018, Esri). "
        "The NE face (75 m) and both end walls have no photograph at all; GIS entries and LiDAR constrain only "
        "door and skybridge-portal positions. Three of four elevations are unseen, and AGENTS.md says unseen "
        "elevations cannot be treated as verified. My own searches (viewpoint_coverage.json) found no "
        "NE or end-wall image.")},
    "no_unresolved_material_discrepancy": {"result": "pass", "evidence": (
        "On the referenced SW face and roof, every bay, window, arch, band, cornice and roof-hip element "
        "matches (window_counts.json, cmp_M01/DD19 sheets, cache M04/M05 sheets, LiDAR comparison). The known "
        "differences that remain (brick tone, tile saturation, PH1 2.7 m too far NE, sparse rooftop units) "
        "are minor and are deducted, not material mismatches. The unseen faces are handled by "
        "reference_coverage.")},
    "reopen": {"result": "pass", "evidence": (
        "My own headless fresh open of C/msee_r01_copy.blend in Blender 5.2.3 found the SHA correct, 917 objects "
        "and no load errors (C/fresh_open.json). The batch-2 job reopened the copy again without errors "
        "(C/bounds_r01.json, C/renders/interior/views_meta.json).")},
    "collection": {"result": "pass", "evidence": (
        "AssetRoot is an EMPTY with no parent and an identity matrix inside Asset_%s. Every object is parented "
        "under AssetRoot (not_under_root empty), and only the GIS shell is hidden from render "
        "(C/inspect_r01.json, C/fresh_open.json)." % BID)},
    "portability": {"result": "pass", "evidence": (
        "No linked libraries and no external image files (only Blender's internal Viewer images). Every mesh "
        "has procedural materials (C/fresh_open.json, C/inspect_r01.json).")},
    "no_footprint_regression": {"result": "pass", "evidence": (
        "The exterior wall outward faces lie at X'' +/-37.5 and Y' +/-17.34, exactly on the GIS FID646 "
        "75.0 x 34.7 m rectangle, with the same frame and orientation as the first-pass asset "
        "(C/msee_firstpass_8dc3743.blend, walls ~+/-37.5-37.72 / +/-17.4-17.55). Bounds grow only by the "
        "LiDAR-supported eave (+/-38.34 x +/-18.18 local) and the basements (z -12.0). The manifest bounds "
        "(x +/-37.2, y +/-40.19, z 0.02-16.575) are out of date and need a human update (discrepancy "
        "checklist items 10-11); this is not a regression.")},
}

FINDINGS = [
    {"facade_or_feature": "NE face (Northwestern Ave)", "priority": "high",
     "problem": "There is no photographic reference. The 18 / 18 / 10 + door schedule, the MSEE2 entrance and the "
                "ground-floor treatment are mirrored estimates, and the reference_coverage gate fails.",
     "required_correction": "Get a usable NE-face image (e.g. Google Street View along Northwestern Ave, kept "
                            "cache-only, or a new photo). Verify the window counts per floor, the entrance surround "
                            "and the 1F openings, and correct any differences."},
    {"facade_or_feature": "SE and NW end walls, skybridge portals", "priority": "high",
     "problem": "There is no photographic reference for either end wall. The window schedules and the portal "
                "surrounds are estimates; only the door and portal positions are constrained (GIS/LiDAR).",
     "required_correction": "Get images of both end walls (Street View from Northwestern Ave or the EE/Physics "
                            "courtyards, campus photos). Verify the 3F/2F/1F counts, the door surrounds and the "
                            "portal framing, and correct them."},
    {"facade_or_feature": "Brick (all faces)", "priority": "medium",
     "problem": "The brick is lighter and pinker/mauve than the warm red-brown of M01, DD19, M05 and EE_SV2025.",
     "required_correction": "Shift the brick base colour warmer and darker (less blue, lower value) and "
                            "re-check against cmp_M01 and cmp_DD19."},
    {"facade_or_feature": "Roof tile band", "priority": "low",
     "problem": "The tile is a saturated orange-red; the Esri orthophoto, DD19 and M05 show a muted red-brown.",
     "required_correction": "Desaturate and darken the tile slightly, then re-check against "
                            "cmp_ESRI_aerial_vs_p_roof and m_DD19."},
    {"facade_or_feature": "Roof penthouse PH1", "priority": "low",
     "problem": "PH1 extends to Y' +9.2 m; LiDAR gives +6.5 m.",
     "required_correction": "Trim PH1 to Y' -3.0..+6.5 m (LiDAR roof_spec)."},
    {"facade_or_feature": "Rooftop equipment", "priority": "low",
     "problem": "The NW half of the deck has far fewer units and stacks than the orthophoto and LiDAR show.",
     "required_correction": "Add the main units and stacks visible in LiDAR/Esri on the NW half of the deck."},
    {"facade_or_feature": "SW 1st floor openings", "priority": "low",
     "problem": "The lintel/opening grouping is only partly verifiable; M05 hints at longer continuous lintels.",
     "required_correction": "Re-check the 1F grouping against a clearer SW photo (e.g. a winter view) and "
                            "adjust it if the lintels are continuous."},
]

UNCERTAINTIES = [
    "NE face and both end walls: no photographs; their schedules can be neither confirmed nor refuted.",
    "Colour judgements compare photos taken in different light (M01 strong sun, DD19/M05 softer light) with "
    "renders under neutral sky light. The brick/tile deductions are kept small for this reason.",
    "Esri orthophoto positions include relief displacement; LiDAR roof_spec was used as the authority for roof "
    "dimensions and penthouse extents.",
    "The B012 lecture-hall details come from a search summary of the Purdue Registrar room page; the page "
    "itself was not opened.",
    "There are no floor plans (the BEP attachment is missing), so the whole interior layout is a labelled "
    "estimate apart from the photographed finishes.",
    "The sub-basement depth (-11.7 m) and its extent are not supported by any reference I found.",
]

EVIDENCE = [
    "viewpoint_coverage.json", "window_counts.json",
    "cmp_M01_vs_m_M01.jpg", "cmp_DD19_vs_m_DD19.jpg", "cmp_ESRI_aerial_vs_p_roof.jpg",
    "cache: %s/comparisons_cacheonly/cmp_M04_vs_m_M04.jpg" % CACHE,
    "cache: %s/comparisons_cacheonly/cmp_M05_vs_m_M05.jpg" % CACHE,
    "cache: %s/comparisons_cacheonly/cmp_EE_SV2025_vs_o_E.jpg" % CACHE,
    "cache: %s/renders/official/*.png (13-view official set)" % CACHE,
    "cache: %s/renders/views/*.jpg (matched, ortho, oblique, roof, close-ups)" % CACHE,
    "cache: %s/fresh_open.json, inspect_r01.json, inspect_firstpass.json, bounds_r01.json" % CACHE,
    "research/second_pass/buildings/%s/data/lidar/roof_spec.json" % BID,
]

REVIEWED_VIEWS = [
    "official: north, south, east, west, northeast, northwest, southeast, southwest, roof, eye_south, "
    "eye_north, eye_east, eye_west",
    "obliques: e_SW, e_NE, e_SE, e_NW", "ortho: o_S, o_W, o_N, o_E", "roof: p_roof, x_roof_oblique, "
    "x_roof_oblique_e", "matched: m_M01, m_DD19, m_M04, m_M05",
    "close-ups: x_arch_detail, x_sw_upper_glazing, x_sw_gf_glazing, x_sw_bay8, x_ne_upper_glazing, "
    "x_eave_corner_w, x_portal_se, x_portal_nw, x_ne_entrance, x_se_end, x_nw_end",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def score_block(block):
    crit, total = {}, 0.0
    for name, c in block.items():
        lost = sum(d["points"] for d in c["deductions"])
        awarded = c["max"] - lost
        total += awarded
        crit[name] = {"max": c["max"], "awarded": awarded, "deductions": c["deductions"]}
    return crit, total


def main():
    sha = sha256(os.path.join(REPO, ASSET_REL))
    valid = sha == EXPECTED_SHA
    ext_crit, ext_score = score_block(EXTERIOR)
    int_crit, int_score = score_block(INTERIOR)
    gates_pass = all(g["result"] == "pass" for g in GATES.values())
    accepted = bool(valid and ext_score >= THRESHOLD and gates_pass)
    int_accepted = bool(valid and int_score >= THRESHOLD)
    result = {
        "building_id": BID, "revision": "r01", "asset_path": ASSET_REL, "asset_sha256": sha,
        "reviewer": "Independent second-pass visual review agent (MSEE Independent Reviewer r01)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "review_type": "primary", "review_mode": "exterior and interior",
        "score": ext_score, "max_score": 10, "criteria": ext_crit,
        "evidence": EVIDENCE, "reviewed_views": REVIEWED_VIEWS,
        "findings": FINDINGS, "uncertainties": UNCERTAINTIES, "gates": GATES,
        "acceptance_threshold": THRESHOLD, "threshold_approval": THRESHOLD_APPROVAL,
        "accepted": accepted,
        "interior": {"score": int_score, "max_score": 10, "criteria": int_crit, "findings": INT_FINDINGS,
                     "evidence": INT_EVIDENCE, "reviewed_views": INT_VIEWS, "accepted": int_accepted},
        "overall_accepted": bool(accepted and int_accepted),
        "valid": valid,
    }
    if not valid:
        result["invalid_reason"] = "asset SHA changed during the review: %s != %s" % (sha, EXPECTED_SHA)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print("exterior %.4f interior %.4f accepted %s interior_accepted %s gates_pass %s valid %s" % (
        ext_score, int_score, accepted, int_accepted, gates_pass, valid))



# ---------------------------------------------------------------- interior (separate score, rule 8)
CC = CACHE + "/comparisons_cacheonly/"
INTERIOR = {
    "floor_levels_slabs": {"max": 3.0, "deductions": [
        D(0.10, "The sub-basement floor at z -11.7 m (6.85 m floor-to-floor, about 6.55 m clear) and its "
                "X'' +/-22.26 x Y' +/-10 footprint have no source: P01 supports only the existence of the level. "
                "The very tall plant room is a labelled but unsupported estimate. Every other level checks out: "
                "slab tops 0 / 6.31 / 10.79 / 15.27 match GIS G/F02/F03/R; ceilings 3.60 / 9.31 / 13.64 sit "
                "above the window heads 2.75 / 8.79 / 12.93; the 2F slab is omitted over atrium bays 8-11, "
                "behind the tall bays and the arch; B -4.85 has no windows, which agrees with M01/M04/M05.",
          "P01 (BEP level list); GIS FID646 floor attributes; my ray probes in C/bounds_r01.json and "
          "C/bounds_summary.txt (18 bays x 3 rows)",
          "c_cross_atrium, c_cross_lecture, c_cross_rice, c_long_mid, c_long_sw, c_long_ne"),
    ]},
    "layout_follows_evidence": {"max": 3.0, "deductions": [
        D(0.15, "The Max W. Brown Atrium photo shows the glass-fronted, wood-lined cafe just beyond the left "
                "(NE-side) end of the lettering wall, under a dark LED-strip ceiling. In the model the lettering "
                "is on the atrium's SE end wall (X'' 7.33) and the cafe is across the corridor at X'' "
                "-3.71..3.71, behind and to the left of a viewer facing the letters. Their relationship "
                "contradicts the only photograph of the space.",
          "ECE2019_BROWN (cache only); cache sheets %scmp_BROWN_vs_i_letter_b.jpg and "
          "%scmp_BROWN_vs_i_atrium_se.jpg" % (CC, CC),
          "i_letter_b, i_atrium_se, i_atrium_ne, p_1F"),
        D(0.10, "B012 lecture hall: the 6 x 16 = 96 stations (REGISTRAR_B012 lead) fill only the middle ~6 m of "
                "the 14.84 m room. The rear ~6.3 m (X'' -29.68..-23.3) is an empty platform raised 0.75 m, which "
                "is implausible for a tiered hall: tiers normally run to the rear wall, or the room is smaller.",
          "REGISTRAR_B012 search lead (96 tiered fixed stations); C/bounds_summary.txt probes (bays 2-3 top "
          "tier -4.10 with no seats)",
          "p_B, i_lecture_B, c_cross_lecture, c_long_sw"),
    ]},
    "signature_spaces": {"max": 2.0, "deductions": [
        D(0.20, "Brown Atrium feature wall composition. In the photo, bright brushed-metal title-case letters "
                "('Max W. Brown Atrium', cap height about 0.4 m) sit high on a one-storey light blue-grey wall, "
                "directly below a beige stone band or soffit. In the model, smaller (0.24 m), widely spaced, "
                "upper-case, low-contrast letters sit at z 2.25-2.49 on a two-storey slate wall, with the stone "
                "band 3.7 m higher at about 6.2 m. The stair, stone base, LED-strip ceiling and arch glazing do "
                "match.",
          "ECE2019_BROWN (cache only); %scmp_BROWN_vs_i_atrium_se.jpg; lettering bbox in "
          "C/renders/interior/views_meta.json" % CC,
          "i_letter_b, i_atrium_se, i_atrium_gallery, i_atrium_arch"),
        D(0.20, "Bill and Shirley Rice Design Studio: the room's defining feature in its only photo, the "
                "brushed-metal 'Bill and Shirley Rice Design Studio' lettering on the band, is missing. The band "
                "is plain on every wall, and the only lettering object in the asset is the atrium's. The "
                "dossier's claim of a 'maroon upper band with letters' is not met.",
          "ECE2019_RICE (cache only); %scmp_RICE_vs_i_rice.jpg and %scmp_RICE_vs_i_rice_back.jpg; object list "
          "in C/inspect_r01.json (only MSEE2_atrium_lettering)" % (CC, CC),
          "i_rice, i_rice_back, c_cross_rice"),
    ]},
    "materials_ceilings_lighting": {"max": 2.0, "deductions": [
        D(0.15, "The Brown Atrium feature walls are a dark slate. The photo shows a light, cool blue-grey that "
                "reads lighter than a person's skin tones and close to the stone band in value.",
          "ECE2019_BROWN (cache only); %scmp_BROWN_vs_i_letter_b.jpg" % CC,
          "i_letter_b, i_atrium_se, i_atrium_arch, i_atrium_gallery"),
        D(0.05, "The Rice studio band is brick maroon-red; the photo shows a plum/magenta band.",
          "ECE2019_RICE (cache only); %scmp_RICE_vs_i_rice.jpg" % CC, "i_rice, i_rice_back"),
        D(0.05, "Rice studio fit-out details. The chair shells are dark grey (light grey with blue seats in the "
                "photo), the red lounge armchairs replace maroon swivel tablet chairs, and the white lay-in "
                "troffer grid is unverified (the photo shows downlights just above the band).",
          "ECE2019_RICE (cache only)", "i_rice, i_rice_back"),
        D(0.10, "The corridors do not match the ECN corridor photo. The model has a matte grey-beige tile floor "
                "(the photo shows glossy light resilient flooring), square/2x4 lensed troffers (narrow linear "
                "fixtures), dark-stained doors with no vision panels (medium wood doors with narrow vision "
                "panels in steel frames), and a much dimmer overall light level.",
          "ECN_HALL (cache only); %scmp_ECNHALL_vs_i_corridor_1F.jpg" % CC,
          "i_corridor_1F, i_corridor_3F"),
    ]},
}

INT_FINDINGS = [
    {"facade_or_feature": "Interior: Rice Design Studio lettering", "priority": "high",
     "problem": "The 'Bill and Shirley Rice Design Studio' brushed-metal lettering on the upper band is missing.",
     "required_correction": "Add title-case brushed-metal letters (about 0.3-0.4 m cap height) centred on the band "
                            "of the wall that faces the table rows. Use the photo's layout, with the wood double "
                            "door to the left."},
    {"facade_or_feature": "Interior: Max W. Brown Atrium feature wall", "priority": "high",
     "problem": "The lettering is small, upper-case and low-contrast, low on a two-storey dark slate wall, with the "
                "stone band 3.7 m above it. The photo shows bright title-case letters high on a one-storey light "
                "blue-grey wall directly below a stone band or soffit.",
     "required_correction": "Use 'Max W. Brown Atrium' in title case, brushed metal, about 0.4 m caps, on a light "
                            "cool blue-grey wall. Put the beige stone band or soffit just above the letters at "
                            "about 3.3-3.8 m, e.g. by placing the letters under the 2F gallery or bridge edge."},
    {"facade_or_feature": "Interior: cafe position relative to the lettering wall", "priority": "medium",
     "problem": "In the photo the cafe's glass front is visible just beyond the left end of the lettering wall; in "
                "the model it is across the corridor, behind a viewer facing the letters.",
     "required_correction": "Rearrange the lettering wall and the cafe so the cafe storefront adjoins the left "
                            "(NE/corridor) end of the lettering wall at a slightly deeper plane. For example, put "
                            "the letters on a wall facing SW under the 2F on the NE side, with the cafe beside it. "
                            "Then re-match the ECE2019_BROWN viewpoint."},
    {"facade_or_feature": "Interior: atrium wall colour", "priority": "medium",
     "problem": "MSEE2_paint_bluegrey renders as a dark slate; the photo shows a light cool blue-grey.",
     "required_correction": "Raise the value and lower the saturation of the atrium wall paint (light cool "
                            "blue-grey), and re-check it against the photo at a matching exposure."},
    {"facade_or_feature": "Interior: corridor finishes", "priority": "low",
     "problem": "The tile floor is matte, the doors are dark with no vision panels, the fixtures are square or 2x4, "
                "and the corridors are dim, compared with the ECN corridor photo.",
     "required_correction": "Use a glossy light VCT, medium-tone wood doors with narrow vision panels in steel "
                            "frames, and linear fixtures, and raise the corridor light level."},
    {"facade_or_feature": "Interior: B012 lecture hall", "priority": "low",
     "problem": "The rear ~6.3 m of the hall is an empty raised platform; the 96 stations occupy only the middle "
                "6 m.",
     "required_correction": "Spread the 6 rows of tiers to the rear wall (larger row pitch), or shorten the room "
                            "and give the rear zone to the storage room next to it."},
    {"facade_or_feature": "Interior: Rice studio colours and furniture", "priority": "low",
     "problem": "The band is brick-red, not plum; the chairs are dark grey, not light grey; there are lounge "
                "armchairs instead of maroon tablet chairs.",
     "required_correction": "Shift the band to plum/magenta, lighten the chair shells, and swap the armchairs for "
                            "maroon swivel tablet chairs."},
    {"facade_or_feature": "Interior: sub-basement", "priority": "low",
     "problem": "Its depth (-11.7 m, 6.55 m clear) and footprint are unsupported.",
     "required_correction": "Find evidence (BEP Attachment 2, a physical facilities sheet), or reduce it to a "
                            "typical plant-room height of about 4.5-5 m clear and keep it labelled as an "
                            "estimate."},
]

INT_EVIDENCE = [
    "sheet_interior_atrium_cafe.jpg", "sheet_interior_rooms.jpg", "sheet_cutaways.jpg", "sheet_plans.jpg",
    "cache: %scmp_BROWN_vs_i_letter_b.jpg" % CC, "cache: %scmp_BROWN_vs_i_atrium_se.jpg" % CC,
    "cache: %scmp_RICE_vs_i_rice.jpg" % CC, "cache: %scmp_RICE_vs_i_rice_back.jpg" % CC,
    "cache: %scmp_ECNHALL_vs_i_corridor_1F.jpg" % CC,
    "cache: %s/renders/interior/*.jpg and views_meta.json (camera frames, lettering bbox)" % CACHE,
    "cache: %s/bounds_r01.json, bounds_summary.txt (slab/ceiling ray probes, object bounds)" % CACHE,
    "research/second_pass/buildings/%s/interior_layout.md (labelled estimates checked)" % BID,
]

INT_VIEWS = [
    "atrium/cafe: i_letter_b, i_atrium_se, i_atrium_arch, i_atrium_ne, i_atrium_gallery, i_cafe "
    "(i_letter_a skipped: camera free distance 0)",
    "rooms: i_rice, i_rice_back, i_lecture_B, i_corridor_1F, i_corridor_3F, i_office_2F",
    "cutaways: c_long_mid, c_long_sw, c_long_ne (long axis); c_cross_atrium, c_cross_lecture, c_cross_rice "
    "(cross axis)",
    "plans: p_B, p_1F, p_2F",
    "glazing close-ups (exterior set): x_sw_upper_glazing, x_sw_gf_glazing, x_sw_bay8, x_ne_upper_glazing",
]


if __name__ == "__main__":
    main()
