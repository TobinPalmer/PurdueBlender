"""Independent second-pass review of knoy_hall r01: scoring and result.json.

Run from anywhere:  python evaluator.py
Sums the awarded points of every criterion (unrounded), re-checks the asset SHA-256 and writes
result.json next to this file.  All judgements below are the reviewer's; see review.md for the reasoning
and window_counts.md / viewpoint_coverage.json / comparisons/ for the evidence.
"""
import datetime
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSET_REL = "modular/buildings/knoy_hall.blend"
ASSET = os.path.join(REPO, *ASSET_REL.split("/"))
EXPECTED_SHA = "2dfb059bc7f3e28ef7a703356dae9ede4596f940a1997db5ffebe3201d8e1ce5"
REVIEW_STARTED = "2026-12-07T17:49:00Z"

THRESHOLD = 9.5
THRESHOLD_APPROVAL = (
    "User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how "
    "to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you "
    "can make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as "
    "the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished as 'best "
    "achievable' (not accepted) per the same instruction.")

SRC = "audit/knoy_hall/second_pass/sources/"
CMP = "audit/knoy_hall/second_pass/review_r01/comparisons/"
RND = "audit/knoy_hall/second_pass/review_r01/renders/"


def d(points, reason, evidence, view):
    return {"points": points, "reason": reason, "evidence": evidence, "view": view}


