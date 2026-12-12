"""Score the exact saved Lambertus Hall r05 library using the recorded visual findings."""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

review = Path(__file__).resolve().parent
asset = Path(sys.argv[1]) if len(sys.argv) > 1 else review.parents[3] / "modular/buildings/lambertus_hall.blend"
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
aud = "audit/lambertus_hall/second_pass/"
src, rv, model = aud + "sources/", aud + "review_r05/", aud + "r05/"
probe = json.loads((review / "fresh_open.json").read_text())
official = json.loads((review.parent / "r05/renders/render_meta.json").read_text())
interior = json.loads((review.parent / "r05/interior/review_render_meta.json").read_text())
supplement = json.loads((review / "review_render_meta.json").read_text())
assert digest == "eb394e18632ce5e4b7fc4d41894e88c52a58a36ee1bc1b0cf9f334df3c4d49ad"
assert all(m["asset_sha256"] == digest for m in (probe, official, interior, supplement))
assert official["engine"] == interior["engine"] == supplement["engine"] == "CYCLES"
assert probe["collection"] == "Asset_lambertus_hall"
assert probe["scene"] == "Building_lambertus_hall"
assert not (probe["linked_libraries"] or probe["external_images"] or probe["catwalk_objects"])
assert len(probe["lights"]) == 244
assert probe["root_transforms"] == {"AssetRoot": [[int(i == j) for j in range(4)] for i in range(4)]}
assert [[round(v, 3) for v in row] for row in probe["bounds"]] == [[-4.371, -34.197, 0.0], [24.650, 35.736, 22.800]]
assert all((p["hit"] is not None) == (p["xyz"][0] == -1.8) for p in probe["west_recess_slab_checks"])

def assess(maximum, evidence, deductions):
    return {
        "max": maximum,
        "awarded": round(maximum - math.fsum(item[0] for item in deductions), 2),
        "citations": evidence,
        "deductions": [{"points": points, "reason": reason, "citations": sources, "reviewed_views": views}
                       for points, reason, sources, views in deductions],
    }

north = rv + "purdue_webcam_2023_06_20.jpg"
west = rv + "purdue_webcam67_2023_06_20.jpg"
roof = src + "indiana_ortho_2023_lmbs.jpg"
commons = src + "ennead_int0028.jpg"
alcove = src + "bsa_n292.jpg"
lab = src + "ennead_dsc6339.jpg"

exterior_criteria = {
    "windows_and_openings": assess(3.0, [north, west, src + "cs_eastM_BDEF.jpg"], [
        (.31, "Five separated stair-side windows and a nearly uninterrupted seven-lite upper curtain wall appear in the ECN north image. The saved asset models a full-height narrow strip and separates the upper curtain wall with a broad masonry band.",
         [north], [rv + "north_webcam_pose.jpg", model + "renders/n.jpg"]),
        (.12, "The east punched window heads and one of the east slots still lack comparable as-built outside photography. The three six-window office bays and two slot locations broadly follow plan evidence.",
         [src + "plan_E_level4.jpg", src + "cs_eastM_BDEF.jpg", alcove], [rv + "east_cycles.jpg"]),
    ]),
    "signature_architecture": assess(2.5, [north, west], [
        (.20, "The photographed north vestibule is framed by a projecting light metal surround with a separate black projecting entrance and a visible Lambertus Hall name. The model has exposed brick sides, dark cap, and no comparable entrance name.",
         [north], [model + "renders/entry.jpg", model + "renders/n.jpg"]),
        (.07, "The west fins and recess rhythm are recognizable, though the oblique metal/glass silhouette and narrow reveals read flatter than the photographed recesses.",
         [west, src + "zoom_ded_west.jpg"], [model + "renders/sw.jpg", rv + "west_cycles.jpg"]),
    ]),
    "proportions_and_roof": assess(2.0, [roof, west], [
        (.09, "The roof's major equipment positions and setbacks align in broad terms. The photographed membrane has darker patches and additional fittings, and the bright exposed duct is too prominent in the direct north comparison.",
         [roof, north], [model + "renders/top.jpg", rv + "north_webcam_pose.jpg"]),
    ]),
    "materials_colour_and_depth": assess(1.5, [north, west, src + "crop_e0007_brick.jpg"], [
        (.12, "The east office facade shows repeat bright white illumination on the exterior brick at two banks of windows. This persists in independently rendered Cycles views.",
         [alcove, src + "brickworks_160m.jpg"], [rv + "east_cycles.jpg", model + "renders/e.jpg"]),
        (.10, "North and west glass transmit bright partitions, workstations and luminaires much more strongly than the darker reflections in the Purdue webcam photographs.",
         [north, west], [rv + "north_webcam_pose.jpg", rv + "west_cycles.jpg"]),
        (.06, "The warmer masonry color is plausible, but dark units are more heavily peppered across the face than in the photo crop.",
         [src + "crop_e0007_brick.jpg", west], [model + "renders/recess.jpg"]),
    ]),
    "whole_building_consistency": assess(1.0, [north, west, roof], [
        (.10, "Most massing holds across the eight views. The east approach and punched details remain partly undocumented by current outdoor photos.",
         [roof, alcove, src + "plan_B_cores_canopy_grid.jpg"], [model + "renders/ne.jpg", model + "renders/se.jpg"]),
    ]),
}
interior_criteria = {
    "floor_levels_and_slabs": assess(3.0, [src + "plan_B_level1.jpg", src + "plan_C_level2.jpg"], [
        (.10, "The north commons passage slope and end steps remain unverified in geometry. The five broad floor levels and west slab edges agree with the plan sections.",
         [src + "plan_BC_north_lobby_grid.jpg", commons], [model + "interior/north_commons.jpg", rv + "floor_1.jpg"]),
    ]),
    "layout_follows_evidence": assess(3.0, [src + f"plan_{p}_level{n}.jpg" for n, p in enumerate("BCDEF", 1)], [
        (.18, "The five cut plans confirm the large high bay and adjacent offices, but multiple upper room fits and contents use approximate plan symbols with little direct photographic support.",
         [src + "plan_D_level3.jpg", src + "plan_E_level4.jpg", src + "plan_F_level5.jpg"], [rv + "floor_3.jpg", rv + "floor_4.jpg", rv + "floor_5.jpg"]),
    ]),
    "signature_spaces": assess(2.0, [commons, alcove, lab], [
        (.13, "The high bay has crane runways and ducts, but the smooth light deck and sparse overhead service density remain materially simpler than the exposed deck and dense services in the photograph.",
         [commons, src + "purdue_ie_lightsout.jpg"], [model + "interior/high_bay_cross.jpg"]),
        (.08, "The alcove seating and blue recess read correctly. The model's heavy pale mullions and dark outside context differ from the finer glazing and bright brick beyond.",
         [alcove], [model + "interior/east_alcove.jpg"]),
        (.08, "Typical lab equipment and bench layout are visible, with limited individual service drops, cable detailing and equipment variety.",
         [lab], [model + "interior/teaching_lab.jpg"]),
    ]),
    "materials_ceilings_and_lighting": assess(2.0, [commons, alcove, lab], [
        (.17, "Lights now reach the main surfaces. The distribution remains flatter and whiter than the photographed pools and skylight-side contrast, especially on high bay floors and commons walls.",
         [commons, src + "purdue_ie_lightsout.jpg"], [model + "interior/high_bay_cross.jpg", model + "interior/north_commons.jpg"]),
        (.12, "The teaching lab's short separated fixtures and muted window light differ from photographed linear luminaires and strong daylight. Floor and bench finishes retain limited variation.",
         [lab, alcove], [model + "interior/teaching_lab.jpg", model + "interior/east_alcove.jpg"]),
    ]),
}

