"""Reviewer evaluator for Lambertus Hall r03 (primary review, exterior and interior).
Sums the awarded points (unrounded) and writes result.json next to this file. Run: python evaluator.py"""
import hashlib
import json
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSET = "modular/buildings/lambertus_hall.blend"
EXPECTED = "2010f0304f4c65fdfc03112d6064ce3d0b2fa658b8971d220207b4e7d40e51f2"
R = "audit/lambertus_hall/second_pass/review_r03/"
THRESHOLD_APPROVAL = ("User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out "
                      "how to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the "
                      "highest you can make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 "
                      "sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished "
                      "as 'best achievable' (not accepted) per the same instruction.")


def D(points, reason, evidence, view):
    return {"points": points, "reason": reason, "evidence": evidence, "view": view}


def crit(mx, deds):
    return {"max": mx, "awarded": mx - sum(d["points"] for d in deds), "deductions": deds}


criteria = {
    "windows_and_openings": crit(3.0, [
        D(0.25, "West S notch: the L3, L4 and L5 floor slabs run about 0.25-0.5 m west of the notch glass plane (x -2.347). "
                "In every west view they read as dark wedge-shaped ledges sticking out of the full-height glazed slot. "
                "This is a slab crossing outside the glazing, not a glazed slot.",
          "zoom_ded_west and ennead_exterior_0007: the notch slots are clean, flush, dark full-height glazing with no ledges. "
          "Ray probe probe_notch2.json: at y -12.5, x -2.6 the rays hit 'Interior | L3/L4/L5 floor slab' at z 8.4 / 12.4 / 16.2, west of the glass",
          "rv_west_front_S, rv_west_front_M, rv_gl_west_S_L2L4, notch_crop.jpg, official/eye_west"),
        D(0.1, "NW projection north face: the meeting-room front is 2 lites wide; the research schedule gives a 3-lite L1 "
               "meeting-room window at x -2.0..2.2.",
          "README split-research section 2 (north elevation, NW projection)", "rv_north_front, official/eye_north"),
        D(0.05, "Window counts and positions on every face match the schedules (window_counts.md). The N and E heads, sills and "
                "transoms rest on the plans only (no photo), so full marks are not supported.",
          "coverage_matrix.md, GAP-01", "rv_east_front, rv_north_front"),
    ]),
    "signature_architecture": crit(2.5, [
        D(0.15, "The S-notch slab ledges break the clean vertical slot rhythm between the brick segments, which is the defining "
                "west-facade move (the same defect as above, counted here for its effect on the signature).",
          "zoom_ded_west", "rv_m_zoom_ded_west, rv_west_front_S"),
        D(0.1, "The 'LAMBERTUS HALL' letters render as pale silver with little contrast. In the photos they are dark "
               "grey/bronze raised letters that read strongly against the brick.",
          "crop_e0007_brick, zoom_ded_west", "rv_west_front_S, cmp_ext_0007_brick.jpg"),
        D(0.05, "The NW projection and vestibule are plan-only (no photo); the form is plausible but not verifiable.",
          "README north facade, GAP-01", "rv_north_front"),
    ]),
    "proportions_massing_roof": crit(2.0, [
        D(0.1, "The N and E elevation heights and band datums are transferred from the measured west facade; there is no "
               "photo of those faces, so the supported points are reduced.",
          "README remaining gaps", "official/east, official/north"),
        D(0.05, "Roof equipment matches the ortho well (trunk duct, the 4 north plenums, the screened RTU, the SE box). The "
                "small west hood pair at y -27.9..-25.6 is weak in the render.",
          "indiana_ortho_2023_lmbs, README section 3", "official/roof, rv_roof_obl_se, cmp_ortho_roof.jpg"),
    ]),
    "materials_and_colour": crit(1.5, [
        D(0.2, "The brick reads as a dull mauve/purplish brown with weak unit variation. Glen-Gery 160-M in the photos is a "
               "warm orange-red with clearly darker flashed units.",
          "crop_e0007_brick, brickworks_160m, zoom_ded_west", "cmp_ext_0007_brick.jpg, rv_west_front_S, official/eye_south"),
        D(0.1, "The roof membrane renders as mid/light grey; in the 2023 ortho it is dark charcoal with pale crickets.",
          "indiana_ortho_2023_lmbs", "cmp_ortho_roof.jpg, rv_roof_obl_nw"),
        D(0.05, "Letter finish too light (see signature).", "crop_e0007_brick", "rv_west_front_S"),
    ]),
    "consistency_across_views": crit(1.0, [
        D(0.1, "The two west notches are built differently. The N notch has spandrel/transom bands at the slab lines and the "
               "slabs stay behind the glass. The S notch has no spandrels, and its slabs pass through the glass plane.",
          "probe_notch2.json (N: frames at z 8.0-8.5, 12.0-12.5, 15.8-16.3; S: slabs at x -2.6)", "rv_west_front_M, rv_west_front_S"),
        D(0.05, "The exterior glass shows bright LED-strip streaks in every bay, reading as a night-time interior on a "
                "daylight facade. The photos show dark glass with only faint interior detail.",
          "ennead_exterior_0007, zoom_ded_west", "official/eye_west, rv_west_front_N"),
    ]),
}

