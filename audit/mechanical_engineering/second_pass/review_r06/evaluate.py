"""Evaluate independent Mechanical Engineering exterior and interior awards."""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

folder = Path(__file__).resolve().parent
asset = Path(sys.argv[1]) if len(sys.argv) > 1 else folder.parents[3] / "modular/buildings/mechanical_engineering.blend"
inspection = json.loads((folder / "fresh_open.json").read_text())
sha = hashlib.sha256(asset.read_bytes()).hexdigest()
assert sha == inspection["asset_sha256"] == "331263918bb10ef60ff0d5cb66a1e245838536f5faf46af43a4b15975c1a6d79"
for name in ("rv_meta.json", "return_meta.json"):
    assert json.loads((folder / name).read_text())["asset_sha256"] == sha
assert inspection["world_bounds"] == [[-55.176, 62.785], [-30.772, 58.6], [0.0, 23.3]]
assert not any(inspection[key] for key in ("linked_libraries", "external_images", "no_material", "not_under_root"))

def criterion(maximum, strength, deductions):
    detail = [
        {"points": points, "reason": reason, "source_evidence": sources, "model_views": views}
        for points, reason, sources, views in deductions
    ]
    return {
        "max": maximum, "awarded": round(maximum - math.fsum(d["points"] for d in detail), 2),
        "strength": strength, "citations": sorted({s for d in detail for s in d["source_evidence"]}),
        "deductions": detail,
    }

