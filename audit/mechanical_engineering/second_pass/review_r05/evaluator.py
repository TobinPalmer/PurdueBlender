"""Independent primary review of mechanical_engineering r05 -> result.json (sums unrounded points)."""
import json, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
RV = "audit/mechanical_engineering/second_pass/review_r05/"
CACHE = "cache/mechanical_engineering/review_r05/"   # reviewer renders of the byte-identical copy
SRC = "audit/mechanical_engineering/second_pass/sources/"
ADD = "audit/mechanical_engineering/second_pass/additional_sources_2026-11-03/"
DOS = "research/second_pass/buildings/mechanical_engineering/"
MOD = "audit/mechanical_engineering/second_pass/r05/comparisons/"


def d(points, reason, evidence, view):
    return {"points": points, "reason": reason, "evidence": evidence, "view": view}


criteria = {
    "windows_openings": {"label": "Windows and openings", "max": 3.0, "deductions": [
        d(0.25, "Gatewood mall-wing (g1) pilaster bays: model shows ONE narrow 2-light F1 window and ONE 2x3 F2 window per bay. "
                "M02, M24 and I17 show wide, large-glass modern aluminium units (paired narrow tall F1 windows, wide 3-part F2 windows with slender "
                "mullions/transoms) that fill much more of each bay; the model's Gatewood glazing reads as a copy of the 1932 sash style and far too small.",
          ["M02 " + DOS + "sources/commons_2024.jpg", "M24 " + ADD + "schooldesigns_01.jpg", "I17 " + SRC + "scholer/scholer_0727-35_gatewood_exterior.jpg",
           DOS + "facade_and_detail_schedules.md 1.D"], [RV + "cmp_gatewood.jpg", CACHE + "views/rv_gw_portal_frontal.png", CACHE + "views/rv_gw_windows.png"]),
        d(0.10, "1942 NE alley face: glass-block stair window over the east entrance is about 4 x 7 blocks and narrow, schedule (from M07/plans) gives an "
                "8-col x 12-row glass-block panel; the office windows are 2x2 large panes instead of 2x3 sash.",
          [DOS + "facade_and_detail_schedules.md 1.B", "M05-M07 " + DOS + "sources/study_2015_pdf_page_65.png"], [RV + "rv_east_1942.jpg"]),
        d(0.15, "Rear faces (Gatewood W/S, 1929 NE/SE/SW, 1942 SE, 1932 SE court face) have only aerial/plan evidence; counts follow the plan schedule "
                "but cannot be verified as observed facades, so full points are not supported.",
          [RV + "viewpoint_coverage.json", "M17", "M18", "I02-I05"], [RV + "rv_gw_south.jpg", RV + "rv_south_rear.jpg"]),
    ]},
    "signature_architecture": {"label": "Signature architecture", "max": 2.5, "deductions": [
        d(0.15, "1932 pavilion crest is a vertical shield-like panel (taller than wide). M20/M21/M23 and the dossier show a horizontally elongated "
                "octagon (~1.6 x 0.9 m, width:height ~1.8:1) with molded frame and central medallion.",
          ["M20 " + SRC + "portal_2025/ren22_p01_portal_carving_closeup.jpg", "M21 " + ADD + "gallery_12_2048.jpg", DOS + "facade_and_detail_schedules.md 2.8 / 5"],
          [RV + "cmp_portal.jpg", CACHE + "views/rv_m21_portal_frontal.png"]),
        d(0.15, "1932 portal arch reads as a thick plain flat surround with a few lumpy carved blocks and a small fanlight. In M20/M21 the fanlight "
                "spans nearly the full door-frame width (R1 ~1.0 m), the arch has a continuous foliate/rosette band and carved imposts, and the smooth "
                "outer ring is slimmer relative to the opening.",
          ["M20", "M21", DOS + "facade_and_detail_schedules.md 2 / 5 (R3/door_half = 1.94)"], [RV + "cmp_portal.jpg", CACHE + "views/rv_m20_portal_up.png"]),
        d(0.10, "Rooftop penthouses still simplified boxes (r04 E10 not addressed): 1932 central stair/elevator penthouse and the Gatewood SW mechanical "
                "penthouse lack the brick/louver detailing and units seen in M13/M16/M17.",
          ["M16 " + SRC + "aerial_2022/ren22_p03_aerial_unannotated.jpg", "M17 " + SRC + "aerial_2023/indiana_igio_2023_ortho_6in.jpg"],
          [RV + "cmp_m17_roof.jpg", RV + "cmp_aerial_corner.jpg"]),
        d(0.05, "1942 east entrance bay: recessed diagonal-diamond brick panels under the parapet coping (schedule 1.B) are absent; parapet zone is plain brick.",
          [DOS + "facade_and_detail_schedules.md 1.B", "M05-M07"], [RV + "rv_east_1942.jpg"]),
    ]},
    "proportions_massing_roof": {"label": "Proportions, massing and roof", "max": 2.0, "deductions": [
        d(0.10, "1929 wing roof: red gable now runs nearly the full 21.3 m width with only thin grey edges; the 2023 ortho M17 shows a narrower brown "
                "gable (~55-60 % of the width) flanked by dark flat decks. Evidence conflicts with M13 (r04 reading), so the roof is unresolved, not wrong in "
                "every reading.",
          ["M17", "M13", "M16"], [RV + "cmp_m17_roof.jpg", RV + "rv_roof_1929_close.jpg"]),
        d(0.05, "Gatewood mall/SW corner massing against M24 is not reconciled (M24 shows a lower 2-row wing left of the arched entry and a taller "
                "corner block; model reads as a uniform 4-row block). Possibly a camera/face identification issue; recorded as uncertainty.",
          ["M24 " + ADD + "schooldesigns_01.jpg"], [RV + "cmp_gatewood.jpg"]),
    ]},
    "materials_colour": {"label": "Materials and colour", "max": 1.5, "deductions": [
        d(0.20, "Brick on both eras renders a light, uniform salmon/pink-orange. M20/M21/M25 show the 1932/1929 brick as a dark, cool, variegated "
                "clinker red-brown with dark headers, and Gatewood brick as a deeper russet red (M02/I17). Biggest remaining whole-building colour error.",
          ["M20", "M21", "M25 " + SRC + "commons/commons_2012_dd19_overcast.jpg", "M02", "I17"], [RV + "cmp_portal.jpg", RV + "cmp_gatewood.jpg"]),
        d(0.10, "1942/1948 east wing flat roofs (and the 1929 flank decks) are light grey/near-white; M16 and M17 show dark charcoal/grey roofs.",
          ["M16", "M17"], [RV + "cmp_m17_roof.jpg", RV + "cmp_aerial_corner.jpg"]),
        d(0.05, "1929 gable uses the same bright terracotta as the clay tile hips; M17/M16 show it as a muted brown (standing seam/shingle per schedule 1.C).",
          ["M17", DOS + "facade_and_detail_schedules.md 1.C"], [RV + "rv_roof_1929_close.jpg"]),
    ]},
    "consistency": {"label": "Consistency across views", "max": 1.0, "deductions": [
        d(0.10, "Consistent across official and matched views; residual loss because rear/court elevations are only aerial/plan-verified and the "
                "Gatewood glazing style differs between photographed faces and the model everywhere.",
          [RV + "viewpoint_coverage.json"], [RV + "contact_official_reviewer.jpg", RV + "contact_views_reviewer.jpg"]),
    ]},
}