interior_criteria = {
    "floor_levels_slabs": crit(3.0, [
        D(0.3, "The S west-notch slabs at L3/L4/L5 extend outside the glazing (visible from outside). Elsewhere the levels "
               "(0/4.4/8.4/12.4/16.2/20.3) sit behind the measured spandrels, and the L2 voids are right.",
          "ennead_0007_vertical_scale, probe_notch2.json", "rv_west_front_S, rv_cut_x6_section"),
        D(0.1, "The passage floor fall and the 2-3 risers to the NE stair landing are not modelled (documented by the modeler).",
          "plan_BC_north_lobby_grid", "rv_int_north_lobby_E"),
    ]),
    "layout_follows_evidence": crit(3.0, [
        D(0.4, "A green L2 catwalk (x 9.0-10.6) runs the length of the Build@Scale high bay. Plan C draws no catwalk in the "
               "Lambertus high-bay void: the void meets the L2 office-strip wall directly, and the only catwalk with stair "
               "('DN') on plan C is in the Dudley east-west high bay. The Lambertus photo ennead_int0028 shows no catwalk "
               "on the east side. The catwalk rests on bsa_n248/n266/ennead_6866, which interior_layout.md itself "
               "re-attributes to Dudley.",
          "plan_C_level2.jpg, ennead_int0028, interior_layout.md split-research section 1 note", "rv_int_highbay_from_N, m_ennead_int0028, rv_cut_z_L2"),
        D(0.1, "The high-bay floor centre is mostly empty (timber stacks only). int0028 shows a dense machine-tool floor "
               "(lathes, mills, carts) across the middle of the bay.",
          "ennead_int0028", "m_ennead_int0028"),
        D(0.05, "L3/L5 furniture and room uses are plan-colour estimates (labelled); acceptable, but the supported points are reduced.",
          "interior_layout.md", "rv_int_l3_corridor, rv_int_l5_lab"),
    ]),
    "signature_spaces": crit(2.0, [
        D(0.2, "High bay against ennead_int0028: the photo shows bright white walls, an exposed deck with dense grey ductwork "
               "and pipe runs, and yellow runway beams on both sides. The model has the crane and round pendants, but an "
               "invented green catwalk, sparse services and a dim grey volume.",
          "ennead_int0028, purdue_ie_lightsout", "m_ennead_int0028, rv_int_highbay_from_N"),
        D(0.1, "East-notch alcove against bsa_n292: the teal wall, banquette and table are right. But the chairs are solid "
               "white blocks (photo: white mesh shell chairs on thin legs), the exposed duct and grille ceiling is missing, "
               "and the curtain-wall mullions are black where the photo shows white/light frames on the interior.",
          "bsa_n292", "m_bsa_n292, rv_int_alcove_N"),
        D(0.1, "L4 teaching lab against ennead_dsc6339: the benches, cord drops and tile ceiling are right. Missing: the "
               "instrument shelves with test gear above the benches, the exposed concrete perimeter columns and the "
               "full-height white-framed window wall. The model's floor is light grey where the photo shows a dark floor.",
          "ennead_dsc6339", "m_ennead_dsc6339, rv_int_l4_teaching"),
    ]),
    "materials_ceilings_lighting": crit(2.0, [
        D(0.3, "Interiors read dim and grey throughout (high bay, alcoves, labs) against the bright, white, well-lit photos; "
               "the walls look mid-grey at review exposure.",
          "ennead_int0028, bsa_n292, ennead_dsc6339", "m_ennead_int0028, m_bsa_n292, rv_int_l3_corridor"),
        D(0.2, "Furniture is blocky (box chairs, slab monitors) and frame colours are off: interior curtain-wall frames are "
               "black where the photos show white/clear ones, and the dsc6339 floor is the wrong tone.",
          "bsa_n292, ennead_dsc6339", "m_bsa_n292, m_ennead_dsc6339"),
        D(0.05, "Bright LED streaks are visible through the exterior glazing in daylight views (see the exterior consistency deduction).",
          "ennead_exterior_0007", "official/eye_west"),
    ]),
}

