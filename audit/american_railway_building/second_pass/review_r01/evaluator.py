# evaluator.py - independent second-pass PRIMARY review, american_railway_building r01 (exterior-only, brief 1.6)
# Sums awarded points (unrounded) and writes result.json next to this file. Re-hashes the asset at run time.
import hashlib, json, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSET_REL = "modular/buildings/american_railway_building.blend"
EXPECTED_SHA = "fbd1abc7cfc26d5d574dfd57b5208c5e0f543494acb6b9e6dbfdff23cf6b135c"
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building\review_r01"
RV = "audit/american_railway_building/second_pass/review_r01/"
THRESHOLD_APPROVAL = ("User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to grade models ... "
                      "Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior.' "
                      "Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that "
                      "plateaus below 9.5 is finished as 'best achievable' (not accepted) per the same instruction.")

def D(points, reason, evidence, view):
    return {"points": points, "reason": reason, "evidence": evidence, "view": view}

CRITERIA = {
 "windows_and_openings": {"max": 3.0, "deductions": [
  D(0.20, "SE storefront entrance is modelled as a ~1.77 m black double full-glass door. The current photo shows a wider storefront, about 2.5 m (1.43x the model's opening at identical pixels): a single door with its pull on the left stile, between two fixed sidelights. The soldier lintel above is correspondingly longer and the two gooseneck lamps sit right at the frame edges. Discrepancy D04 is marked 'resolved' but S05 contradicts it.",
    "S05 Structurepoint 2017 (2096x1034), box (640,690,920,1010): " + RV + "cmp_zoom_s05_cornerblock_door.jpg; cmp_details_b.jpg row 2",
    "match_s05, close_se_door, approx_s01_1926 (SE frontal)"),
  D(0.05, "The NE ground-floor window heads and their soldier lintels are visible above the real yard fence in S05. The model's 2.48 m slat fence hides them completely in the matched view, so the fence is about 0.4-0.5 m too tall at the face.",
    "S05 NE end: " + RV + "cmp_details_b.jpg row 1; coverage_matrix.md itself notes the window tops are visible",
    "match_s05, close_ne_face"),
  D(0.10, "Coverage-limited. NW opening treatments (film, mullions, sills, lintels) are mirrored from SE: the only NW photo is a steep pre-2015 oblique (p.104) at low resolution. The NE lower wall is unphotographed. Counts and centres are plan-measured and agree, but the treatments are inferred.",
    "S02 p.104 NW oblique (refcrop p104_nw_face), 2015 plans; viewpoint_coverage.json NE/NW",
    "elev_NW, elev_NE, close_nw_alley, glaze_nw_upper"),
 ]},
 "signature_architecture": {"max": 2.5, "deductions": [
  D(0.35, "The brick frieze lacks its two continuous soldier-course belts (bricks on end): one directly under the cornice and one at corner-block level whose bottom lines up with the corner blocks, just above the keystones. On the SW face they frame the inscription tablet. They run around the building and show in every reference. The model's frieze is plain running bond on all four faces (no geometry or material change between the arch rings at z 6.41 and the cornice).",
    "S03 frieze (refcrop s03_frieze_x2; " + RV + "cmp_details_a.jpg row 1); S05 corner B (s05_frieze_cornerB_x2; cmp_details_a row 4; cmp_zoom_s05_cornerblock_door.jpg); S02 p.104 (p104_frieze_left_x4); S01 1926",
    "close_sw_upper, close_se_corner_frieze, close_cornice_cornerC, elev_SE/NW/SW/NE, match_s03, match_s05"),
  D(0.10, "Tablet inscription: the real letters are incised serif Roman capitals that fill most of the tablet height, on a tablet made of several jointed stones. The model uses a smaller sans-serif face on a single uninterrupted slab.",
    "S02 p.104 x4 crop (p104_frieze_left_x4: serifs on A, M, E, R, N); S03 frieze crop",
    "close_sw_upper, close_cornice_cornerC, match_s03"),
  D(0.10, "Trim proportions. Keystones are tapered wedges in the model; the real ones are narrow rectangular blocks that rise to the lower soldier belt. The corner blocks are too big: at identical pixels in S05 the model's block is about 1.5x longer on the SE face and about 1.2x taller than the real block (real about 0.3-0.35 x 0.42 m). In the S03 match the corner block at D also sits slightly higher than in the photo.",
    "S05 box (1330,80,1530,210) x4: " + RV + "cmp_zoom_s05_cornerblock_door.jpg; S03 frieze crop; cmp_details_a rows 1 and 4",
    "close_se_corner_frieze, match_s05, match_s03"),
  D(0.05, "Coverage-limited: NE and NW elevation details are mirrored from the photographed faces (NE seen only foreshortened in S05, NW only in a pre-2015 oblique).",
    "viewpoint_coverage.json", "elev_NE, elev_NW, obl_N_cornerA"),
 ]},
 "proportions_massing_roof": {"max": 2.0, "deductions": [
  D(0.05, "Rooftop equipment (2 small vents, no hatch) is approximate, from aerial imagery only (D15 estimate). The massing, footprint (exactly the GIS FID 107 rectangle), coping 9.66 m (LiDAR) and cornice/parapet datums are well supported.",
    "S06 aerial / S07 LiDAR per reference_index.json; discrepancy D15", "roof"),
 ]},
 "materials_and_colour": {"max": 1.5, "deductions": [
  D(0.10, "Brick: the real wall is a blended red to purple-brown brick with dark flashed units and grey mortar; it reads dark purple-brown under overcast light (S03) and orange-red in sun (S05). The model's brick is one uniform red with bright, near-white mortar of even width, with little unit-to-unit variation.",
    "S03 (cmp_s03.jpg, cmp_details_a), S05 zoom (cmp_zoom_s05_cornerblock_door.jpg)", "match_s03, match_s05, glaze_se_ground"),
  D(0.05, "A pale 0.20 m concrete base strip runs along the facades. The current photos show the brick running down to grade, with at most a thin strip hidden by mulch (D14 estimate).",
    "S03 SW ground (refcrop s03_sw_ground; cmp_details_a row 2); S05 SE near corner C", "close_sw_entrance, match_s03"),
  D(0.05, "Yard gate and slat fence are near-black (base colour about sRGB 77/69/60, rendering much darker). S05 shows a light bronze/khaki slat fence and gate. A black slatted chain-link fence deeper in the yard in S03 partly supports a dark tone.",
    "S05 (refcrop s05_ne_face; cmp_details_b row 1); S03 far right (refcrop s03_far_right_yard)", "match_s05, close_ne_face"),
 ]},
 "consistency_across_views": {"max": 1.0, "deductions": []},
}