interior_criteria = {
    "floor_levels_slabs": {"label": "Floor levels and slabs agree with openings and floor counts", "max": 3.0, "deductions": [
        d(0.10, "r04 behind-glass drycheck hits remain (slab edges behind Gatewood door glass, 1929 partition end behind a jamb); not addressed in r05 change log.",
          ["audit/mechanical_engineering/second_pass/change_log.md r05", "review_r04 findings"], [RV + "cutaways_glazing.jpg"]),
        d(0.10, "Level changes between 1932 bar G (+0.0), Gatewood F1 (+1.118) and the 1929 wing are closed doors only; the documented ramp/2025 stair "
                "connection (I39, T05) is not modelled (documented as not modelled in interior_layout.md).",
          [DOS + "interior_layout.md (Uncertainties)", DOS + "facade_and_detail_schedules.md 4.A"], [CACHE + "views/rv_cut_sec_bar_v6.png"]),
    ]},
    "layout_evidence": {"label": "Layout follows evidence (estimates plausible, consistent and labelled)", "max": 3.0, "deductions": [
        d(0.15, "1932 bar partitions still follow the 2015 plan offsets rather than the 2025 renovation plans (I10-I13) in parts of the bar (r04 finding not addressed).",
          ["I10-I13", "review_r04"], [CACHE + "views/rv_cut_plan_z6_5.png"]),
        d(0.10, "Renovated bar corridor (I28) is a wide corridor lined with glazed storefront rooms and wood double doors; model is a narrow, solid-walled "
                "double-loaded corridor.",
          ["I28 " + SRC + "msktd_2025/msktd_v17_bar_corridor.jpg"], [RV + "cmp_interior_b.jpg"]),
        d(0.05, "1929 shop/lab equipment is crude grey-green boxes; plausible but placeholder-level.", ["I36", "I41"], [RV + "cmp_interior_b.jpg"]),
    ]},
    "signature_spaces": {"label": "Signature interior spaces", "max": 2.0, "deductions": [
        d(0.15, "Hollander atrium ground floor: I18 shows large bronze-framed storefront/display windows, glass display cabinets and lounge groups along the "
                "long wall; model wall is plain with one black frame, sparse furniture (r04 I3 not addressed).",
          ["I18 " + SRC + "purdue_me/purdue_gatewood_atrium.jpg"], [RV + "cmp_interior_a.jpg", CACHE + "views/rv_int_atrium.png"]),
        d(0.15, "1932 portal stair: I27 shows an open straight stair with frameless glass guard, wood handrail and a large multi-pane window; model "
                "(modeler match_I27) is an enclosed stair tube with a soffit and small arched window (r04 finding not addressed).",
          ["I27 " + SRC + "msktd_2025/msktd_v15_portal_stair.jpg"], [MOD + "match_I27_portal_stair.jpg"]),
        d(0.05, "Classroom 1130: I15 shows tiered rows and long linear ceiling light coves; model rows are near flat with square troffers. "
                "Heavilon clock (I25) is a strong match.", ["I15", "I25"], [RV + "cmp_interior_a.jpg", MOD + "match_I25_clock.jpg"]),
    ]},
    "materials_ceilings_lighting": {"label": "Interior materials, ceilings and lighting; nothing wrong through glazing", "max": 2.0, "deductions": [
        d(0.15, "Frameless glass guardrails (atrium balconies, portal stair) render as dark near-opaque black panels instead of clear glass (I14, I25, I27).",
          ["I14", "I27"], [MOD + "match_I14_atrium.jpg", MOD + "match_I27_portal_stair.jpg"]),
        d(0.10, "Bar corridor finishes: beige walls and checkerboard VCT vs the 2025 white walls, pale sheet vinyl with dark grey accent stripes and wood doors (I28).",
          ["I28"], [RV + "cmp_interior_b.jpg"]),
        d(0.05, "Atrium F2 walkway carpet (I14) missing; two chairs ~0.57 m behind Gatewood glass still flagged by the r04 drycheck.",
          ["I14", "review_r04"], [MOD + "match_I14_atrium.jpg"]),
    ]},
}


