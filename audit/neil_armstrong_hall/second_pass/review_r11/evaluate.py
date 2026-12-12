"""Sum the independently assessed Neil Armstrong Hall visual rubric."""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

folder = Path(__file__).resolve().parent
asset = Path(sys.argv[1])
check = json.loads((folder / "fresh_open.json").read_text())
sha = hashlib.sha256(asset.read_bytes()).hexdigest()
assert sha == check["asset_sha256"] == "3a6e87d65e17930275d440a61fa9d1482efd01fd4bb5ddb350dfb8717f9033fc"
for name in ("detail_render_meta.json", "principal/render_meta.json"):
    assert json.loads((folder / name).read_text())["asset_sha256"] == sha
assert not any(check[k] for k in ("linked_libraries", "external_images", "no_material", "not_under_root"))
visible = set(check["names"]) - set(check["hidden_render"])
chairs = sum(n.startswith(("ARMS_Aud1010_Chair_", "ARMS_SP_Int_F_AudChair_")) for n in visible)
assert chairs == 150

def criterion(maximum, strength, deductions):
    detail = [
        {"points": points, "reason": reason, "sources": sources, "model_views": views}
        for points, reason, sources, views in deductions
    ]
    return {"max": maximum, "awarded": round(maximum - math.fsum(d["points"] for d in detail), 2),
            "strength": strength, "citations": sorted({name for d in detail for name in d["sources"]}),
            "deductions": detail}