score = sum(c["awarded"] for c in criteria.values())
iscore = sum(c["awarded"] for c in interior_criteria.values())

findings = [
    {"facade_or_feature": "West S notch (y -14.8..-10.3)", "priority": "high",
     "problem": "L3/L4/L5 floor slabs extend 0.25-0.5 m west of the notch glass (glass x -2.347; slab hit at x -2.6). They read as dark ledges sticking out of the glazed slot in every west view.",
     "required_correction": "Trim the L3-L5 slabs (and any slab-edge trim) to stop at least 0.05 m inside the S-notch glass plane, as in the N notch. Give the S notch the same spandrel/transom bands at z 8.0-8.5, 12.0-12.5 and 15.8-16.3 as the N notch. Re-render rv_west_front_S / eye_west to confirm."},
    {"facade_or_feature": "Build@Scale high bay: L2 catwalk", "priority": "high",
     "problem": "The green grating catwalk (x 9.0-10.6, deck z 4.25-4.40) is not on plan C for Lambertus and is absent in ennead_int0028. It was taken from Dudley high-bay photos (bsa_n248/n266, ennead_6866), which interior_layout.md re-attributes to Dudley.",
     "required_correction": "Remove the catwalk, its rails and stringers. Let the L2 office-strip west wall face the high bay directly as on plan C (glazed openings into the strip offices as seen at the left of int0028). Update interior_layout.md to drop the catwalk evidence."},
    {"facade_or_feature": "High bay character (int0028)", "priority": "medium",
     "problem": "The high bay reads dim and grey with sparse services. The photo shows bright white walls, an exposed grey deck with dense ducts and pipes, yellow runway beams on both long sides, and a dense machine-tool floor in the middle.",
     "required_correction": "Use white wall paint (~0.8 albedo). Add exposed deck ribs plus 2-3 duct and pipe runs across the bay. Show the runway beams on both sides. Populate the mid-bay with machine tools (lathes, mills, carts) per int0028. Raise the interior light level until matched views approach the photo brightness."},
    {"facade_or_feature": "Brick colour (all faces)", "priority": "medium",
     "problem": "The brick reads as dull mauve/purplish brown with weak variation. Glen-Gery 160-M in the photos is a warm orange-red with darker flashed units.",
     "required_correction": "Shift the base brick toward a warmer orange-red (hue about 10-15 deg, higher saturation, e.g. linear base about (0.42,0.12,0.05)). Raise the share of darker flashed units to about 10-15 %, with stronger contrast. Check against cmp_ext_0007_brick.jpg in the same sun."},
    {"facade_or_feature": "West S-pier letters", "priority": "low",
     "problem": "The 'LAMBERTUS HALL' letters render pale silver with low contrast; in the photos they are dark grey/bronze.",
     "required_correction": "Change the letter material to a dark bronze/charcoal satin metal (about 0.06-0.08 albedo, metallic 1, roughness 0.35)."},
    {"facade_or_feature": "Roof membrane", "priority": "low",
     "problem": "The membrane is mid/light grey; in the 2023 ortho it is dark charcoal.",
     "required_correction": "Darken the membrane base to about 0.04-0.05 linear, keeping the pale cricket lines."},
    {"facade_or_feature": "Exterior glazing read", "priority": "low",
     "problem": "Bright LED strips show through every west bay in daylight views; the photos read as dark reflective glass with faint interior detail.",
     "required_correction": "Lower the emissive strength of the interior lights seen through exterior glass (or the light-path visibility to camera through glass) so daylight exterior views read like the photos."},
    {"facade_or_feature": "East-notch alcoves (bsa_n292)", "priority": "low",
     "problem": "The curtain-wall frames are black on the interior (photo: white/light); the chairs are solid white blocks (photo: mesh shell chairs on thin legs); the exposed duct and grille ceiling is missing.",
     "required_correction": "Give the notch curtain-wall frames a white/clear-anodised interior finish. Model shell chairs with thin legs. Add the exposed rectangular duct with return grille under the L2 header as in bsa_n292."},
    {"facade_or_feature": "L4 teaching lab (dsc6339)", "priority": "low",
     "problem": "Missing the instrument shelves with test gear above the benches and the exposed concrete perimeter columns; the floor is light grey where the photo shows dark.",
     "required_correction": "Add a raised instrument shelf with boxes (oscilloscopes, power supplies) on each bench, round/square board-formed concrete columns at the west wall, and a dark grey resilient floor in the teaching labs."},
    {"facade_or_feature": "NW projection north face", "priority": "low",
     "problem": "The meeting-room front is 2 lites wide; the research schedule gives a 3-lite window at x -2.0..2.2.",
     "required_correction": "Split the meeting-room glazing into 3 equal lites between x -2.0 and 2.2, or record why 2 lites was chosen."},
]