def total(crit):
    s = 0.0
    for c in crit.values():
        c["awarded"] = round(c["max"] - sum(x["points"] for x in c["deductions"]), 4)
        s += c["max"] - sum(x["points"] for x in c["deductions"])
    return s


score = total(criteria)
iscore = total(interior_criteria)

gates = {
    "identity": {"result": "pass", "evidence": "Text 'MECHANICAL ENGINEERING' portal lintel, Gatewood plaque, 1932 bar + 1929 + 1942/48 + Gatewood massing match M16/M17; reopen_inspection.json."},
    "reference_coverage": {"result": "fail", "evidence": "Rear/court elevations (Gatewood W/S, 1929 NE/SE/SW, 1942 SE, 1932 SE) have aerial/plan evidence only; no current ground photos (viewpoint_coverage.json)."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "Gatewood glazing style/size (M02, M24, I17), brick colour (M20, M21, M25), east-wing flat-roof colour (M16, M17) and 1929 roof width conflict remain."},
    "reopen": {"result": "pass", "evidence": RV + "reopen_inspection.json (fresh open of the byte-identical cache copy, exit 0)."},
    "collection": {"result": "pass", "evidence": "Asset_mechanical_engineering present; AssetRoot_mechanical_engineering at identity; all 300 objects under root."},
    "portability": {"result": "pass", "evidence": "linked_libraries [], external_images [], no objects without material."},
    "no_footprint_regression": {"result": "pass", "evidence": "World bounds X -55.18..62.78, Y -30.77..58.60 vs manifest X -54.33..62.83, Y -34.06..58.03; only eave/gutter overhangs (0.85 m, 0.57 m); Z 23.3 = LiDAR exhaust stacks."},
}
all_gates = all(g["result"] == "pass" for g in gates.values())