exterior = {
    "windows_and_openings": criterion(3, "The north 32-column upper rhythm and mixed lower bays, south 15-column brick run, and SE tower's five-plus-four curtain-wall wrap are present. NW entrance now has discernible door glazing.", [
        (.12, "Several glazed fields read as uniform very shallow light-gray panels compared with the deeper visually articulated jambs, edge caps and bays in daylight photos.", ["kawneer_stadium_ave_hero.jpg", "dbwm_neil_armstrong_4.jpg"], ["r11/comparisons/matched_close_north_windows.jpg", "principal/e.jpg"]),
        (.10, "The rear entrance has two door pairs, while the angled vestibule return remains flattened. Low façade corner evidence and camera angle constrain exact east frame details.", ["user_provided_rear_entrance_2.jpg", "purdue_engr_vibrant_arts_l1_plan.jpg", "dbwm_neil_armstrong_1.jpg"], ["r11/comparisons/matched_close_rear_doors.jpg", "r11/comparisons/matched_close_east_entrance.jpg"]),
    ]),
    "signature_architecture": criterion(2.5, "Roof prow cutout and strut, solid east tip, thin rear sunshades, full east stair tower and two-layer roof are represented.", [
        (.12, "The thick rear entrance cap and flat front do not reproduce the recessed layered entrance and angled plan return.", ["Neil_Armstrong_Hall_of_Engineering_Purdue_University_2016_02.jpg", "purdue_engr_vibrant_arts_l1_plan.jpg"], ["r11/comparisons/matched_2016_02_courtyard.jpg"]),
        (.11, "A thin bright vertical piece beside the legitimate limestone entrance pier projects from the SW façade. The comparable west photograph supports the main pier but not this separate sliver.", ["Purdue_University_West_Lafayette_Indiana_Estados_Unidos_2012-10-15_DD_24.jpg"], ["r11/comparisons/matched_close_SW_wing_curve.jpg"]),
        (.10, "Roof prow and lobby are recognizable, with simpler soffit/vestibule edge profiles and mullion intersections than in the source.", ["Neil_Armstrong_Hall_of_Engineering_Purdue_University_2016_01.jpg"], ["r11/comparisons/matched_2016_01_NW.jpg", "principal/nw.jpg"]),
    ]),
    "proportions_and_roof": criterion(2, "The long bar, southeast wedge, both swept high tips, lowered east court and upper penthouse are visible. The grade defect is resolved.", [
        (.24, "The west-end model silhouette retains the user-directed wider geometry documented in the upstream audit. Its extent differs from the recorded footprint, and was left for the coordinator's human review.", ["na_ortho_2023_hr.jpg", "upstream r11 change_log.md"], ["principal/top.jpg", "r11/comparisons/matched_drone_NW.jpg"]),
        (.08, "Roof equipment and enclosure details are simplified compared with the aerial and the source annotations.", ["annotated_roof_and_east_end_req8.jpg", "na_ortho_2023_hr.jpg"], ["principal/top.jpg", "principal/ne.jpg"]),
    ]),
    "materials_colour_and_depth": criterion(1.5, "Brick, buff limestone and smooth Mayflower Red ACM contrast coherently.", [
        (.23, "White interior panels and dense fixtures dominate the NW wall and W3 ribbon in saved daylight renders. The source is more reflective, blue-green and comparatively subdued from outside.", ["kawneer_stadium_ave_hero.jpg", "Neil_Armstrong_Hall_of_Engineering_Purdue_University_2016_01.jpg"], ["r11/comparisons/matched_2016_01_NW.jpg", "r11/comparisons/matched_arch_W.jpg"]),
        (.10, "Procedural brick and pale trim read more uniform than the red-brown varied brick with darker units and restrained limestone variation observed on the west wing.", ["Purdue_University_West_Lafayette_Indiana_Estados_Unidos_2012-10-15_DD_24.jpg", "color_sample_sheet.png"], ["r11/comparisons/matched_dd24_wing_side.jpg"]),
    ]),
    "whole_building_consistency": criterion(1, "The level floor lines and grounded envelope agree across principal and oblique angles.", [
        (.12, "Remaining reference angle mismatches limit direct verification of rear vestibule depth and east corner glazing across the entire façade.", ["dbwm_neil_armstrong_1.jpg", "user_provided_rear_entrance_2.jpg", "coverage_matrix.md"], ["principal/se.jpg", "r11/comparisons/matched_close_east_entrance.jpg"]),
    ]),
}
interior = {
    "floor_levels_and_slabs": criterion(3, "Three upper levels, the west lecture rake, and atrium and NW voids are recognizable in the documented plans and saved sections. The floating exterior issue is resolved.", [
        (.18, "Broad floor plates are consistent with façade levels, but upper subdivisions, exact level interfaces in the west wing and portions of the final east stair circulation are estimates.", ["interior_layout.md", "mdpi_sensors2020_fig4_entrance_plan.jpg"], ["r11/comparisons/plan_L1.jpg", "tower_lobby.jpg"]),
        (.12, "The NW bridges and interior closure depths read as wide white solid fascia in the saved views, while the photo shows thinner exposed concrete edges and clearer construction articulation.", ["frp_nw_lobby_bridges_02.jpg"], ["nw_lobby.jpg"]),
    ]),
    "layout_follows_evidence": criterion(3, "The main functions and oblique wings, central rooms, atrium, high bay and large teaching spaces are identified.", [
        (.32, "The L1 cut shows a simplified straight corridor spine and uniform lab blocks. Fig. 4b shows offsets at the west lobby transition and the mid-core, multiple cores and less regular room widths.", ["researchgate_sensors2020_fig4b_plan.jpg", "purdue_engr_vibrant_arts_l1_plan.jpg"], ["r11/comparisons/plan_L1.jpg"]),
        (.21, "Higher-grade corridors offer repeated blank wall and single doors in the model, but the verified L2 tour shows wider glazed lab frontage, doors and local corridor features.", ["purdue_ofe_360tour_l2_corridor_lab.jpg", "purdue_ofe_360tour_l2_skywalk.jpg"], ["corridor_l2.jpg"]),
        (.15, "Room function is inferred in much of the upper bar and both wing ends where full measured plans and photographs are lacking.", ["interior_layout.md", "coverage_matrix.md"], ["r11/comparisons/interior_se_wing.jpg", "tower_lobby.jpg"]),
    ]),
    "signature_spaces": criterion(2, "ARMS 1010 has a nine-tier recognizable shape and 150 visible chair meshes. The NW lobby includes the display and stair, and the Kurz Atrium includes the suspended Apollo replica.", [
        (.20, "The replica is an overly white cone with a flat-topped gray base band. The 2025 photo shows a metallic gray, paneled profile with a deeper rounded heat shield and visible livery from the photographed approach.", ["commons_interior_capsule_2025.jpg", "purdue2007_armstrong-apollo-rig.jpg"], ["atrium_sw.jpg", "atrium_balcony.jpg"]),
        (.12, "The atrium facade glazing, rich slab and rail detail, and interior finish depth remain simplified relative to the photo.", ["purdue2007_armstrong-atrium.jpg", "commons_interior_capsule_2025.jpg"], ["atrium_sw.jpg"]),
        (.10, "Lecture seating rake, count and large screen are closer, but chairs, stage and rows omit visibly curved branded chair backs and real desk/modesty panel detailing.", ["purdue_registrar_arms1010_seating.jpg", "purdue_ofe_360tour_arms1010.jpg"], ["arms1010.jpg", "arms1010_stage.jpg"]),
    ]),
    "materials_ceilings_and_lighting": criterion(2, "The tiered room has maple, white desks and strip fixtures, and the public multi-storey interior has clear glass and suspended objects.", [
        (.22, "NW lobby and Kurz glass/bridge assembly lack the concrete and brick contrast, reflections and directional daylight of the FRP and Purdue photographs.", ["frp_nw_lobby_bridges_02.jpg", "purdue2007_armstrong-atrium.jpg"], ["nw_lobby.jpg", "atrium_balcony.jpg"]),
        (.16, "Hallway finishes remain flat and repetitive. The L2 tour has differentiated glazed and solid partitions, colored fixtures and recessed light bands.", ["purdue_ofe_360tour_l2_corridor_lab.jpg"], ["corridor_l2.jpg"]),
        (.15, "Displayed furniture finishes, equipment, and fixture strips and placements are simplified throughout the public and academic interiors.", ["purdue_ofe_360tour_arms1010.jpg", "purdue_ofe_360tour_kurz_atrium.jpg"], ["arms1010_stage.jpg", "atrium_sw.jpg"]),
    ]),
}

