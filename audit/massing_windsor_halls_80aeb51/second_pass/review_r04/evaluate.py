"""Score the independent Windsor Halls visual evidence and exact-file gates."""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

review = Path(__file__).resolve().parent
asset = Path(sys.argv[1])
build = review.parent / "r04"
inspection = json.loads((review / "fresh_open.json").read_text())
bounds = json.loads((review / "extent_probe.json").read_text())
render_check = json.loads((build / "fresh_open_check.json").read_text())
hash_value = hashlib.sha256(asset.read_bytes()).hexdigest()
assert hash_value == inspection["asset_sha256"] == bounds["asset_sha256"] == render_check["blend_sha256"]
assert hash_value == "d62f137c5170d21b3edeb5441a416f079180104f54052661e5e2f8b5e00e4187"
assert inspection["object_count"] == 62 and inspection["mesh_count"] == 8
assert render_check["PASS_ALL"]
assert len(list(build.glob("*.png"))) == 12
assert bounds["mesh_bounds_local"]["Windsor_Slate_Roofs"][1][2] == 19.44
assert bounds["trim_above_residence_lidar_max"]["WND_Indiana_Limestone"]["max_m"] == 20.6
assert len(bounds["packed_images"]) == 20 and not bounds["unpacked_files"]
assert not any(inspection[k] for k in ("linked_libraries", "external_images", "no_material", "not_under_root"))

def assess(maximum, strength, deductions):
    rows = [
        {"points": points, "reason": reason, "sources": refs, "model_views": models}
        for points, reason, refs, models in deductions
    ]
    return {"max": maximum, "awarded": round(maximum - math.fsum(d["points"] for d in rows), 2),
            "strength": strength, "citations": sorted({p for d in rows for p in d["sources"]}),
            "deductions": rows}

exterior = {
    "windows_and_openings": assess(3.0, "The street-facing oriel pavilions have paired flanking windows, and Wood's plaza arms now have a coherent eight-bay cadence. Garden windows, dark sashes and leaded divisions are visible.", [
        (.15, "The residence arms repeat closely similar pairs, dense diamond leading and bright raised surrounds. The visible lower openings vary more in the hero and portal sources.", ["purdue_housing_windsor_hero.jpg", "sv_01_warren_south_3rd_wide.jpg", "sv_04_vawter_north_4th_wide.jpg"], ["ext_11", "ext_12", "ext_13", "ext_20"]),
        (.13, "The Woods plaza arm walls are more uniformly glazed at each level; neighboring end and dormer openings also vary in the source. Exact courtyard fenestration remains unverified.", ["wold_renovation.jpg", "sv_07_wood_west_3rd_wide.jpg", "sv_08_wood_nw_wing_wide.jpg"], ["ext_11", "ext_15", "ext_19"]),
        (.10, "Garden casement rims are present. Some dark infill elements represent the opening without its full glazing and below-grade relationship.", ["sv_01_warren_south_3rd_wide.jpg", "sv_04_vawter_north_4th_wide.jpg"], ["ext_13", "ext_20", "extent_probe.json"]),
    ]),
    "signature_architecture": assess(2.5, "Canted limestone oriels, Tudor portals, stepped brick gables and a round sculpture island replace the schematic r02 details.", [
        (.16, "The oriel proportions and spandrel relief remain simplified. The bright surround omits the original panel and molding depth, and the balcony/coping rhythm is less differentiated.", ["wold_renovation.jpg", "sv_04_vawter_north_4th_wide.jpg"], ["ext_11", "ext_12", "ext_21"]),
        (.14, "Photo-matched portal views omit or understate the extended Vawter terraces and retaining elements; the Tudor door assemblies and lanterns remain approximate.", ["sv_01_warren_south_3rd_wide.jpg", "sv_04_vawter_north_4th_wide.jpg"], ["ext_12", "ext_13"]),
        (.10, "The central fountain/plaza figure is represented by an approximate posed group. The architect's photograph shows more specifically intertwined figures and layered pedestal detail.", ["wold_renovation.jpg", "purdue_housing_windsor_hero.jpg"], ["ext_01", "ext_11"]),
    ]),
    "proportions_and_roof": assess(2.0, "The three residence chevrons, steep slate roof topology, Wood annex and most Dining Court lobes fit the aerial silhouettes.", [
        (.05, "The slate-roof group reaches 19.44 m and the exterior shell 19.40 m, consistent with the upper range of the archived 18.77–19.48 m residence-hall values. Decorative limestone still reaches 20.60 m, and the overlapping brick material in the trim group reaches 19.50 m. The highest narrow elements lack measured photo control.", ["ndhm_heights_windsor_2018.json", "indiana_2023_6in_windsor.jpg"], ["ext_07", "ext_11", "extent_probe.json"]),
        (.15, "The Dining Court wedge and western lobe are present, but the northern lobe and some roof transitions still have an incomplete 2023 ortho match.", ["indiana_2023_6in_windsor.jpg", "indiana_2023_6in_windsor_overlay.jpg"], ["ext_09", "ext_22", "ext_23"]),
    ]),
    "materials_colour_and_depth": assess(1.5, "The brick, charcoal slate, dark leaded sash and limestone palette are recognizable. The false bright teal eave strip is gone.", [
        (.12, "Limestone is slightly warmer and less white. The surrounds and oriels retain more uniform hue and reflectance than the weathered limestone in the photographs.", ["wold_renovation.jpg", "sv_04_vawter_north_4th_wide.jpg"], ["ext_11", "ext_12", "ext_21"]),
        (.10, "Large brick surfaces and window recesses read flatter and more evenly coral than the varied red-brown walls in the official and street-level images.", ["purdue_housing_windsor_hero.jpg", "sv_01_warren_south_3rd_wide.jpg"], ["ext_11", "ext_13", "ext_20"]),
    ]),
    "whole_building_consistency": assess(1.0, "Aerials and eight street view comparisons distinguish the halls from each other and from neighboring Windsor assets.", [
        (.13, "Several street captures are obstructed, and close current courtyard and Dining Court façade verification remains incomplete. Photo-match focal heights and principal-level details are only approximate.", ["sv_02_warren_east_russ_wide.jpg", "sv_03_vawter_east_russ_wide.jpg", "sv_05_vawter_nw_wide.jpg"], ["ext_04", "ext_17", "ext_18"]),
    ]),
}