findings = [
    {"facade_or_feature": "Gatewood mall wing (g1) windows", "priority": "high", "problem": criteria["windows_openings"]["deductions"][0]["reason"],
     "required_correction": "Rebuild Gatewood pilaster-bay glazing as modern dark-bronze aluminium units: paired tall narrow F1 windows per bay, wide 3-part F2 windows (narrow side lights + wide centre, slender transom), 2-part F3; enlarge openings to fill the bays as in M02/M24/I17. Apply to the g2/g3 faces using the same system."},
    {"facade_or_feature": "Brick colour (all wings)", "priority": "high", "problem": criteria["materials_colour"]["deductions"][0]["reason"],
     "required_correction": "Darken and cool the 1932/1929/1942 brick to a variegated clinker red-brown with dark headers (sample M20/M25 under overcast); make Gatewood brick a deeper russet; re-check against M21 and M02 side by side."},
    {"facade_or_feature": "1932 portal crest", "priority": "medium", "problem": criteria["signature_architecture"]["deductions"][0]["reason"],
     "required_correction": "Replace the crest with a horizontally elongated chamfered octagon ~1.6 x 0.9 m (flat top/bottom, 45 deg chamfers) with molded frame and central medallion, top flush with the narrow F2 heads."},
    {"facade_or_feature": "1932 portal arch and fanlight", "priority": "medium", "problem": criteria["signature_architecture"]["deductions"][1]["reason"],
     "required_correction": "Rescale the arch per schedule 5: fanlight R1 ~1.0 m spanning the door frame, smooth inner ring, continuous rosette band 1.31-1.54 m, slim smooth outer ring to R3 ~2.1-2.3 m with 3 carved blocks (45/90/135 deg) and carved imposts; reduce the flat surround mass."},
    {"facade_or_feature": "Hollander atrium ground floor", "priority": "medium", "problem": interior_criteria["signature_spaces"]["deductions"][0]["reason"],
     "required_correction": "Add the bronze-framed storefront/display windows and glass display cabinets along the long atrium wall plus the lounge furniture groups seen in I18."},
    {"facade_or_feature": "1932 portal stair", "priority": "medium", "problem": interior_criteria["signature_spaces"]["deductions"][1]["reason"],
     "required_correction": "Open the portal stair: remove the enclosing soffit/wall on the open side, add frameless glass guard with wood cap rail and the large multi-pane landing window per I27."},
    {"facade_or_feature": "Interior glass guardrails", "priority": "medium", "problem": interior_criteria["materials_ceilings_lighting"]["deductions"][0]["reason"],
     "required_correction": "Use a clear, low-roughness glass material (thin-walled / high transmission) for all guard panels so the atrium and stair read as in I14/I27."},
    {"facade_or_feature": "East wing and 1929 flank flat roofs", "priority": "medium", "problem": criteria["materials_colour"]["deductions"][1]["reason"],
     "required_correction": "Change the 1942/1948 flat roofs and the 1929 flank decks to the dark charcoal/grey membrane/gravel of M16/M17; keep Gatewood flats white."},
    {"facade_or_feature": "1929 roof", "priority": "low", "problem": criteria["proportions_massing_roof"]["deductions"][0]["reason"] + " " + criteria["materials_colour"]["deductions"][2]["reason"],
     "required_correction": "Measure the 1929 gable width on M17 (2023, latest) and set it (~55-60 % width) with dark flat flanks; use a muted brown roof material distinct from the clay tile."},
    {"facade_or_feature": "Rooftop penthouses", "priority": "low", "problem": criteria["signature_architecture"]["deductions"][2]["reason"],
     "required_correction": "Detail the 1932 central penthouse (brick cladding, coping, louvres) and the Gatewood SW mechanical penthouse (brick + louvre panels, units) from M16/M17."},
    {"facade_or_feature": "1942 NE alley face entrance bay", "priority": "low", "problem": criteria["windows_openings"]["deductions"][1]["reason"] + " " + criteria["signature_architecture"]["deductions"][3]["reason"],
     "required_correction": "Enlarge the glass-block panel to 8 x 12 blocks (z 3.8-7.2 m), use 2x3 sash in the office bays and add the recessed diamond brick panels under the coping."},
    {"facade_or_feature": "Bar corridors (2025 renovation)", "priority": "low", "problem": interior_criteria["layout_evidence"]["deductions"][1]["reason"] + " " + interior_criteria["materials_ceilings_lighting"]["deductions"][1]["reason"],
     "required_correction": "Follow I10-I13/I28: widen the renovated corridor segments, add glazed collaboration-room storefronts with wood double doors, white walls and pale sheet vinyl with grey stripes; align partitions to the 2025 plans."},
]