ext = {
    "windows_and_openings": criterion(3, "The 1932 bar has the visible 14-bay and 3-bay wings flanking the pavilion, four bays on the NE end and the distinct F3 triple. The Gatewood front has four repeated bays and two upper windows over the porch. Its photographed return has four windows per row. The 1942 stair glass block is eight by twelve.", [
        (.12, "Current ground-level observations remain incomplete for 1932 SE, the 1929 light court and ends, parts of 1942 SE, and the Gatewood courtyard and south returns.", ["M16", "M17", "coverage_matrix.md"], ["r06/southeast.png", "r06/eye_south.png"]),
        (.10, "Gatewood lower pairs now have the documented widths, but the central band and upper mullion profiles are still heavier and simpler than the reflective aluminum units in M02 and I17.", ["M02", "I17", "M24"], ["rv_m02_gatewood.png", "rv_m24_return_matched.png"]),
    ]),
    "signature_architecture": criterion(2.5, "The 1932 crest is now wide and chamfered, the fanlight is larger, and the Gatewood plaque and 1942 parapet diamonds are present.", [
        (.16, "Repeated brick stubs project across the historic portal's pale intrados and fanlight perimeter. M20 shows continuous curved limestone there.", ["M20", "M23"], ["rv_m20_portal_up.png"]),
        (.07, "Rounded raised rosettes and thick, shallow surface lettering approximate the original fine relief and incised lettering.", ["M20", "M22"], ["rv_m20_portal_up.png", "rv_m21_portal_frontal.png"]),
        (.06, "Arch/vestibule profiles retain small differences, including the less articulated historic door head and Gatewood capital molding.", ["M02", "M21", "M23"], ["rv_m02_gatewood.png", "rv_m21_portal_frontal.png"]),
    ]),
    "proportions_and_roof": criterion(2, "Five connected wings and principal roof profiles agree with the orthophoto. A narrower muted brown 1929 gable with flanking decks is closer to M16 and M17.", [
        (.06, "Additional louvers and equipment are useful, but the penthouse assemblies, vent pedestals and roof-edge fittings read more regular and simplified than M16 and M17.", ["M16", "M17"], ["rv_roof_1929_close.png", "r06/roof.png"]),
        (.03, "Some rear roof and bridge junctions remain estimated from the aerials and plans.", ["M16", "M17", "I11"], ["r06/southeast.png", "r06/roof.png"]),
    ]),
    "materials_colour_and_depth": criterion(1.5, "The darker warm brick, subdued gable and graphite flat roofs improve the wing materials in daylight.", [
        (.12, "The 1942 and Gatewood glass reveal prominent white fixture rectangles at daytime exposure; the corresponding architectural photos are dominated by darker reflections and interiors appear subtler.", ["M02", "M24", "M05"], ["rv_m24_return_matched.png", "rv_m05_ne_corner.png", "rv_east_1942.png"]),
        (.10, "The flat decks read as a high-contrast repeating mottled pattern and the 1929 flanks are lighter under neutral sky than the weathered dark surfaces in the orthophoto.", ["M16", "M17"], ["rv_roof_1929_close.png", "r06/roof.png"]),
    ]),
    "whole_building_consistency": criterion(1, "The principal elevations, corner views and overhead render show a consistent multi-wing composition with no visible placement regression.", [
        (.12, "The complete modeled complex exceeds what current photo angles verify. Aerial and plan coverage cannot verify rear-window reveals and terrace details.", ["M16", "M17", "coverage_matrix.md"], ["r06/south.png", "r06/east.png", "r06/roof.png"]),
    ]),
}
interior = {
    "floor_levels_and_slabs": criterion(3, "The cutaway shows plan-aligned room bands, stair cores and the open atrium. The modeled upper levels align with the exterior floor bands.", [
        (.16, "The photographed Gatewood transition and 1929 connector level steps/ramps are unresolved.", ["I10", "I11", "I39"], ["rv_cut_plan_z6_5.png"]),
        (.10, "The ground stair glass opens up part of the switchback, but the landing-to-upper stair relationship remains tight and does not reproduce the open bright volume in I27.", ["I27", "I10", "I11"], ["rv_stair_open.png", "rv_stair_landing_matched.png"]),
    ]),
    "layout_follows_evidence": criterion(3, "The main wing zoning, internal corridor and pod topology, atrium and classroom are supported by the 2015 and 2025 references.", [
        (.19, "The 1932 bar interior is still largely fitted to the pre-renovation partitions and exterior pier grid rather than the issued 2025 room topology.", ["I03", "I11", "I12", "I13"], ["rv_cut_plan_z6_5.png", "r06/interior/int_bar_f1_donor.png"]),
        (.11, "The 1929 F1 corridor has the correct single-loaded window wall, pods and inlay, but the near pier occludes the documented glazed lab frontage. Machine placement is indicative.", ["I28", "I31", "I34"], ["r06/interior/int_1929_f1_corridor.png", "r06/interior/int_1929_shop.png"]),
    ]),
    "signature_spaces": criterion(2, "The Hollander Atrium has the Heavilon clock, new storefront and display cases, the lecture room has stepped rows and linear lighting, and the shop now distinguishes mills and lathes.", [
        (.10, "The new display frontage reads as a row of isolated display boxes and narrowly framed openings; the real atrium has broader lab transoms, active visible rooms and a continuous occupied edge.", ["I18", "I14"], ["rv_int_atrium.png", "rv_atrium_storefront.png"]),
        (.07, "The historic portal stair remains more compressed than the open two-level stair with large daylight glazing in the renovation photograph.", ["I27"], ["rv_stair_landing_matched.png"]),
        (.03, "The classroom reproduces the broad envelope and fixture pattern, while side exit and small furniture details remain simplified.", ["I15"], ["rv_int_classroom.png"]),
    ]),
    "materials_ceilings_and_lighting": criterion(2, "Linear classroom fixtures and timber-topped clear balcony rails improve on r05. Shop lighting is sufficient to identify the new machines.", [
        (.15, "The Hollander Atrium still renders flatter and dimmer than reference, with little illuminated spill from the ceiling and case lights and lower roof-well brightness.", ["I14", "I18"], ["rv_int_atrium.png", "rv_atrium_f2_matched.png"]),
        (.13, "Case contents, shop fixtures and lab furniture remain schematic; the real spaces show a richer finish and more identifiable display and equipment detailing.", ["I18", "I15", "I31", "I34"], ["rv_atrium_storefront.png", "rv_int_classroom.png", "r06/interior/int_1929_shop.png"]),
    ]),
}