interior = {
    "floor_levels_and_slabs": assess(3.0, "Wood cutaways show coherent occupied first and second floor plates. Stair, oriel and window levels are visibly more consistent than r02.", [
        (.40, "Purdue and the renovation architect locate the dining program below Warren and Vawter. The shown marketplace and kitchens start at or above the modeled plane; the file has no below-grade geometry or verified vertical dining and residence transitions.", ["Purdue Windsor Housing", "Scholer Windsor Dining Court", "Purdue Vawter building description"], ["plan_01", "ext_09", "extent_probe.json"]),
        (.25, "The exact room, stair and lower connecting level datums are not documented for all three residences. The saved third-level extent shows above-grade geometric coverage but there is no verified complete upper-level plan.", ["Purdue Windsor Housing", "Wold Windsor renovation"], ["plan_02", "plan_03", "int_14"]),
    ]),
    "layout_follows_evidence": assess(3.0, "The asset contains coherent rooms, bathrooms, hallways, study areas, dining stations, and separate cooking and service areas. A representative double has beds, desks and wardrobes.", [
        (.62, "The renovation program documents several separate dining areas and eight serving areas with total capacity of about 500. The saved floor cut presents a far smaller single-room seating arrangement with five main stations.", ["Scholer Windsor Dining Court", "Purdue Dining current station description"], ["plan_01", "int_01", "int_02"]),
        (.38, "Residence hall room sequence, bathroom locations and lower links largely follow a representative scheme. Purdue's sample double shows built-in closets and two dressers. The rendered room shows two freestanding wardrobes in a different arrangement.", ["Purdue Windsor Housing", "windsor_double_plan.svg", "Wold Windsor renovation"], ["int_10", "int_14", "plan_03"]),
        (.14, "Representative detailed views for Wood and Warren do not independently establish Vawter's actual lobby and upper room arrangement.", ["Purdue Vawter building description"], ["int_12", "int_13", "int_14"]),
    ]),
    "signature_spaces": assess(2.0, "Distinct oriel alcoves, a functioning visual check-in and documented parlor program are recognizable. The Wood parlor includes a stone fireplace, two flanking shelves and distinctive ceiling coffers.", [
        (.18, "Shelf pairs and sconces improve the fireplace composition. The photographed units are built in, with a carved fireplace, continuous wainscot and a broad arch into the curtained bay. These architectural relationships remain simplified or absent.", ["wood_living_room.jpg", "RGCollaborative Wood Hall"], ["int_06", "int_07"]),
        (.29, "The model's tall timber-trussed single marketplace and terrace-side check-in are visually coherent but unsupported as an exact representation of the documented separate dining spaces and more intimate atmosphere.", ["Scholer Windsor Dining Court", "Purdue Windsor Housing"], ["plan_01", "int_01", "int_03"]),
    ]),
    "materials_ceilings_and_lighting": assess(2.0, "The model renders a coherent selection of oak, tile, warm artificial lighting, daylight, and food-service and community bath details.", [
        (.15, "Octagonal coffers, sconce fixtures and matte carpet now read in the saved parlor. The photographed dense scroll carpet, ornamental stone fireplace, profiled coffers, sconces across the wall sequence and daylight through curtained windows differ visibly.", ["wood_living_room.jpg", "RGCollaborative Wood Hall"], ["int_06", "int_07"]),
        (.15, "The 2005 dining design describes earth-tone tile, oak and fireplace alcoves. The model uses uniform gray tile at the serving stations and pale plank floor in the main room. Exact current finishes remain undocumented in available interior photos.", ["Scholer Windsor Dining Court"], ["int_01", "int_02"]),
        (.10, "Furniture and corridor fixtures are largely repeated approximations. The available designer reference shows historic restored fittings and a larger palette range across spaces.", ["wood_living_room.jpg", "wood_basement_renovation.jpg"], ["int_08", "int_09", "int_14"]),
    ]),
}