top_level = {
    "building_id": "lambertus_hall",
    "revision": "r03",
    "asset_path": ASSET,
    "reviewer": "independent second-pass reviewer (primary, session round 1), review_r03",
    "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "review_type": "primary",
    "review_mode": "exterior_and_interior",
}

sha = hashlib.sha256(open(os.path.join(ROOT, ASSET), "rb").read()).hexdigest()
valid = sha == EXPECTED

gates = {
    "identity": {"result": "pass", "evidence": f"{ASSET} SHA-256 {sha} matches the assigned r03 SHA; cache copy has the same SHA; Asset_lambertus_hall / AssetRoot model Lambertus Hall (FID 433) only, the south face being the party line with the Dudley hinge (FID 432)."},
    "reference_coverage": {"result": "fail", "evidence": "West facade and roof are covered by photos and the measured 2023 ortho; floors by BSA plans A-F and the IE L1 CAD plan. There is still no ground-level photo of the North or East elevation (research GAP-01, HANDOFF), so those faces rest on plans, ortho and transferred west datums."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "Two documented-evidence contradictions remain. (1) The west S-notch L3-L5 slabs protrude outside the glazing (probe_notch2.json; rv_west_front_S); the photos show clean slots. (2) The high-bay L2 catwalk is not on plan C for Lambertus and not in ennead_int0028; it comes from Dudley photos."},
    "reopen": {"result": "pass", "evidence": R + "fresh_open_review.json: reviewer's own fresh open of the cache copy in Blender 5.2.3, exit 0; 515 objects / 514 meshes; file saved by (5,2,45), not 5.3."},
    "collection": {"result": "pass", "evidence": R + "fresh_open_review.json: collection Asset_lambertus_hall present with AssetRoot at identity transform; all objects parented."},
    "portability": {"result": "pass", "evidence": R + "fresh_open_review.json / inspect_full.json: no linked libraries, no external images, 53 procedural materials, no object without a material."},
    "no_footprint_regression": {"result": "pass", "evidence": "World bounds x -4.371..24.65, y -34.197..35.736, z 0..22.8 are the same as r02 in plan (x max = east canopy). Shell vertices lie a median 0.003 m / max 0.71 m from the GIS FID 433 ring (rv_probe_ring.py; north-face 0.3 m micro-jogs simplified)."},
}

