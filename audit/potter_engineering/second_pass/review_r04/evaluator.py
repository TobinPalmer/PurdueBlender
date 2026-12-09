"""Independent primary review of potter_engineering r04: sums unrounded awarded points and writes result.json."""
import datetime, hashlib, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSET = "modular/buildings/potter_engineering.blend"
EXPECTED = "6d082f19a8f1907c0590a22f1e930e2c3b3b83f476d01e047a9ac60e6eab809c"
CACHE = "cache/potter_engineering/review_r04/renders (outside the repo, beside the working copy)"


def d(points, reason, evidence, view):
    return {"points": points, "reason": reason, "evidence": evidence, "view": view}


EXT = {
    "windows_and_openings": {"max": 3.0, "deductions": [
        d(0.25, "F2/F3 precast windows are 1.20 m wide x 0.60 m tall (2:1, 74% of the 1.63 m bay, 0.72 m2). In the near-frontal archives_166 photo the F2 windows measure about 0.88 x 0.74 m (about 1.2:1, 55% of the bay; scale from the 4.27 m floor pitch); the study text gives 5.4 sf (0.50 m2) windows. About 200 windows on all four precast faces read as horizontal slits instead of near-square openings.",
          "archives_166 (crop: cache crops/a166_north.jpg), study_text p.48/116/140", "cmp_precast_window_size.jpg, rv_north_close, rv_south_terrace"),
        d(0.10, "D-tower slots on the straight east walls are 0.30 m wide; sv_southeast_entry_2017 measures them about 0.5 m wide x 1.1 m tall (scale from the 19 m tower height). The count (1 per floor, F2 and F3) is right.",
          "sv_southeast_entry_2017, purdue_exterior_full", "cmp_se_entry.jpg, rv_se_dscf1157"),
        d(0.05, "Window positions on the NW and south-projection F2/F3 brick faces are estimates with no photo (coverage gap). Supported points are reduced.",
          "coverage_matrix.md gap list, change_log r04 uncertainties", "rv_south_proj_sw, rv_nw_loading"),
    ]},
    "signature_architecture": {"max": 2.5, "deductions": [
        d(0.15, "The precast egg-crate reads shallow and flat. In DSCF1157 and the terrace photo the fins and floor ledges throw deep, full-height shadow cells. The model's fins (about 0.41 m) throw thin shadows.",
          "purdue_exterior_full (crop dscf_east.jpg), study_terrace_panels", "cmp_dscf1157_east.jpg, cmp_terrace_south.jpg"),
        d(0.10, "Entrance approaches are simplified. The SE entrance in DSCF1157 and sv_southeast_entry has a broad multi-flight stair with brick cheek walls up to the canopy; the model has a small stoop. The brick-walled ramp with stone caps (study_ramp) is not identifiable in the model.",
          "purdue_exterior_full, sv_southeast_entry_2017, study_ramp", "cmp_dscf1157_east.jpg, cmp_se_entry.jpg, rv_ne_archives166"),
        d(0.05, "Loading dock bollards: the photo shows about 4 bollards in a tight row beside a railed walk at the left of the dock; the model spreads 5 across the platform face.",
          "study_loading_dock", "cmp_loading_dock.jpg, rv_nw_loading"),
    ]},
    "proportions_massing_roof": {"max": 2.0, "deductions": [
        d(0.05, "The penthouse north and east faces and the hidden tower sides have no photo; their massing comes from LiDAR only (coverage gap).",
          "lidar_2018, ecn_cam18_west_2015 (W/S faces only)", "rv_roof_oblique_se, official roof"),
        d(0.05, "The roof plan matches the 2023 ortho (fan clusters NE 8 and E 4, penthouse strip and arm, west roof step). The small vent/hatch pattern on the west roof and the north-roof parapet step are slightly simplified.",
          "indianamap_ortho_2023", "official/roof.png, rv_roof_oblique_se"),
    ]},
    "materials_colour": {"max": 1.5, "deductions": [
        d(0.10, "The brick is one uniform tiled texture. It lacks the pale horizontal stone/soldier course lines at floor levels that are visible on the NE bay and tower in cam68 2020. The precast is very smooth and uniform.",
          "ecn_cam68_ne_2020, archives_166", "cmp_cam68_ne.jpg, rv_ne_tower_slots"),
        d(0.05, "The precast tone renders cool grey-cream. Photos show a warmer tan-beige aggregate (archives_166, DSCF1157).",
          "archives_166, purdue_exterior_full", "cmp_archives_166.jpg, cmp_dscf1157_east.jpg"),
    ]},
    "consistency": {"max": 1.0, "deductions": [
        d(0.10, "The modeler's matched comparison cameras are poorly registered (archives_166, sv_north_panels, terrace_panels, purdue_exterior: too close or wrong position), so they do not demonstrate the match. The reviewer's own cameras were needed.",
          "audit/potter_engineering/second_pass/r04/comparisons/*", "contact_comparisons.jpg vs reviewer cmp_*.jpg"),
        d(0.05, "The official roof view crops the building (the south and east parts fall outside the frame), so the roof cannot be checked in one image.",
          "r04 official roof.jpg", "renders/official/roof.png"),
    ]},
}