window_counts = [
    {"face": "1932 NW mall", "floor": "G/F1/F2/F3", "reference": "14 SW + pavilion + 3 NE columns (M16, I02-I05)", "model": "14 + pavilion + 3", "match": True},
    {"face": "1932 pavilion", "floor": "F1/F2 flanks; F3", "reference": "2 narrow flanks per floor; triple 1x2 F3, no F3 flanks (M20, M05)", "model": "2 narrow flanks; triple F3, no flanks", "match": True},
    {"face": "1932 NE end", "floor": "G/F1/F2/F3", "reference": "4 glass-block G, 4 + 4 + 4 sash (M05)", "model": "4 bays per floor, G glass block", "match": True},
    {"face": "1932 SW strip", "floor": "all", "reference": "1 column (M02)", "model": "1 column", "match": True},
    {"face": "1942/48 NE alley", "floor": "G/F1", "reference": "13 bays incl. glass-block stair bay 8x12 (plans, M07)", "model": "13 bays; glass block ~4x7", "match": False},
    {"face": "1942 SE end", "floor": "G / F1", "reference": "door + 2 windows / 3 windows (I02, I03)", "model": "door + 2 / 3", "match": True},
    {"face": "1929 NE light court", "floor": "G/F1/F2", "reference": "8 paired industrial bays (M16)", "model": "8 bays", "match": True},
    {"face": "1929 SE end", "floor": "F1/F2", "reference": "4 bays + annex, dock door, stair door (I02-I04, M17)", "model": "4 bays + annex + doors", "match": True},
    {"face": "Gatewood g1 mall", "floor": "F1", "reference": "4 bays x paired narrow tall windows (M02, M24)", "model": "4 bays x 1 window", "match": False},
    {"face": "Gatewood g1 mall", "floor": "F2", "reference": "4 bays x wide 3-part window", "model": "4 bays x 1 2x3 window", "match": False},
    {"face": "Gatewood g1 portal bay", "floor": "F2/F3", "reference": "2 + 2", "model": "2 + 2", "match": True},
    {"face": "Gatewood g2 west", "floor": "F1/F2/F3", "reference": "5 columns (M18, plans)", "model": "5 columns", "match": True},
    {"face": "Gatewood g3 south", "floor": "rows 2-4", "reference": "6 columns in 3 pairs (M17, M18)", "model": "paired columns (rv_gw_south)", "match": True},
    {"face": "Gatewood gw_east south", "floor": "all", "reference": "blank u 9.4-21.5 + 1 stair bay", "model": "blank + stair bay", "match": True},
]

reviewed_views = sorted(
    [CACHE + "official/" + n + ".png" for n in ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
                                               "eye_north", "eye_south", "eye_east", "eye_west"]] +
    [CACHE + "views/" + n + ".png" for n in ["rv_m16_aerial_nnw", "rv_m18_aerial_sw", "rv_aerial_se", "rv_m21_portal_frontal", "rv_m20_portal_up",
                                            "rv_m02_gatewood", "rv_gw_portal_frontal", "rv_m24_gw_sw_corner", "rv_m05_ne_corner", "rv_east_1942",
                                            "rv_south_rear", "rv_gw_south", "rv_m25_far_wnw", "rv_bar_windows", "rv_gw_windows", "rv_roof_1929_close"]])