result = dict(top_level)
result.update({
    "asset_sha256": sha,
    "score": score,
    "exterior_score": score,
    "interior_score": iscore,
    "max_score": 10,
    "criteria": criteria,
    "evidence": [
        R + "cmp_ext_0007_brick.jpg", R + "cmp_zoom_ded_west.jpg", R + "cmp_ortho_roof.jpg",
        R + "window_counts.md", R + "viewpoint_coverage.json", R + "probe_notch2.json",
        R + "fresh_open_review.json", R + "inspect_full.json",
        R + "renders/off_a.jpg", R + "renders/off_eye.jpg", R + "renders/rv_closeups.jpg",
        R + "renders/rv_glazing.jpg", R + "renders/notch_crop.jpg", R + "renders/east_crop.jpg",
    ],
    "reviewed_views": [
        "official/{west,east,north,south,northwest,northeast,southwest,southeast,roof,eye_west,eye_north,eye_east,eye_south} (sp_render, 1000 px, 16 spp)",
        "rv closeups: rv_east_front, rv_east_obl_ne, rv_east_obl_se, rv_m_dedication, rv_m_zoom_ded_west, rv_north_front, rv_roof_obl_nw, rv_roof_obl_se, rv_west_front_M, rv_west_front_N, rv_west_front_S, rv_west_obl_nw, rv_west_obl_sw",
        "rv glazing: rv_gl_east_notch_N, rv_gl_north_lobby, rv_gl_west_N_L1, rv_gl_west_S_L2L4",
        "rv matched: m_ennead_ext_0007",
    ],
    "findings": findings,
    "uncertainties": [
        "N and E elevations have no ground-level photo; window schedules match the plans, but heads, sills and transoms are transferred from the west.",
        "Brick and roof colour judgments compare a grey-sky render with sunlit photos; the hue shift (mauve vs orange-red) is beyond lighting differences, but the exact target is approximate.",
        "Absence of the catwalk is inferred from plan C (no walkway in the Lambertus void; the Dudley high bay has one drawn) and from ennead_int0028. If the modeler has other Lambertus-specific evidence of a catwalk, cite it.",
        "NW projection meeting-room lite count (3 vs 2) rests on a research reading of plan B.",
    ],
    "gates": gates,
    "acceptance_threshold": 9.5,
    "threshold_approval": THRESHOLD_APPROVAL,
})
result["accepted"] = bool(score >= 9.5 and all(g["result"] == "pass" for g in gates.values()))
result["interior"] = {
    "score": iscore,
    "max_score": 10,
    "criteria": interior_criteria,
    "findings": [f for f in findings if f["facade_or_feature"].startswith(("Build@Scale", "High bay", "East-notch", "L4", "West S notch"))],
    "evidence": [R + "cmp_int0028.jpg", R + "cmp_bsa_n292.jpg", R + "cmp_dsc6339.jpg", R + "renders/rv_interior.jpg",
                 R + "renders/rv_matched.jpg", R + "renders/rv_cutaways.jpg", "audit/lambertus_hall/second_pass/sources/plan_C_level2.jpg"],
    "reviewed_views": ["m_ennead_int0028", "m_bsa_n292", "m_ennead_dsc6339", "m_bsa_n266 (Dudley photo, context only)",
                       "rv_int_alcove_N", "rv_int_highbay_from_N", "rv_int_l3_corridor", "rv_int_l4_teaching", "rv_int_l5_lab",
                       "rv_int_north_lobby_E", "rv_cut_x6_section", "rv_cut_y_m15_section", "rv_cut_y12_section",
                       "rv_cut_z_L1", "rv_cut_z_L2", "rv_cut_z_L4", "rv_cut_west_oblique"],
    "accepted": bool(iscore >= 9.5),
    "scope_exclusions": ["Basement (floor about -4.5 m, LMBS B257 etc.): fully below grade, documented in interior_layout.md 'Below grade (not modelled: sp_render ground constraint)'; not scored."],
}
result["overall_accepted"] = bool(result["accepted"] and result["interior"]["accepted"])
result["valid"] = valid

json.dump(result, open(os.path.join(HERE, "result.json"), "w"), indent=1)
print("exterior", round(score, 4), "interior", round(iscore, 4), "accepted", result["accepted"], "valid", valid)