# ------------------------------------------------------------------------------------------ exterior
EXTERIOR = {
    "windows_and_openings": {"max": 3.0, "deductions": [
        d(0.60, "Pane module and window height are wrong on every strip: about 1.5 m panes (real 0.914 m, 3'-0\") "
                "and 1.35 m tall glass at FFL+0.95..2.30 (real about 1.1 m, FFL+1.20..2.30). Pane counts on every "
                "photographed strip are about two thirds of the real ones (SB_E 16 vs 24 per strip, S L1-L3 20 vs "
                "about 27, CH_A+D L3 16 vs about 26-27, W3 L3 20 vs about 28, west bar 11 vs 18).",
          [SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg", SRC + "purdue_shorthand_1980s_knoy_east_plaza.jpg",
           SRC + "purdue_campus_bldg75_historic_photo.jpg", SRC + "flickr_69087768_knoy_west_nw_entrance.jpg",
           SRC + "bsa_dudley_highbay_north_windows_knoy_south_proof.jpg", "window_counts.md"],
          [RND + "m_cam67.jpg", RND + "m_bldg75.jpg", RND + "m_shorthand.jpg", RND + "elev_S.jpg", RND + "elev_SBE.jpg"]),
        d(0.45, "Ribbon strips on faces that are blank brick: W3 L2 (20 panes), W_3_4 L1-L4 (10 panes per level) "
                "and the south part of W_4_Pw beside stair 2S02. These large phantom strips dominate every view "
                "from the west and south-west.",
          [SRC + "ecn_cam67_2020_06_01_overview.jpg", SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg",
           SRC + "ecn_cam67_2021_03_17_west_wall_repaired.jpg", SRC + "ecn_cam68_2020_08_25_knoy_nw_west_oblique.jpg"],
          [RND + "m_cam67.jpg", RND + "elev_W_s.jpg", RND + "elev_W_n.jpg", RND + "std_west.jpg", RND + "std_southwest.jpg"]),
        d(0.12, "RS4S_e (west-facing L4 setback wall of the south block) is blank; the real wall carries a 6-pane "
                "strip, a tan roof door and a 22-pane strip.",
          [SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg"], [RND + "m_cam67.jpg", RND + "std_southwest.jpg"]),
        d(0.20, "S face: strips run to 1.0 m from the SE corner; the real strips stop 6.9 m short (solid stair "
                "2S01 pier) and L1 has a recessed double egress door with sconce and rail at the east end, which "
                "the model lacks.",
          [SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg", SRC + "ecn_cam67_2020_08_04_knoy_sunlit_south_west.jpg"],
          [RND + "m_cam67.jpg", RND + "elev_S.jpg", RND + "std_south.jpg"]),
        d(0.20, "North part of the west bar: L1 has a 6-pane strip where the real wall has a recessed 4-leaf "
                "dark-bronze entrance with ramp, rail, sconces and bollard-seats; L2-L4 strips 11 panes vs 18; "
                "NW_9_10 2 panes per level vs 3-4.",
          [SRC + "flickr_69087768_knoy_west_nw_entrance.jpg", SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg"],
          [RND + "m_flickr_nw.jpg", RND + "elev_W_n.jpg", RND + "std_northwest.jpg"]),
        d(0.10, "Main entrance storefront: a 4.6 m opening framed by brick on both sides instead of the 5.34 m, "
                "6-bay dark-bronze storefront (sidelite, double door, double door, sidelite) with 6-lite transom "
                "recessed 2.8 m under an open cantilever.",
          [SRC + "flickr_3609465860_knoy_east_porch_letters.jpg", SRC + "purdue_polytechnic_knoy_featured.jpg",
           SRC + "gateway2018_p38_knoy_hall_1984_entrance.jpg"],
          [RND + "m_featured.jpg", RND + "m_p38.jpg", RND + "m_hist152.jpg"]),
        d(0.08, "ENT/SED strip glass sits about 0.7 m too low (z 1.70-2.75); the real glass is at z about "
                "2.40-3.35 directly under the fascia soffit above a 0.54-0.61 m soldier-brick apron.",
          [SRC + "flickr_3608675023_knoy_east_sed_corner_wrap.jpg", SRC + "archives_PPBUC01785_cdm1125_exterior.jpg"],
          [RND + "m_1125.jpg", RND + "m_p38.jpg", RND + "elev_SED.jpg"]),
        d(0.05, "Stair A exit door is on J19; the photo and the L1 plan put it at the foot of J15 (J19 is blank).",
          [SRC + "archives_PPBUC01785_cdm1125_exterior.jpg", SRC + "liu_dissertation_fig3_19d_knoy_ground_plan.jpg"],
          [RND + "m_1125_wide.jpg", RND + "elev_jogs.jpg", RND + "close_j19.jpg"]),
        d(0.10, "Faces with plan evidence only (weighted at half): NE14 has 4 panes per level on L1-L4 where the "
                "L2 plan shows solid wall behind stair 2S03; NE16/NE18/NE20 4 panes vs 6; NW_13_14 13 vs 19 (L2-L4) "
                "and door + 11 vs door + 15 (L1).",
          [SRC + "gateway2018_p24_vector_gis_overlay.jpg", SRC + "liu_dissertation_fig3_19d_knoy_ground_plan.jpg",
           SRC + "polytechnic_knoy_interior_labs_sheet.jpg"],
          [RND + "elev_NE.jpg", RND + "elev_NW.jpg", RND + "close_ne_ends.jpg"]),
    ]},
    "signature_architecture": {"max": 2.5, "deductions": [
        d(0.50, "Entrance porch form: the r01 porch is a narrow hole in the wall with brick walls on both sides, a "
                "corner pier at v23 and a pale lintel band. The real porch is the building's signature: the brick "
                "fascia cantilevers freely from u about 5.7 m to v23 with no corner pier, the CH_A wall continues "
                "NW under it, and the storefront sits 2.8 m back under a pale soffit.",
          [SRC + "flickr_3609465860_knoy_east_porch_letters.jpg", SRC + "flickr_3608675023_knoy_east_sed_corner_wrap.jpg",
           SRC + "purdue_polytechnic_knoy_featured.jpg", SRC + "gateway2018_p38_knoy_hall_1984_entrance.jpg",
           SRC + "hist152_2018_knoy_main_entrance.jpg"],
          [RND + "m_featured.jpg", RND + "m_p38.jpg", RND + "m_hist152.jpg", RND + "m_shorthand.jpg"]),
        d(0.20, "No double-soldier brick sill apron under any ribbon strip; on the real building this lighter "
                "banded course under every strip is a defining horizontal line on every face.",
          [SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg", SRC + "flickr_69087768_knoy_west_nw_entrance.jpg",
           SRC + "flickr_3608675023_knoy_east_sed_corner_wrap.jpg"],
          [RND + "m_cam67.jpg", RND + "m_flickr_nw.jpg", RND + "glaze_sb_e_L2.jpg"]),
        d(0.05, "Roof-access details missing: tan L5 roof doors and steel ladders on the penthouse and tower "
                "(and the RS4S_e roof door); the tower instead gets an unverified ground-level door.",
          [SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg"], [RND + "m_cam67.jpg", RND + "close_tower.jpg"]),
    ]},
}

EXTERIOR["proportions_massing_roof"] = {"max": 2.0, "deductions": [
    d(0.10, "The two 1-storey west bumps (v27-v1 and v4-P_w) are still modelled as 4.4 m brick rooms with "
            "doors. They were MGL connectors, demolished in 2020; by March 2021 the west wall was repaired flush. "
            "The footprint can be kept with the reference wire or flat paved pads (discrepancy item 15).",
      [SRC + "ecn_cam67_2019_12_21_pre_demo_mgl_connectors.jpg", SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg",
       SRC + "ecn_cam67_2021_03_17_west_wall_repaired.jpg"],
      [RND + "m_cam67.jpg", RND + "close_wbump.jpg", RND + "std_west.jpg", RND + "std_southwest.jpg"]),
    d(0.05, "West bar: the 4-storey wall stays at x about -17.0 m up to y 11.98 (P_w) and then kinks "
            "diagonally to x -15.73. LiDAR, the p24 vector plan and cam67/cam68 put a square step at y about "
            "4.85-5.0 m (x -16.8 to -15.6/-15.76), so about 7 m of 4-storey wall sits about 1.2 m too far west.",
      [SRC + "ecn_cam68_2020_08_25_knoy_nw_west_oblique.jpg", SRC + "gateway2018_p24_vector_gis_overlay.jpg",
       "research/second_pass/buildings/knoy_hall/README.md (round 3b, item b)"],
      [RND + "std_northwest.jpg", RND + "elev_W_n.jpg", RND + "plan_L2.jpg"]),
    d(0.03, "Roof details: the PV/solar-thermal group on R4_south sits about 1-2 m from its orthophoto position, "
            "and the silver exhaust duct with four white curbs on R3_strip and the galvanized hood on R4_south "
            "are generic or missing.",
      [SRC + "ecn_cam67_2020_08_04_knoy_sunlit_south_west.jpg", SRC + "esri_world_imagery_z20_mosaic_with_gis_ring.jpg",
       SRC + "indianamap_ortho_2023_knoy_roof_detail.jpg", SRC + "polytechnic_news_2017_knoy_rooftop_pv.jpg"],
      [RND + "m_pv.jpg", RND + "m_top_ortho.jpg", RND + "close_roof.jpg"]),
]}

EXTERIOR["materials_and_colour"] = {"max": 1.5, "deductions": [
    d(0.25, "Pale cream copings run along every parapet, including the 4-storey roofs (R4_south, R4_north), "
            "R3_strip, the penthouse and the tower, so every top edge carries a bright line. On the real "
            "building the pale painted-metal coping is only on the L1-L3 east terraces and ENT/SED; the 4-storey "
            "block, R3_strip, penthouse and tower have a thin flush dark-bronze cap.",
      [SRC + "ecn_cam67_2020_06_01_knoy_south_west_crop.jpg", SRC + "purdue_shorthand_1980s_knoy_east_plaza.jpg",
       SRC + "purdue_campus_bldg75_historic_photo.jpg"],
      [RND + "m_cam67.jpg", RND + "m_shorthand.jpg", RND + "close_tower.jpg", RND + "std_southwest.jpg"]),
    d(0.12, "Brick reads as a brighter, more saturated red with near-white mortar. The real brick is a muted "
            "red-brown (snow-balanced #8a6b63-#92746b, sun #8d604e) with buff-grey mortar (#b5aba2) and about "
            "15-20 % dark flashed stretchers.",
      [SRC + "flickr_3609465860_knoy_east_porch_letters.jpg", SRC + "gateway2018_p38_knoy_hall_1984_entrance.jpg",
       SRC + "hist152_2018_knoy_main_entrance.jpg"],
      [RND + "m_featured.jpg", RND + "m_hist152.jpg", RND + "close_terraces.jpg"]),
]}

EXTERIOR["consistency_across_views"] = {"max": 1.0, "deductions": [
    d(0.10, "Interior defects through the glazing: interior partitions stop 0.46-1.43 m behind the glass on "
            "NW_9_10 L2 and D L3/L4, and the NE14 and W3 L1 openings look into empty floor plates (ray casts "
            "leave the building).",
      ["raycast_glazing_review.json", "inventory_review.json"],
      [RND + "glaze_ne14_L3.jpg", RND + "glaze_sb_e_L2.jpg", RND + "glaze_sed.jpg"]),
]}

# ------------------------------------------------------------------------------------------ gates
GATES = {
    "identity": {"status": "pass", "evidence": (
        "modular/buildings/knoy_hall.blend SHA-256 2dfb059b... equals the expected r01 SHA. It was checked at "
        "review start (17:49Z), before and after the renders, and again by evaluator.py when it ran (see "
        "asset_sha256_at_evaluation). The reviewer's cache copy has the same SHA. Scene Building_knoy_hall, "
        "collection Asset_knoy_hall and root AssetRoot_knoy_hall are present (fresh_open_review.json). The "
        "renders show Knoy Hall: lettered east porch, stepped NE terraces, NW tower and penthouse.")},
    "reference_coverage": {"status": "pass", "evidence": (
        "The reviewer inspected all 34 snapshots in sources/ (round-3 sources were added at 18:41-18:58Z, "
        "during this review, and inspected independently) and solved cameras for cam67, bldg75 and the 1980s "
        "shorthand slide. Photos cover about 80 % of the L1-L4 facade area: E, SB_E, CH_A, D, ENT, SED, S, "
        "W3, RS4S_e, W_3_4, the west bar, NW_9_10, the tower, the penthouse and the roof. NW_13_14 and "
        "NE14-NE20 have plan evidence only (p24 vector plan, Liu L1 plan), and D L4 under the penthouse is "
        "hidden in every photo. Those gaps are listed in viewpoint_coverage.json and the faces are weighted "
        "at half.")},
    "no_unresolved_material_discrepancy": {"status": "fail", "evidence": (
        "discrepancy_checklist.md items 5 (porch form), 10 (pane module, window height, sill apron and the "
        "S/W/NW/NE schedules), 11 (copings), 13 (vestibule) and 16 (egress and service doors) are OPEN for "
        "r02. Item 15 (west bumps) is resolved as evidence, but the model correction is not applied. The "
        "reviewer confirmed each of these against the photos: cam67 crop, Flickr 3609465860, 3608675023 and "
        "69087768, the shorthand slide, cdm1125 (see comparisons/ and window_counts.md).")},
    "reopen": {"status": "pass", "evidence": (
        "fresh_open_check.py (batch tool, unchanged) ran on the reviewer's cache copy, opened by Blender "
        "5.2.3 LTS at startup: scene, collection and root present, root at identity, 228 objects (227 "
        "meshes), no object without a material (fresh_open_review.json). The render job re-ran the check "
        "when it opened the same copy.")},
    "collection": {"status": "pass", "evidence": (
        "Asset_knoy_hall holds all 228 objects. AssetRoot_knoy_hall is at identity, and the other 227 "
        "objects are parented to it (inventory_review.json). Only the six inspection cameras sit outside, in "
        "00_Inspection_Cameras.")},
    "portability": {"status": "pass", "evidence": (
        "No linked libraries and no image datablocks at all (bpy.data.images is empty); every material is "
        "procedural (fresh_open_review.json, inventory_review.json).")},
    "no_footprint_regression": {"status": "pass", "evidence": (
        "KNOY_Footprint_Reference_Wire has 30 vertices with digest e98182cd..., identical to the base "
        "(first-pass) asset 45e8c72b... in the reviewer's own check of both files. World x/y bounds "
        "[-28.462, 28.463] x [-52.581, 52.581] equal the registry bounds. The z range changed from "
        "[-6.706, 24.3] to [-0.15, 28.56] only because of the documented removal of the below-grade levels "
        "(sp_render ground rule, interior_layout.md section 2) and the rooftop flags and units.")},
}

# ------------------------------------------------------------------------------------------ uncertainties
UNCERTAINTIES = [
    "D face L4 under the penthouse (u 2.3-11.9): the R3 terrace parapet hides it in every photo. The model's "
    "glazing there was not scored.",
    "NW_13_14 and the NE14/NE16/NE18/NE20 terrace ends have no exterior photo. Counts come from the p24 vector "
    "plan (+/-0.22 m), the Liu L1 plan and the labs 374/376 window type, and those rows are weighted at half.",
    "W3 L1 north part is partly hidden by trees in cam67 (about 14 panes counted; the research gives 14).",
    "Tower lower faces: the model's ground-level door on TW_11_12 is neither confirmed nor ruled out by a "
    "photo (the research calls the tower faces 100 % blank on cam67 + p24 evidence). It was not scored.",
    "The 1980s shorthand slide camera solve is approximate (roll -6 deg, residuals about 35 px near the "
    "ground), so m_shorthand is a near match, not an exact registration. cam68 is an off-centre crop and was "
    "only compared with the nearest standard views.",
    "Research documents changed during the review (round 3 at 18:41-18:58Z, round 3b at 19:36Z). The reviewer "
    "re-read them and used them only where the photos confirm them. Where round 3 and 3b disagree (D L2/L3 10/19 "
    "vs 8/18 panes; west step at y 6.67 vs 4.85-5.0; west entrance at y 14.5-18.5 vs 12.5-16.2), the score "
    "does not depend on which is right.",
    "Pane counts on oblique photos carry about +/-2 panes per strip. The verdicts rely on the pane pitch, "
    "measured on four independent photos (0.85-1.0 m vs the model's about 1.5 m), not on exact counts.",
]

DOC_ERRORS = [
    "viewpoint_log.json gives campus_bldg75 an elevated camera (75, -12, 28). The reviewer's 6-landmark solve "
    "puts it at ground level, about (73.6, -19.1, 1.6), and the photo is not historic-elevated.",
    "viewpoint_log.json (faces SB_E / ENT / NE ends) and README lines 108 and 112 use earchives 1126 for SB_E "
    "and the NE ends. It shows the CH_A chamfer and the D face, not SB_E.",
    "r01/render_meta.json lists groups plan,section,cut3d, but knoy_views.json calls the cutaway group 'cut', "
    "so r01 has no plan, section or cutaway renders.",
    "README line 113 still says S/W/NW are 'Esri/IndianaMap only'. Round 3 (section 3) supersedes it.",
    "README section 3 (D L2/L3 = 10/19, west step at y 6.67, west entrance y 14.5-18.5) conflicts with "
    "section 5 / round 3b (8/18, y 4.85-5.0, y 12.5-16.2). The modeler needs one schedule for r02.",
]

# ------------------------------------------------------------------------------------------ result writer
from fractions import Fraction  # noqa: E402

REVIEWER = ("Independent second-pass visual review agent (fresh primary reviewer, conversation "
            "fe15887a-2049-4a04-9c54-883d113814fe; not the modeler)")
INTERIOR_PREFIXES = ("int_", "plan_", "section_", "cut3d_", "glaze_")
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\review_r01"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def score_block(criteria):
    """Unrounded sums; exact decimal arithmetic via Fraction so 0.1 + 0.2 stays 0.3."""
    out, exact_total = {}, Fraction(0)
    for name, c in criteria.items():
        ded = sum((Fraction(str(x["points"])) for x in c["deductions"]), Fraction(0))
        awarded = max(Fraction(0), Fraction(str(c["max"])) - ded)
        out[name] = {"max": c["max"], "awarded": float(awarded), "deductions_total": float(ded),
                     "deductions": c["deductions"]}
        exact_total += awarded
    return out, exact_total


def resolve(p):
    p = p.split(" ")[0]
    if p.startswith(("audit/", "research/", "modular/", "scripts/")):
        return os.path.join(REPO, *p.split("/"))
    if os.path.isabs(p):
        return p
    return os.path.join(HERE, *p.split("/"))


def evidence_check(blocks):
    missing_ev, missing_view = set(), set()
    for crits in blocks:
        for c in crits.values():
            for x in c["deductions"]:
                for p in x["evidence"]:
                    if not os.path.exists(resolve(p)):
                        missing_ev.add(p)
                for p in x["view"]:
                    if not os.path.exists(resolve(p)):
                        missing_view.add(p)
    return sorted(missing_ev), sorted(missing_view)


def reviewed_views():
    rdir = os.path.join(HERE, "renders")
    meta_p = os.path.join(rdir, "render_meta.json")
    names = []
    if os.path.exists(meta_p):
        meta = json.load(open(meta_p, encoding="utf-8-sig"))
        for name, rec in meta.get("views", {}).items():
            if os.path.exists(os.path.join(rdir, rec.get("file", name + ".jpg"))):
                names.append(name)
    elif os.path.isdir(rdir):
        names = [os.path.splitext(f)[0] for f in os.listdir(rdir) if f.lower().endswith((".jpg", ".png"))]
    return sorted(set(names))


def listing(sub, exts=(".jpg", ".png")):
    p = os.path.join(HERE, sub)
    if not os.path.isdir(p):
        return []
    return sorted(sub + "/" + f for f in os.listdir(p) if f.lower().endswith(exts))


def separates(crits, notes):
    lost = {k: round(v["max"] - v["awarded"], 4) for k, v in crits.items()}
    return {"points_lost_by_criterion": lost, "summary": notes}


def main():
    sha_now = sha256(ASSET) if os.path.exists(ASSET) else None
    valid = sha_now == EXPECTED_SHA
    ext, ext_exact = score_block(EXTERIOR)
    inte, int_exact = score_block(INTERIOR)
    ext_score, int_score = float(ext_exact), float(int_exact)
    failed = [k for k, g in GATES.items() if g["status"] != "pass"]
    accepted = bool(valid and ext_score >= THRESHOLD and not failed)
    int_accepted = bool(valid and int_score >= THRESHOLD)
    views = reviewed_views()
    int_views = [v for v in views if v.startswith(INTERIOR_PREFIXES)]
    missing_ev, missing_view = evidence_check([EXTERIOR, INTERIOR])
    evidence = dict(EVIDENCE)
    evidence["comparison_sheets"] = listing("comparisons")
    evidence["reviewer_renders"] = listing("renders")
    result = {
        "building_id": "knoy_hall",
        "revision": "r01",
        "asset_path": ASSET_REL,
        "asset_sha256": EXPECTED_SHA,
        "asset_sha256_at_evaluation": sha_now,
        "reviewer": REVIEWER,
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "review_started": REVIEW_STARTED,
        "review_type": "primary",
        "review_mode": "exterior and interior",
        "score": ext_score,
        "score_exact_fraction": str(ext_exact),
        "max_score": 10,
        "criteria": ext,
        "evidence": evidence,
        "reviewed_views": views,
        "findings": FINDINGS,
        "uncertainties": UNCERTAINTIES,
        "documentation_errors": DOC_ERRORS,
        "gates": GATES,
        "failed_gates": failed,
        "acceptance_threshold": THRESHOLD,
        "threshold_approval": THRESHOLD_APPROVAL,
        "accepted": accepted,
        "interior": {
            "scored": True,
            "score": int_score,
            "score_exact_fraction": str(int_exact),
            "max_score": 10,
            "criteria": inte,
            "findings": INTERIOR_FINDINGS,
            "evidence": INTERIOR_EVIDENCE,
            "reviewed_views": int_views,
            "accepted": int_accepted,
            "scope_exclusions": SCOPE_EXCLUSIONS,
        },
        "overall_accepted": bool(accepted and int_accepted),
        "what_separates_from_10": {"exterior": separates(ext, WHAT_SEPARATES["exterior"]),
                                   "interior": separates(inte, WHAT_SEPARATES["interior"])},
        "evidence_check": {"missing_evidence_files": missing_ev, "missing_render_files": missing_view},
        "valid": bool(valid and not missing_ev and not missing_view),
    }
    if not valid:
        result["invalid_reason"] = "asset SHA-256 at evaluation (%s) differs from the reviewed r01 SHA" % sha_now
    elif missing_ev or missing_view:
        result["invalid_reason"] = "cited evidence or render files are missing (see evidence_check)"
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    print("exterior %.4f (%s)  interior %.4f (%s)  accepted=%s interior_accepted=%s failed_gates=%s valid=%s"
          % (ext_score, ext_exact, int_score, int_exact, accepted, int_accepted, failed, result["valid"]))
    if missing_ev or missing_view:
        print("MISSING evidence:", missing_ev, "views:", missing_view)