# ------------------------------------------------------------------ part 2: counts, gates, findings, output
from decimal import Decimal

WINDOW_COUNTS = [
 {"face": "SE (long face, corners C-B)", "floor": "upper", "reference": "6 round-arched windows", "model": "6 round-arched windows",
  "match": True, "source": "S05, S03 (oblique), S01, 2015 plans", "note": "centres u 2.05, 4.17, 6.85, 9.01, 11.68, 13.81 m, symmetric about mid-face; 3-pane arched sash"},
 {"face": "SE", "floor": "ground", "reference": "4 windows + 1 central entrance", "model": "4 windows + 1 central entrance",
  "match": True, "source": "S05, 2015 plans", "note": "count matches; entrance configuration and width are wrong (windows deduction 1, finding 2). S01 (1926) shows the historic door in bay 4; the model correctly follows the current state"},
 {"face": "NW (long face, corners A-D)", "floor": "upper", "reference": "6 round-arched windows", "model": "6 round-arched windows",
  "match": True, "source": "p.104 steep oblique (pre-2015), 2015 plans", "note": "treatments mirrored from SE (inferred)"},
 {"face": "NW", "floor": "ground", "reference": "6 windows, no door", "model": "6 windows, no door",
  "match": True, "source": "p.104, 2015 plans", "note": "treatments inferred"},
 {"face": "SW (short face, inscription, corners D-C)", "floor": "upper", "reference": "rect - arch - rect (3)", "model": "rect - arch - rect (3)",
  "match": True, "source": "S03, S01, 2015 plans", "note": "rect u 1.91 and 6.37, arch u 4.141"},
 {"face": "SW", "floor": "ground", "reference": "window - door - window", "model": "window - door - window",
  "match": True, "source": "S03, 2015 plans", "note": "door in limestone surround with lamps and card reader; matches S03 well"},
 {"face": "NE (short face, yard side, corners B-A)", "floor": "upper", "reference": "rect - arch - rect (3)", "model": "rect - arch - rect (3)",
  "match": True, "source": "S05 (foreshortened), 2015 plans", "note": ""},
 {"face": "NE", "floor": "ground", "reference": "2 windows near corner B, A end blank", "model": "2 windows (u 1.91, 4.14), A end blank",
  "match": True, "source": "2015 plans; heads visible over the fence in S05", "note": "model fence hides the heads (windows deduction 2)"},
]

