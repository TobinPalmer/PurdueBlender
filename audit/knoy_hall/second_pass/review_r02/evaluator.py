"""Grade the exact independently checked Knoy Hall r02 asset and record its evidence."""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

review = Path(__file__).resolve().parent
asset = Path(sys.argv[1]) if len(sys.argv) > 1 else review.parents[3] / "modular/buildings/knoy_hall.blend"
evidence = Path(sys.argv[2]) if len(sys.argv) > 2 else review.parent / "r02"
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
saved = json.loads((review / "fresh_open.json").read_text())
outside = json.loads((evidence / "exterior/render_meta.json").read_text())
detail = json.loads((evidence / "details/render_meta.json").read_text())
independent = json.loads((review / "render_meta.json").read_text())
assert digest == "a719f0b58c2cca41310bb8bc60e07807102ceeff9f0997b07a004c64cff982c2"
assert all(m["asset_sha256"] == digest for m in (saved, outside, detail, independent))
assert saved["collection"] == "Asset_knoy_hall" and saved["root_is_identity"] and saved["main_collection_parenting"]
assert saved["unchanged_reference_wire"] and saved["reference_wire_vertices"] == 30
assert not (saved["linked_libraries"] or saved["unpacked_file_images"])
assert set(saved["below_grade_meshes"].values()) == {-0.05}
assert not saved["saved_light_count"]
for entries in saved["opening_schedule_checks"].values():
    for row in entries:
        count = row["center_sample_count"]
        assert row["center_hits"] == {"KNOY2_Glazing_Glass": count}
        assert row["seam_hits"] == ({"KNOY2_Glazing_Bronze_Frames": count - 1} if count > 1 else {})
assert all(row["hit"] == "KNOY2_Exterior_Brick_Walls"
           for group in saved["blank_checks"].values() for row in group)
assert all(row["inward_depth_m"] == 2.8 for row in saved["portal_checks"]["east"])
assert all(row["inward_depth_m"] == 1.35 for row in saved["portal_checks"]["west"])

aud = "audit/knoy_hall/second_pass/"
src, ext, det, own = (aud + "sources/", aud + "r02/exterior/", aud + "r02/details/", aud + "review_r02/")
p38 = src + "gateway2018_p38_knoy_hall_1984_entrance.jpg"
featured = src + "purdue_polytechnic_knoy_featured.jpg"
cam67 = src + "ecn_cam67_2020_08_04_knoy_sunlit_south_west.jpg"
cam68 = src + "ecn_cam68_2020_08_25_knoy_nw_west_oblique.jpg"
west = src + "flickr_69087768_knoy_west_nw_entrance.jpg"
roof = src + "knoy_roof_pv_lidar_ortho_calibrated.jpg"
labs = src + "polytechnic_knoy_interior_labs_sheet.jpg"
lobby = src + "psd4198_knoy_hallway_2009.jpg"
cores = src + "p24_liu_cores_and_labs_calibrated.jpg"
ground = src + "liu_dissertation_fig3_19d_knoy_ground_plan.jpg"
typical = src + "gateway2018_p24_vector_gis_overlay.jpg"

def assess(maximum, support, deductions):
    points = math.fsum(issue[0] for issue in deductions)
    return {"max": maximum, "awarded": round(maximum - points, 2), "citations": support,
            "deductions": [{"points": score, "reason": reason, "citations": source, "reviewed_views": views}
                           for score, reason, source, views in deductions]}