def score(criteria):
    assert math.fsum(c["max"] for c in criteria.values()) == 10
    return round(math.fsum(c["awarded"] for c in criteria.values()), 2)

ext_score = score(ext)
int_score = score(interior)
gates = {
    "identity": {"result": "pass", "evidence": "Named 1932 portal, Gatewood porch, four eras, LiDAR roof heights and footprint match."},
    "reference_coverage": {"result": "fail", "evidence": "Rear and court face photographs remain incomplete. Plans and aerials confirm their broad positions only."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "1932 portal intrados shows projecting brick. I27 stair and 2025 bar/connector layout remain visibly incomplete."},
    "reopen": {"result": "pass", "evidence": "Exact r06 reopened in new Blender 5.3 process. Compare fresh_open.json and SHA in each independent render metadata file."},
    "collection": {"result": "pass", "evidence": "Asset_mechanical_engineering has 312 objects, 302 meshes and a single identity root."},
    "portability": {"result": "pass", "evidence": "No linked libraries, external images or mesh objects with missing materials."},
    "no_footprint_regression": {"result": "pass", "evidence": "Independently measured visible bounds match the r05 independent implementation using visible world vertices: x -55.176..62.785, y -30.772..58.600, z 0.0..23.300. The top view preserves the four-era envelope."},
}
all_models = [p.name for p in sorted(folder.glob("rv_*.png"))]
reference_ids = sorted({item for c in (*ext.values(), *interior.values()) for item in c["citations"]})
out = {
    "building_id": "mechanical_engineering", "revision": "r06", "asset_path": "modular/buildings/mechanical_engineering.blend",
    "asset_sha256": sha, "reviewer": "independent visual reviewer", "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "review_mode": "exterior_and_interior", "score": ext_score, "exterior_score": ext_score, "interior_score": int_score, "max_score": 10,
    "criteria": ext,
    "evidence": {"source_index": "audit/mechanical_engineering/second_pass/reference_index.json", "reference_ids": reference_ids,
                 "facade_coverage": "audit/mechanical_engineering/second_pass/coverage_matrix.md", "fresh_open": "fresh_open.json",
                 "prior_comparisons": "audit/mechanical_engineering/second_pass/review_r05/"},
    "reviewed_views": all_models + [f"r06/{name}.png" for name in ("north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof", "eye_north", "eye_south", "eye_east", "eye_west")] + [
        f"r06/interior/{name}.png" for name in ("int_atrium_clock", "int_1929_f1_corridor", "int_1929_shop", "int_bar_f1_donor", "glz_1942_east")],
    "findings": [
        {"facade_or_feature": "1932 historic portal", "required_correction": "Clear or line the full arch aperture to keep brick away from the inner stone ring at oblique angles."},
        {"facade_or_feature": "1932 bar and inter-wing transitions", "required_correction": "Fit current room and core partitions to the 2025 plans. Model the 1929 connector and photo-documented Gatewood change of level without changing the exterior envelope."},
        {"facade_or_feature": "Historic portal stair and Hollander Atrium", "required_correction": "Check the landings, two levels of daylight glazing, atrium storefront exposure and lighting from photo-matched positions."},
        {"facade_or_feature": "Rear and court elevations", "required_correction": "Obtain current elevations or photographs to verify openings, recesses and junctions."},
    ],
    "uncertainties": ["Rear elevation, courtyard and narrow light court photography remains incomplete.", "Some roof equipment and internal room finishes are approximate.", "Basements were excluded from the above-grade model scope."],
    "gates": gates, "acceptance_threshold": 10.0, "threshold_approval": None,
    "accepted": ext_score == 10 and all(gate["result"] == "pass" for gate in gates.values()),
    "interior": {"score": int_score, "max_score": 10, "criteria": interior, "accepted": int_score == 10,
                 "scope_exclusions": ["Below-grade basements"]},
    "valid": True,
}
out["overall_accepted"] = out["accepted"] and out["interior"]["accepted"]
(folder / "result.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"Exterior {ext_score:.2f}, interior {int_score:.2f}, accepted {out['overall_accepted']}")