GATES = {
 "identity": {"status": "pass", "evidence": "SW tablet reads AMERICAN RAILWAY BUILDING, '1926' block on the right (corner C) block as in S03; footprint is the GIS FID 107 'American Railway Building' rectangle; opening counts match the 2015 plans and S03/S05 (cmp_s03.jpg, cmp_s05.jpg)."},
 "reference_coverage": {"status": "pass", "evidence": "SW: S03 (current) + p.104 (near-frontal) + S01 (1926); SE: S05 (2017) + S03 oblique + S01; corners B/C/D: S05/S03; NW: p.104 steep pre-2015 oblique only; NE lower wall: plans only; roof: aerial/LiDAR. Gaps cost 0.20 supported points (viewpoint_coverage.json)."},
 "no_unresolved_material_discrepancy": {"status": "fail", "evidence": "(1) The two continuous frieze soldier-course belts seen in S03, S05, p.104 and S01 are missing on all four faces and are not listed in discrepancy_checklist.md (D01-D15). (2) D04 (SE entrance) is marked resolved, but S05 shows a ~2.5 m storefront (single door + two sidelights) against the modelled ~1.77 m double door (cmp_zoom_s05_cornerblock_door.jpg)."},
 "reopen": {"status": "pass", "evidence": "Own fresh open of the cache copy (identical SHA) in Blender 5.2.3 via run_blender.py: inspect_copy.py exit 0 (only a Material.use_nodes DeprecationWarning); 27-view Cycles CPU batch exit 0 in 1797 s (.git/next30/logs/blender_american_railway_building_20261207_062543_276300.log)."},
 "collection": {"status": "pass", "evidence": "Collection Asset_american_railway_building in scene Building_american_railway_building holds AssetRoot (EMPTY, identity matrix) and 307 meshes, all parented to AssetRoot; 0 objects without a material (tools/inspect.json)."},
 "portability": {"status": "pass", "evidence": "bpy.data.libraries, images and fonts are empty; 0 linked IDs; procedural materials only (tools/inspect.json)."},
 "no_footprint_regression": {"status": "pass", "evidence": "Shell bounds are exactly +/-7.927 x +/-4.141 m local (15.855 x 8.282 m) = GIS FID 107 rectangle; z 0-9.66 m (LiDAR coping). FID 110 is correctly a fenced equipment yard, not building mass (D02: LiDAR 2.0-2.7 m, GIS 'Building Equipment')."},
}