exterior = {
    "windows_and_openings": assess(3.0, [p38, cam67, cam68, west, typical], [
        (.08, "The diagonal strips match the broad stepping, but exposed historical imagery and the vector-derived schedule differ on one to two panes on the lower runs. The r02 pane schedule was confirmed in the saved geometry.",
         [src+"purdue_shorthand_1980s_knoy_east_plaza.jpg", typical], [ext+"e.jpg", ext+"ne.jpg"]),
        (.10, "Northeast step ends and long north ribbon bands match the measured plan rhythm, with insufficient unobstructed close photography to verify each sill and jamb alignment.",
         [typical, src+"archives_PPBUC01786_cdm1126_exterior_winter.jpg"], [ext+"n.jpg", ext+"ne.jpg"]),
    ]),
    "signature_architecture": assess(2.5, [p38, featured, west, cam67], [
        (.09, "The six-bay porch and projecting fascia are recognizable. The light soffit edge reads as a separate continuous white trim and the metal letters are darker and less legible from the photographed approach.",
         [p38, featured], [det+"match_p38.jpg", det+"match_featured.jpg", det+"close_letters.jpg"]),
        (.07, "Photographed porch and west approach hardware have more varied wall cap and sconce details. The recessed west door and changed connector era are credible, but the exact adjacent west retaining-wall arrangement cannot be established from the older entrance photo.",
         [west, src+"ecn_cam67_2021_03_17_west_wall_repaired.jpg"], [det+"close_west_entrance.jpg"]),
        (.05, "The south exit has its intended pier and door, with visibly simpler rail and wall-light detail than the photographed exit.",
         [cam67], [det+"close_south.jpg"]),
    ]),
    "proportions_and_roof": assess(2.0, [cam67, cam68, roof], [
        (.13, "Terrace steps, tower, panels, curbs and broad equipment positions align. White roof membranes read uniform, and duct supports and small penetrations remain simpler than the ortho and webcam views.",
         [roof, cam67], [own+"inspect_roof.jpg", det+"close_r3_strip.jpg", ext+"top.jpg"]),
    ]),
    "materials_colour_and_depth": assess(1.5, [p38, featured, cam67, west], [
        (.17, "The photographs show more varied red-brown fired brick and less evenly bright mortar. The procedural joint contrast and repetitive horizontal texture stand out at the near entrance.",
         [p38, featured], [det+"close_letters.jpg", det+"match_p38.jpg"]),
        (.11, "Ribbons and entrance glass are markedly darker and more opaque than the photographed mixture of dark recesses, sky reflections and intermittent interior visibility.",
         [west, featured, cam67], [det+"close_west_entrance.jpg", det+"close_r3_strip.jpg", det+"match_featured.jpg"]),
    ]),
    "whole_building_consistency": assess(1.0, [west, cam67, cam68, roof], [
        (.12, "Principal views are coherent after the west repairs and south schedule revisions. Direct current photography remains incomplete for several north/northeast elevations, and nearby context limits verification of the west approach.",
         [cam68, typical], [ext+"n.jpg", ext+"nw.jpg", ext+"ne.jpg"]),
    ]),
}

interior = {
    "floor_levels_and_slabs": assess(3.0, [typical, cores], [
        (.23, "Stair B is now enclosed, but the gray flights still render with open gaps, no visible rail and no convincing support at the exposed edges. The plan confirms flight allocation, while exact historic stair construction remains uncertain.",
         [cores, typical], [det+"int_stair_B.jpg", det+"plan_L2.jpg"]),
        (.09, "The above-grade cuts support the 4.47 m story rhythm. The L5 continuation and service-level fit remain approximate.",
         [typical, src+"ecn_cam67_cam68_nw_tower_ladder_door_zoom.jpg"], [det+"plan_L4.jpg", det+"plan_L5.jpg"]),
    ]),
    "layout_follows_evidence": assess(3.0, [ground, typical, cores], [
        (.23, "The plan trace now reproduces the major corridor and core topology. In the modeled location attributed to 114, upright door leaves stand without corresponding walls, revealing an incomplete room boundary or failed door-to-wall association.",
         [ground, cores, labs], [det+"plan_L1.jpg", own+"inspect_lab_114.jpg"]),
        (.16, "Upper-level offices and diagonal lab boundaries generally track the plan, with incomplete room-specific furniture and some exterior-facing plan detail still estimated.",
         [typical, labs], [det+"plan_L2.jpg", det+"plan_L3.jpg", det+"plan_L4.jpg"]),
    ]),
    "signature_spaces": assess(2.0, [lobby, labs, cores], [
        (.46, "No specialty lab-specific features were identified by the saved-object audit. 106 contains generic benches without blue test rigs. 114 lacks the fluid-power trainer stands in the photographic record, and the expected 346 studio is unreadable in the interior render.",
         [labs, cores], [own+"inspect_lab_106.jpg", own+"inspect_lab_114.jpg", own+"inspect_lab_346.jpg"]),
        (.11, "The lobby now includes a tan finish, brick piers and blue lockers and rail. Fine exposed terrazzo aggregate, oxide-blue finish and furnishings are less distinct than in the archive photograph.",
         [lobby], [det+"int_lobby.jpg"]),
    ]),
    "materials_ceilings_and_lighting": assess(2.0, [lobby, labs], [
        (.28, "Bright troffer rectangles coexist with very dim circulation, the lobby and stair. The independently reopened asset contains no light objects, and the corridor and stair remain substantially underlit in Cycles.",
         [lobby, labs], [own+"inspect_corridor.jpg", det+"int_stair_B.jpg", det+"int_lobby.jpg"]),
        (.15, "Door leaves and lab benches retain plain block geometry and finishes, with less hardware and equipment variation than the source photographs.",
         [labs, lobby], [own+"inspect_lab_106.jpg", own+"inspect_lab_114.jpg"]),
    ]),
}