INT = {
    "floor_levels_slabs": {"max": 3.0, "deductions": [
        d(0.05, "F1/F2/F3 slabs and ceilings are consistent with the window heads in the y=20 section. The penthouse mechanical floor and stair 4S04 have no dedicated interior view to verify.",
          "plans_2016 p.57 floor-to-floor 14'-0\"", "rv_cut_y20_north, rv_cut_x35_east"),
    ]},
    "layout_follows_evidence": {"max": 3.0, "deductions": [
        d(0.10, "Much of F1 is unfurnished: open area 160, which interior_layout.md says is furnished as lab benches, is mostly bare, and the north rooms 127/136 are empty boxes.",
          "interior_layout.md F1", "rv_cut_F1_oblique, rv_cut_y20_north"),
        d(0.05, "The drone arena now sits over the northern west-window triplet (x 9.25-12.75, y 28-33.6). This agrees with dronearena.png but contradicts the coordinates in interior_layout.md (y 30.7-35.4, north of the triplet); the documentation is not reconciled.",
          "smart_lab_facilities dronearena.png, interior_layout.md line 70", "cmp_room141.jpg"),
        d(0.05, "Rooms 254/256, which have a documented exposed waffle slab and strip lights, are not modelled as such (only 337 is).",
          "study_potr_interior_labs p.232-233", "rv_cut_F2_oblique"),
        d(0.05, "Of room 141 (3,278 sf), only a small square carpeted SMART-lab patch is fitted out; the rest of the L-shaped room reads as generic VCT.",
          "interior_layout.md Room 141", "rv_cut_F1_oblique"),
    ]},
    "signature_interior_spaces": {"max": 2.0, "deductions": [
        d(0.15, "The D-tower stairwell 'exposed aggregate' wall finish renders as a multicolour (pink/green/violet) confetti noise texture. It does not read as grey/tan exposed-aggregate concrete.",
          "study_text pp.159/188", "rv_int_tower_NE"),
        d(0.10, "Room 141: the carpet reads as a large two-tone checkerboard, not the small-scale quarter-turn striped tan parquet tiles, and the walls are light grey, not cream/beige.",
          "smart_lab_facilities (dronearena, workbench frames)", "cmp_room141.jpg"),
        d(0.10, "Furniture in Malott Commons, K.S. Fu 234 and room 141 is slab-built (flat board chairs and blocky sofas). It is plausible but not faithful.",
          "study text p.271 (teaming lounge, 50-seat room)", "rv_int_malott, rv_int_room234"),
    ]},
    "interior_materials_ceilings_lighting_glazing": {"max": 2.0, "deductions": [
        d(0.10, "The D-tower stairwell is badly underlit; most of the flight and walls are near-black.",
          "-", "rv_int_tower_NE"),
        d(0.10, "Room 337 renders dark, and its benches are tan/brown with black tops. The p.242 photo and interior_layout.md give red-orange casework for 337.",
          "study_potr_interior_labs p.242, interior_layout.md materials", "cmp_labs_205_337.jpg"),
        d(0.05, "Corridor doors are plain oak slabs in dark frames, without the documented narrow vision lites or gold-on-black room signs.",
          "study_text pp.225/243", "rv_int_corridor_F2"),
    ]},
}


def total(rubric):
    out, s = {}, 0.0
    for k, v in rubric.items():
        aw = v["max"] - sum(x["points"] for x in v["deductions"])
        s += aw
        out[k] = {"max": v["max"], "awarded": round(aw, 4), "deductions": v["deductions"]}
    return out, s


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


if __name__ == "__main__":
    cfg = json.load(open(os.path.join(HERE, "review_data.json"), encoding="utf-8"))
    ec, es = total(EXT)
    ic, isc = total(INT)
    cur = sha(os.path.join(WC, ASSET))
    valid = cur == EXPECTED
    gates = cfg["gates"]
    gates_ok = all(g["result"] == "pass" for g in gates.values())
    int_acc = isc >= 9.5
    acc = es >= 9.5 and gates_ok
    res = {
        "building_id": "potter_engineering", "revision": "r04", "asset_path": ASSET,
        "asset_sha256": cur, "expected_sha256": EXPECTED, "reviewer": "independent second-pass reviewer (primary, session round 2)",
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "review_type": "primary", "review_mode": "exterior_and_interior",
        "score": round(es, 2), "score_unrounded": es, "max_score": 10, "criteria": ec,
        "evidence": cfg["evidence"], "reviewed_views": cfg["reviewed_views"],
        "window_count_table": cfg["window_count_table"],
        "findings": cfg["findings"], "uncertainties": cfg["uncertainties"], "gates": gates,
        "acceptance_threshold": 9.5, "threshold_approval": cfg["threshold_approval"],
        "accepted": acc,
        "interior": {"score": round(isc, 2), "score_unrounded": isc, "max_score": 10, "criteria": ic,
                     "findings": cfg["interior_findings"], "evidence": cfg["interior_evidence"],
                     "reviewed_views": cfg["interior_views"], "accepted": int_acc,
                     "scope_exclusions": cfg["scope_exclusions"]},
        "overall_accepted": acc and int_acc, "valid": valid,
        "render_cache": CACHE,
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("exterior", round(es, 3), "interior", round(isc, 3), "accepted", acc, "valid", valid,
          "gates_failed", [k for k, g in gates.items() if g["result"] != "pass"])