FINDINGS = [
 {"facade_or_feature": "Frieze, all four faces", "priority": "high",
  "problem": "The two continuous soldier-course belts (bricks on end) are missing; the frieze is plain running bond everywhere.",
  "required_correction": "Add two continuous soldier courses around the whole building: one directly under the cornice bed (about z 7.62-7.83) and one at corner-block level (about z 6.77-6.97), bottom flush with the corner-block bottoms and keystone tops butting its underside; on SW they frame the inscription tablet. Check the heights against S03 and S05."},
 {"facade_or_feature": "SE entrance (storefront)", "priority": "high",
  "problem": "Modelled as a ~1.77 m black double glass door; S05 shows a ~2.5 m storefront: a single door (pull on the left stile) between two fixed sidelights, with a longer soldier lintel and the lamps at the frame edges.",
  "required_correction": "Widen the opening to about 2.5 m, centred on the face (u about 7.93); a single ~1.0 m door with a left-stile pull plus two ~0.7 m sidelights; lengthen the soldier lintel to match; move the gooseneck lamps to the frame edges. Re-check against S05 at identical pixels."},
 {"facade_or_feature": "discrepancy_checklist.md / coverage notes", "priority": "high",
  "problem": "The frieze belts are not listed at all, and D04 is marked resolved although S05 contradicts it. coverage_matrix.md and D08 say no photograph shows NW, but p.104 shows the NW face obliquely.",
  "required_correction": "Add the frieze belts as a discrepancy and resolve it; reopen and resolve D04 from S05; cite p.104 for NW in D08 and the coverage matrix."},
 {"facade_or_feature": "SW inscription tablet", "priority": "medium",
  "problem": "Small sans-serif lettering on one uninterrupted slab; the real tablet has incised serif Roman capitals filling most of the tablet height, on several jointed stones.",
  "required_correction": "Use a serif Roman-capital face (incised look, slight inset or shadowed), letters about 70-80% of the tablet height, and add the stone joints seen in p.104 and S03."},
 {"facade_or_feature": "Keystones (all arched windows)", "priority": "medium",
  "problem": "Tapered wedge keystones; the real ones are narrow rectangular blocks that rise from the arch crown to the lower frieze belt.",
  "required_correction": "Replace them with narrow rectangular limestone blocks running from the crown up to the underside of the new lower soldier belt."},
 {"facade_or_feature": "Corner blocks (4 frieze corners)", "priority": "medium",
  "problem": "About 1.5x too long on the face and about 1.2x too tall versus S05; slightly high in the S03 match.",
  "required_correction": "Shrink them to about 0.30-0.35 m per face x about 0.42 m tall, bottoms on the lower belt line, and re-check in the S03 and S05 matches. Keep the '1926' block on the corner C side."},
 {"facade_or_feature": "Brick and mortar material", "priority": "medium",
  "problem": "Uniform red brick with bright near-white, even mortar; the real wall is a blended red to purple-brown brick with dark flashed units and grey mortar.",
  "required_correction": "Add per-brick hue and value variation (red, brown, purple-brown, some dark flashed units) and darken the mortar to mid-grey with a thinner-looking joint. Compare with S03 (overcast) and S05 (sun)."},
 {"facade_or_feature": "Base strip (all faces)", "priority": "low",
  "problem": "A pale 0.20 m concrete strip at grade that the current photos don't show (brick runs to the mulch).",
  "required_correction": "Remove the strip, or reduce it to a thin dark strip mostly below the mulch line (D14)."},
 {"facade_or_feature": "Equipment-yard fence and gate (NE/SE)", "priority": "low",
  "problem": "2.48 m tall and near-black; S05 shows a lighter bronze/khaki slat fence low enough that the NE ground window heads and lintels show above it.",
  "required_correction": "Lower it to about 1.9-2.0 m at the NE face and make the slats bronze/khaki per S05. Optionally keep the black slatted chain-link deeper in the yard per S03."},
 {"facade_or_feature": "Roof", "priority": "low",
  "problem": "Rooftop equipment (2 small vents, no hatch) is approximate (D15).",
  "required_correction": "Refine the count and placement from the best available aerial, or leave it as a labelled estimate."},
]

UNCERTAINTIES = [
 "The p.104 camera fit (loc (-21.09,-9.25,1.48), rot (90,0,-69.8) deg, lens 43.86, shift_y 0.239, horizontal sensor fit) does not reproduce the photo: the silhouette is offset and smaller. p.104 is used only qualitatively.",
 "S03 is probably later than S05 (larger shrubs). The yard fence differs between them (black slatted chain-link deeper in the yard in S03, bronze/khaki slat gate in S05), so the fence colour deduction is kept small.",
 "The NW and NE elevation treatments are inferred: NW from one steep pre-2015 oblique, the NE lower wall from plans only.",
 "The SE storefront width (~2.5 m) is estimated from S05 pixel ratios (1.43x the model's 1.77 m opening at identical pixels), not measured on site.",
 "Corner-block size and belt heights are estimated from S05/S03 pixels; the z values in the findings are approximate.",
 "The D13 renovation phase polygons were not retrieved; roof equipment is known from aerial imagery only.",
 "The interior was not reviewed for score (exterior-only mode). The cutaway renders blow out because the interior lights are strong, but no blow-out, voids or clipping show in the exterior views.",
]

_R = RV
EVIDENCE = {
 "comparison_sheets": [_R + n for n in ("cmp_s03.jpg", "cmp_s05.jpg", "cmp_p104.jpg", "cmp_s01_1926.jpg", "cmp_details_a.jpg",
                                         "cmp_details_b.jpg", "cmp_zoom_s05_cornerblock_door.jpg")],
 "contact_sheets": [_R + n for n in ("views_elevations.jpg", "views_obliques_roof.jpg", "views_closeups.jpg", "views_glazing.jpg", "views_cutaways.jpg")],
 "viewpoint_coverage": _R + "viewpoint_coverage.json",
 "renders_dir": CACHE + "\\renders",
 "render_meta": CACHE + "\\renders\\review_render_meta.json (copy: " + _R + "tools/review_render_meta.json)",
 "reference_crops_dir": CACHE + "\\refcrops",
 "inspection": _R + "tools/inspect.json",
 "tools": _R + "tools/ (review_render.py, make_sheets.py, zoom_s05.py, inspect_copy.py)",
 "sources": {
  "S01_1926": "audit/american_railway/purdue_rail_history_1926.jpg",
  "S02_p104": "cache/american_railway_building/sources/study_idx104_img1_660x758.jpeg",
  "S03_current_SW": "cache/american_railway_building/sources/emerg_Rail-Building-1.jpg",
  "S05_structurepoint_2017_SE": "cache/american_railway_building/sources/spoint_02_8ec4b1_ef4e9508884c44678387f12200a29f47~mv2.jpg",
  "index": "audit/american_railway_building/second_pass/reference_index.json",
  "dossier": "research/second_pass/buildings/american_railway_building/README.md",
 },
}