def score(criteria):
    assert math.isclose(math.fsum(c["max"] for c in criteria.values()), 10)
    return round(math.fsum(c["awarded"] for c in criteria.values()), 2)

exterior_score, interior_score = score(exterior), score(interior)
gates = {
    "identity": {"result": "pass", "evidence": "Wood, Warren, Vawter and Dining Court agree with the distinctive group and archived GIS rings. Shealy and Duhme are separate."},
    "reference_coverage": {"result": "fail", "evidence": "Several exterior courtyard faces and most interiors are insufficiently documented. Newly collected Wood parlor and official room and dining information improve but do not complete coverage."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "Residual trim heights, Dining Court footprint, garden-level windows, dining program and parlor details differ from source evidence."},
    "reopen": {"result": "pass", "evidence": "Independent Windows Blender 5.3.0 reopen; matching exact SHA in independent probes and staged render check."},
    "collection": {"result": "pass", "evidence": "Expected scene and collection, 62 objects including eight meshes, identity root."},
    "portability": {"result": "pass", "evidence": "20 of 20 images packed, no external image references or linked libraries."},
    "no_footprint_regression": {"result": "pass", "evidence": "Root at identity, shell bound local x -55.733..55.366, y -71.798..71.745, grade 0. Restored Wood annex reaches archived target; additional foliage extends beyond the structural perimeter. Existing FID66 lobe and tallest limestone details are recorded under corresponding visual criteria."},
}
out = {
    "building_id": "massing_windsor_halls_80aeb51", "revision": "r04", "asset_path": "modular/buildings/massing_windsor_halls_80aeb51.blend",
    "asset_sha256": hash_value, "reviewer": "independent visual reviewer",
    "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "review_mode": "exterior_and_interior",
    "method": "Fresh reopen, extent measurement and visual review of the 12-view exact r04 packet, plus r03 reviews for areas outside the r04 camera set.",
    "score": exterior_score, "exterior_score": exterior_score, "interior_score": interior_score, "max_score": 10, "criteria": exterior,
    "evidence": {"staged_render_check": "../r04/fresh_open_check.json", "external_sources": "../review_r03/sources/index.json",
                 "source_index": "../sources/source_index.json", "geometry_check": "extent_probe.json"},
    "previous_scores": {"exterior": 8.49, "interior": 7.04},
    "compared_views": ["exact_render_contact.jpg", "source_comparisons.jpg"],
    "reviewed_views": [f"../r04/{p.name}" for p in sorted(build.glob("*.png"))],
    "findings": [
        {"facade_or_feature": "Warren/Vawter pavilions and Windsor roof", "required_correction": "The roof groups align substantially better with LiDAR. Verify tall limestone trim points individually and match details and varied glazing to closer photos."},
        {"facade_or_feature": "Dining layout and levels", "required_correction": "Model the documented connected dining rooms and serving areas at verified levels, including the lower setting and remaining north lobe where evidence supports it."},
        {"facade_or_feature": "Wood Hall living room", "required_correction": "Refine the new coffers, sconces and shelving to incorporate the photographed wall panelling, fireplace details, carpet motif and arched window bay."},
    ],
    "uncertainties": ["The source set includes dated and obstructed outdoor photos.", "Detailed contemporary full floor plans and exact Dining Court finish photography remain missing.", "Thin chimney maxima can be underrepresented in archived raster LiDAR."],
    "gates": gates, "acceptance_threshold": 10.0, "threshold_approval": None,
    "accepted": exterior_score == 10 and all(gate["result"] == "pass" for gate in gates.values()),
    "interior": {"score": interior_score, "max_score": 10, "criteria": interior, "accepted": interior_score == 10,
                 "scope_exclusions": ["Shealy and Duhme separate assets"]}, "valid": True,
}
out["overall_accepted"] = out["accepted"] and out["interior"]["accepted"]
(review / "result.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted {out['overall_accepted']}")