def total(criteria):
    assert math.isclose(math.fsum(row["max"] for row in criteria.values()), 10.0)
    return round(math.fsum(row["awarded"] for row in criteria.values()), 2)

ex_score, int_score = total(exterior), total(interior)
gates = {
    "identity": {"result": "pass", "evidence": "Knoy Hall recognizably matches its stepped plan, south bar, and double entrance orientation."},
    "reference_coverage": {"result": "fail", "evidence": "North and northeast close ground photography and much of the room-specific interior evidence are incomplete."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "Approach finish, stair support/rail, room-specific labs, and interior illumination remain materially discrepant."},
    "reopen": {"result": "pass", "evidence": "Blender 5.3 independently reopened exact candidate with matching evidence SHA."},
    "collection": {"result": "pass", "evidence": "Expected scene and collection, 194 objects, identity root and all meshes parented to root."},
    "portability": {"result": "pass", "evidence": "No libraries or unpacked image assets."},
    "no_footprint_regression": {"result": "pass", "evidence": "All 30 saved reference wire vertices match the r00 base verbatim. Four exterior masonry or paving meshes extend only 0.05 m below paving grade. Removed connector volumes align with dated photographs."},
}
accepted = ex_score >= 10 and int_score >= 10 and all(g["result"]=="pass" for g in gates.values())
result = {
    "building_id": "knoy_hall", "revision": "r02", "asset_path": "modular/buildings/knoy_hall.blend", "asset_sha256": digest,
    "reviewer": "Independent visual reviewer", "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "mode": "exterior_and_interior", "score": ex_score, "exterior_score": ex_score, "interior_score": int_score, "max_score": 10,
    "criteria": exterior, "evidence": [p38, featured, cam67, cam68, west, roof, labs, lobby, ground, typical],
    "reviewed_views": [ext+n+".jpg" for n in outside["views"]] + [det+v["file"] for v in detail["views"].values()]
                      + [own+v["file"] for v in independent["views"].values()],
    "findings": [
        {"facade_or_feature": "Approach details and materials", "required_correction": "Refine facade joint tone and reflection, porch metal letters and wall caps, and visible exit/approach hardware."},
        {"facade_or_feature": "Stair B and lab 114", "required_correction": "Verify flight backing/support and railing geometry and repair the detached door geometry or its missing wall partition."},
        {"facade_or_feature": "Labs 106, 114 and 346", "required_correction": "Add source-specific equipment or the photographed studio finishes and verify with room-matched cameras."},
        {"facade_or_feature": "Interior circulation", "required_correction": "Improve stair, lobby and corridor illumination while retaining the known fixture phase and geometry."},
    ],
    "uncertainties": ["The west retaining wall and courtyard archaeology are era-dependent.", "Current close north/northeast images are incomplete.", "Some historical interior photographs have incomplete orientation or room coverage."],
    "gates": gates, "acceptance_threshold": 10.0, "threshold_approval": None, "accepted": accepted,
    "interior": {"score": int_score, "max_score": 10, "criteria": interior,
                 "scope_exclusions": ["Below-grade rooms and basements"], "accepted": int_score >= 10},
    "overall_accepted": accepted, "valid": True,
}
(review/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(f"Exterior {ex_score:.2f}, interior {int_score:.2f}, accepted {accepted}")