REVIEWED_VIEWS = ["elev_SE", "elev_NW", "elev_SW", "elev_NE", "obl_S_cornerC", "obl_E_cornerB", "obl_N_cornerA", "obl_W_cornerD", "roof",
                  "match_s03", "match_s05", "match_p104", "approx_s01_1926", "close_sw_upper", "close_sw_entrance", "close_se_corner_frieze",
                  "close_se_door", "close_ne_face", "close_nw_alley", "glaze_se_ground", "glaze_nw_upper", "glaze_sw_arch",
                  "close_cornice_cornerC", "cut_long", "cut_cross", "plan_ground", "plan_upper"]

INTERIOR = {
 "scored": False, "score": None, "accepted": None, "presence": "partial",
 "summary": ("Partial interior: two floor slabs (z 0.04-0.24 and 3.33-3.52 m), a 13-tread stair, an upper ceiling at 6.40-6.45 m with an unlit "
             "plenum above, pendant lights and an open-plan office fit-out on both floors (22 workstations with chairs, cafe counter, lounge sofa, "
             "teaming table, glass partition, focus booth). There are no enclosed rooms (no mechanical room behind the blank NE ground wall, no "
             "restrooms) and no researched interior_layout.md, so it is not a full layout. Through the glazing: the slab top (3.52) is below the upper "
             "glass bottom (3.54) and the ceiling (6.40) is above the arch crowns (6.06-6.13); no voids or clipping. Not scored (exterior-only rule of 2026-12-07)."),
 "reviewed_views": ["cut_long", "cut_cross", "plan_ground", "plan_upper", "glaze_se_ground", "glaze_nw_upper", "glaze_sw_arch", "close_sw_upper"],
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    total = Decimal("0")
    criteria = {}
    for key, c in CRITERIA.items():
        ded = sum((Decimal(str(d["points"])) for d in c["deductions"]), Decimal("0"))
        awarded = Decimal(str(c["max"])) - ded
        total += awarded
        criteria[key] = {"max": c["max"], "awarded": float(awarded), "deducted": float(ded), "deductions": c["deductions"]}
    score = float(total)  # exact (unrounded) sum of awarded points
    asset_abs = os.path.join(WC, ASSET_REL)
    sha = sha256(asset_abs)
    valid = (sha == EXPECTED_SHA)
    copy_path = os.path.join(CACHE, "american_railway_building_review_copy.blend")
    copy_sha = sha256(copy_path) if os.path.exists(copy_path) else None
    gates_pass = all(g["status"] == "pass" for g in GATES.values())
    accepted = bool(score >= 9.5 and gates_pass)
    result = {
        "building_id": "american_railway_building", "revision": "r01", "asset_path": ASSET_REL, "asset_sha256": sha,
        "expected_sha256": EXPECTED_SHA, "cache_copy_sha256": copy_sha,
        "reviewer": "Independent second-pass visual review agent, conversation 7c7f1247-8bdb-4b00-8523-7aa7d4d563e6",
        "reviewed_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "review_type": "primary", "review_mode": "exterior-only (brief 1.6)",
        "score": score, "score_display": round(score, 2), "max_score": 10,
        "criteria": criteria, "evidence": EVIDENCE, "reviewed_views": REVIEWED_VIEWS,
        "reviewed_views_meta": CACHE + "\\renders\\review_render_meta.json",
        "window_counts": WINDOW_COUNTS, "findings": FINDINGS, "uncertainties": UNCERTAINTIES, "gates": GATES,
        "failed_gates": [k for k, g in GATES.items() if g["status"] != "pass"],
        "acceptance_threshold": 9.5, "threshold_approval": THRESHOLD_APPROVAL,
        "accepted": accepted, "interior": INTERIOR, "overall_accepted": accepted, "valid": valid,
    }
    out = os.path.join(HERE, "result.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    print("score", score, "| per criterion", {k: v["awarded"] for k, v in criteria.items()})
    print("gates failed", result["failed_gates"], "| accepted", accepted, "| valid", valid, "| sha", sha)
    print("cache copy sha", copy_sha, "| wrote", out)


if __name__ == "__main__":
    main()