int_views = [CACHE + "views/" + n + ".png" for n in ["rv_int_atrium", "rv_int_atrium_f2", "rv_int_classroom", "rv_int_portal_stair", "rv_int_bar_f1",
                                                     "rv_int_1929_shop", "rv_int_1942", "rv_glz_bar_portal", "rv_glz_gw_south", "rv_glz_1929_ne",
                                                     "rv_cut_plan_z6_5", "rv_cut_sec_bar_v6", "rv_cut_sec_u40", "rv_cut_sec_u_m8"]] + \
            [MOD + n for n in ["match_I14_atrium.jpg", "match_I15_classroom.jpg", "match_I18_atrium_clock.jpg", "match_I25_clock.jpg",
                               "match_I27_portal_stair.jpg", "match_I28_1929_f1_corridor.jpg"]]

THRESH = ("User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to grade models ... Don't stop until "
          "every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior.' Target 10/10; the AGENT.md user "
          "direction of 2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished as 'best "
          "achievable' (not accepted) per the same instruction.")

accepted = score >= 9.5 and all_gates
iacc = iscore >= 9.5
result = {
    "building_id": "mechanical_engineering",
    "revision": "r05",
    "asset_path": "modular/buildings/mechanical_engineering.blend",
    "asset_sha256": "23c40401fa483cfd5065b3ee82f44c72f1d4231762b03a18ac74c3f25ffaeb13",
    "asset_sha256_recheck_end": "23c40401fa483cfd5065b3ee82f44c72f1d4231762b03a18ac74c3f25ffaeb13",
    "valid": True,
    "reviewer": "independent second-pass reviewer (primary, session round 2)",
    "reviewed_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    "review_type": "primary",
    "mode": "exterior_and_interior",
    "score": score,
    "max_score": 10,
    "criteria": criteria,
    "evidence": {
        "comparison_sheets": [RV + n for n in ["cmp_portal.jpg", "cmp_gatewood.jpg", "cmp_aerial_corner.jpg", "cmp_m17_roof.jpg",
                                               "cmp_interior_a.jpg", "cmp_interior_b.jpg", "cutaways_glazing.jpg"]],
        "contact_sheets": [RV + "contact_official_reviewer.jpg", RV + "contact_views_reviewer.jpg"],
        "reopen_inspection": RV + "reopen_inspection.json",
        "viewpoint_coverage": RV + "viewpoint_coverage.json",
        "render_scripts": [RV + "rv_views_r05.py", "scripts/second_pass/sp_render.py (official 13, --res 1000 --samples 16)"],
        "window_counts": window_counts,
        "starting_point": "Independent review review_r04 (ext 8.05 / int 8.70). r05 fixed the mint-green gutter, dark 1932 crown deck, NE glass block, pavilion F3 triple window, chalkboard band; E10, I3, I27 and drycheck items remain.",
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [
        "1929 roof width: M13 (r04 reading) and M17 (2023 ortho) disagree; M17 is newer and preferred.",
        "M24 face identification for the Gatewood corner massing is uncertain.",
        "Reviewer cameras rv_int_atrium_f2, rv_int_portal_stair and rv_int_1942 missed their targets (faced walls); those spaces were judged from the modeler's pose-matched renders and the cutaways instead, and no points were deducted for the reviewer camera misses.",
        "Rear elevations judged from plans/aerials only.",
    ],
    "gates": gates,
    "acceptance_threshold": 9.5,
    "threshold_approval": THRESH,
    "accepted": accepted,
    "interior": {
        "score": iscore, "max_score": 10, "criteria": interior_criteria,
        "findings": [f for f in findings if f["facade_or_feature"] in ("Hollander atrium ground floor", "1932 portal stair", "Interior glass guardrails", "Bar corridors (2025 renovation)")],
        "evidence": [RV + "cmp_interior_a.jpg", RV + "cmp_interior_b.jpg", RV + "cutaways_glazing.jpg", DOS + "interior_layout.md"],
        "reviewed_views": int_views,
        "accepted": iacc,
        "scope_exclusions": ["Basements of the 1932 bar, 1929/1942 wings and Gatewood (fully below grade; interior_layout.md 'Below grade (not modelled: sp_render ground constraint)')"],
    },
    "overall_accepted": accepted and iacc,
}
with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, indent=1)
print("exterior", round(score, 4), "interior", round(iscore, 4), "accepted", accepted, "interior_accepted", iacc,
      "gates_failed", [k for k, g in gates.items() if g["result"] != "pass"])