def total(criteria):
    assert math.isclose(math.fsum(c["max"] for c in criteria.values()), 10.0)
    return round(math.fsum(c["awarded"] for c in criteria.values()), 2)

vex, vin = total(exterior_criteria), total(interior_criteria)
gates = {
    "identity": {"result": "pass", "evidence": "Purdue FID 433, Lambertus Hall west bar, distinct from Dudley FID 432."},
    "reference_coverage": {"result": "fail", "evidence": "Two ECN webcam viewpoints now substantiate north and west. East ground photography remains partial."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "North windows and vestibule diverge from the as-built photographs. Independent Cycles renders confirm unwanted east light spill."},
    "reopen": {"result": "pass", "evidence": "Freshly opened in Blender 5.3.0. The reopened file and all Cycles view metadata have the same SHA-256."},
    "collection": {"result": "pass", "evidence": "Preserved expected asset collection, 770 objects and identity root."},
    "portability": {"result": "pass", "evidence": "No linked libraries or unpacked external image dependencies."},
    "no_footprint_regression": {"result": "pass", "evidence": "Reopened local envelope matches r04; recess control rays reproduce the last revision and roof footprint corresponds to the Purdue GIS footprint and orthophoto."},
}
views = [model + "renders/" + n + ".jpg" for n in official["views"]]
views += [model + "interior/" + n + ".jpg" for n in interior["cameras"]]
views += [rv + n + ".jpg" for n in supplement["cameras"]]
views += [rv + f"floor_{n}.jpg" for n in range(1, 6)]
result = {
    "building_id": "lambertus_hall",
    "revision": "r05",
    "asset_path": "modular/buildings/lambertus_hall.blend",
    "asset_sha256": digest,
    "reviewer": "Independent visual reviewer",
    "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "mode": "exterior_and_interior",
    "score": vex,
    "exterior_score": vex,
    "interior_score": vin,
    "max_score": 10,
    "criteria": exterior_criteria,
    "evidence": [north, west, roof, commons, alcove, lab],
    "reviewed_views": views,
    "findings": [
        {"facade_or_feature": "North elevation", "required_correction": "Rebuild the wide, continuous seven-lite upper curtain wall, five discrete stair windows, metal vestibule surround and named secondary doorway to match ECN cam68."},
        {"facade_or_feature": "East lighting and exterior glass", "required_correction": "Stop the model's interior area lights illuminating east brick. Calibrate exterior glass against the darker north and west photographed reflections."},
        {"facade_or_feature": "Interior layout and finish", "required_correction": "Verify the commons grade change and improve ceiling service density, lighting balance and fit-out fidelity."},
    ],
    "uncertainties": [
        "The east punched elevation remains partly verified by plans and overhead imagery.",
        "Exact reflectance and exposure cannot be recovered from the photographs.",
        "The EEVEE plan script's supplemental sign picture reports a full shadow buffer. Exterior visual judgments use Cycles instead.",
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": vex >= 10 and vin >= 10 and all(v["result"] == "pass" for v in gates.values()),
    "interior": {"score": vin, "max_score": 10, "criteria": interior_criteria, "scope_exclusions": ["Dudley Hall", "Below grade basement"], "accepted": vin >= 10},
    "valid": True,
}
result["overall_accepted"] = result["accepted"]
(review / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print(f"Exterior {vex:.2f}, interior {vin:.2f}, accepted {result['accepted']}")