def total(criteria):
    assert math.isclose(math.fsum(d["max"] for d in criteria.values()), 10)
    return round(math.fsum(d["awarded"] for d in criteria.values()), 2)

x, i = total(exterior), total(interior)
gates = {
    "identity": {"result": "pass", "evidence": "Signature red high roof, NW prow, south courtyard, east stair tower and west lecture wing match the actual Armstrong Hall."},
    "reference_coverage": {"result": "pass", "evidence": "Multi-angle daylight images, user supplied aerial and courtyard photos, official orthophoto and L1 plans, and public interior photo/virtual tour evidence. Some exact upper room information remains uncertain."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "Exterior glazing and rear vestibule differ from references. Apollo replica, atrium and circulation details remain incomplete."},
    "reopen": {"result": "pass", "evidence": "Fresh Blender 5.3 open of the upstream r11 saved asset. Independent render metadata verify the same SHA."},
    "collection": {"result": "pass", "evidence": "Asset_neil_armstrong_hall, identity AssetRoot and 1,804 objects including 1,768 meshes."},
    "portability": {"result": "pass", "evidence": "No libraries, external images or no-material mesh objects."},
    "no_footprint_regression": {"result": "fail", "evidence": "Fixed -1.40 m stray; true envelope bottom -0.10 m. Existing coordinator-recorded west wing footprint difference is retained by explicit user design direction, pending human review. No master position work was part of this review."},
}
data = {
    "building_id": "neil_armstrong_hall", "revision": "r11", "asset_path": "modular/buildings/neil_armstrong_hall.blend", "asset_sha256": sha,
    "reviewer": "independent visual reviewer", "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "review_mode": "exterior_and_interior", "score": x, "exterior_score": x, "interior_score": i, "max_score": 10,
    "criteria": exterior,
    "evidence": {"source_index": "audit/neil_armstrong_hall/second_pass/reference_index.json",
                 "sources": "audit/neil_armstrong_hall/second_pass/sources/",
                 "upstream_comparisons": "audit/neil_armstrong_hall/second_pass/r11/comparisons/",
                 "auditorium_chair_meshes": chairs},
    "reviewed_views": [p.name for p in sorted(folder.glob("*.jpg"))] + [f"principal/{p.name}" for p in sorted((folder/"principal").glob("*.jpg"))],
    "findings": [
        {"facade_or_feature": "Daylight exterior glazing", "required_correction": "Improve reflected sky/grounds and reduce uniformly visible interior square fixtures. Confirm via matched NW and W3 angles."},
        {"facade_or_feature": "Rear entrance and SW wing", "required_correction": "Fit the 1036 return to the documented angled plan, and check the apparently stray bright piece next to the canopy pier."},
        {"facade_or_feature": "Kurz Atrium and NW lobby", "required_correction": "Adjust the Apollo replica geometry, gray metal and rounded dark heat shield. Improve bridge fascia, clear glass and local material articulation."},
        {"facade_or_feature": "Floor corridors", "required_correction": "Fit main L1 spine and core offsets from the drawing, and reproduce the observed glazed lab fronts in L2."},
    ],
    "uncertainties": ["West wing custom geometry remains a coordinator human-review item.", "Exact upper room boundaries and other internal rooms remain partly estimated.", "Interior sources cover multiple dates, and early photographs and later fixtures were used only where applicable."],
    "gates": gates, "acceptance_threshold": 10.0, "threshold_approval": None,
    "accepted": x == 10 and all(gate["result"] == "pass" for gate in gates.values()),
    "interior": {"score": i, "max_score": 10, "criteria": interior, "accepted": i == 10, "scope_exclusions": ["Below-grade level B"]},
    "valid": True,
}
data["overall_accepted"] = data["accepted"] and data["interior"]["accepted"]
(folder / "result.json").write_text(json.dumps(data, indent=2) + "\n")
print(f"Exterior {x:.2f}, interior {i:.2f}, accepted {data['overall_accepted']}")
