"""Sum the independent visual awards and verify the reviewed revision identity."""
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

review_dir = Path(__file__).resolve().parent
asset = Path(sys.argv[1]) if len(sys.argv) > 1 else review_dir.parents[3] / "modular/buildings/lambertus_hall.blend"
probe = json.loads((review_dir / "fresh_open.json").read_text())
meta = json.loads((review_dir.parent / "r04/renders/render_meta.json").read_text())
sha = hashlib.sha256(asset.read_bytes()).hexdigest()
assert sha == probe["asset_sha256"] == meta["asset_sha256"]
assert sha == json.loads((review_dir / "review_render_meta.json").read_text())["asset_sha256"]

source_dir = "audit/lambertus_hall/second_pass/sources/"
revision_dir = "audit/lambertus_hall/second_pass/review_r04/"
official_dir = "audit/lambertus_hall/second_pass/r04/renders/"

def assess(maximum, strength, deductions):
    details = [
        {"points": points, "reason": reason,
         "citations": [source_dir + name for name in sources], "reviewed_views": views}
        for points, reason, sources, views in deductions
    ]
    return {"max": maximum, "awarded": round(maximum - math.fsum(d["points"] for d in details), 2),
            "strength": strength, "citations": sorted({p for d in details for p in d["citations"]}),
            "deductions": details}

exterior = {
    "windows_and_openings": assess(3.0, "West N and M use seven vertical lites and S uses eight on the tall bays and ribbons. Both narrow west slots are clean at the slab edges. North projection meeting glazing reads as three lites.", [
        (.20, "The north main curtain wall, east punched opening heads and second east slot have useful plan evidence but incomplete current photographic verification.", ["plan_B_level1.jpg", "cs_eastM_BDEF.jpg", "bsa_n292.jpg"], ["official/n.jpg", "official/e.jpg", "north_projection.jpg"]),
    ]),
    "signature_architecture": assess(2.5, "Three monumental west brick piers, recessed glazing, and the wall-mounted name reproduce the public face. The south party interface is scoped to Lambertus.", [
        (.10, "The west bay fins and reveal have the right rhythm but read as shallow and flat in the obliques compared with the sharper fin shadows and recessed glass in the dedication views.", ["zoom_ded_west.jpg"], ["official/sw.jpg", "west_recess_letters.jpg"]),
        (.05, "The east canopy and north portal details are inferred between floor-plan and ortho evidence.", ["plan_B_cores_canopy_grid.jpg", "indiana_ortho_2023_lmbs.jpg"], ["official/ne.jpg", "north_projection.jpg"]),
    ]),
    "proportions_and_roof": assess(2.0, "The three long volumes, setbacks, continuous projection roof, parapets and rooftop trunk match the footprint and ortho.", [
        (.08, "The roof face remains a uniformly grey membrane with simplified ducts and equipment housing relative to the patched surface and small fittings in the orthophoto.", ["indiana_ortho_2023_lmbs.jpg"], ["official/top.jpg", "official/ne.jpg"]),
        (.05, "East and north datum heights are transferred from the measured west geometry.", ["ennead_0007_vertical_scale.jpg"], ["official/n.jpg", "official/e.jpg"]),
    ]),
    "materials_colour_and_depth": assess(1.5, "The brick is warmer, the dark roof is closer and the bronze-coloured sign reads correctly from the southwest.", [
        (.12, "Most daylight views still show prominent white fixtures behind the curtain wall. In the west photographs dark sky and trees dominate the glass with only occasional fixture detail.", ["zoom_ded_west.jpg", "purdue_leed_2023_ext.jpg"], ["official/recess.jpg", "west_recess_letters.jpg"]),
        (.10, "The warm brick is closer, but the dark units read as small repeated black flecks rather than local mixed clusters of flashed units in the Ennead crop.", ["crop_e0007_brick.jpg", "brickworks_160m.jpg"], ["west_recess_letters.jpg", "southwest_sign.jpg"]),
    ]),
    "whole_building_consistency": assess(1.0, "Principal angles, obliques and roof remain coherent. No daylight-floor ledges project through the south west recess.", [
        (.10, "No whole ground-level north or east façade reference was recovered; east slot interior-to-exterior and ortho coverage address only part of those faces.", ["bsa_n292.jpg", "indiana_ortho_2023_lmbs.jpg"], ["official/ne.jpg", "official/n.jpg", "official/e.jpg"]),
    ]),
}

interior = {
    "floor_levels_and_slabs": assess(3.0, "L1–L5 cuts and slab-edge probes show five correctly staggered levels, the high-bay void, and corrected upper slabs at the west south notch.", [
        (.10, "The documented north-commons passage fall and end risers remain level or absent in the asset.", ["plan_BC_north_lobby_grid.jpg", "ennead_int0028.jpg"], ["north_commons.jpg", "floor_1.jpg"]),
    ]),
    "layout_follows_evidence": assess(3.0, "The five cuts follow the Lambertus north–south bar, the east service and office strip, and the large lower high bay. Plan C and the fresh scene confirm removal of the Dudley catwalk.", [
        (.18, "Large topology follows plans, but some internal groupings, fitted circulation pockets and furniture across the upper floors are approximated from schematic plans.", ["plan_C_level2.jpg", "plan_E_level4.jpg", "plan_F_level5.jpg"], ["floor_2.jpg", "floor_4.jpg", "floor_5.jpg"]),
    ]),
    "signature_spaces": assess(2.0, "The crane now reads on both sides of the open Lambertus high bay. The north commons, blue alcove, furniture and teaching-lab racks are represented.", [
        (.15, "The high-bay ceiling reads as broad smooth panels between rails; the photo shows exposed ribbed steel deck and denser, more varied transverse services.", ["ennead_int0028.jpg", "purdue_ie_lightsout.jpg"], ["high_bay_cross.jpg"]),
        (.10, "The alcove duct and light frames are present but the dark returns and glass reflections read heavier than the photo and the photograph's thin profiles.", ["bsa_n292.jpg"], ["east_alcove.jpg"]),
        (.08, "Instrument shelves reproduce the lab concept, but faceted furniture and simple service drops omit equipment and individual cabling visible in the room photograph.", ["ennead_dsc6339.jpg"], ["teaching_lab.jpg"]),
    ]),
    "materials_ceilings_and_lighting": assess(2.0, "The revised light walls, blue alcove, graphite lab floor and maple-toned commons can be identified. Fixture forms and instrument shelves now have greater variety.", [
        (.43, "The bay, commons, alcove and teaching lab all render markedly darker than the photos under daytime sun and sky. The reopened collection has no light objects; saved emissive fixtures appear white but produce little local illumination. The alcove bright window appears near-black from inside.", ["ennead_int0028.jpg", "bsa_n292.jpg", "ennead_dsc6339.jpg"], ["high_bay_length.jpg", "north_commons.jpg", "east_alcove.jpg", "teaching_lab.jpg"]),
        (.15, "Floor and furniture finishes remain simplified. Linear lab fixture placement reads as short luminous segments compared with the photo's continuous aligned strips.", ["ennead_dsc6339.jpg", "bsa_n292.jpg"], ["teaching_lab.jpg", "east_alcove.jpg"]),
    ]),
}

def total(criteria):
    assert math.isclose(math.fsum(c["max"] for c in criteria.values()), 10)
    return round(math.fsum(c["awarded"] for c in criteria.values()), 2)

exterior_score, interior_score = total(exterior), total(interior)
bounds = [[round(v, 3) for v in point] for point in probe["bounds"]]
expected_bounds = [[-4.371, -34.197, 0.0], [24.650, 35.736, 22.800]]
assert bounds == expected_bounds
gates = {
    "identity": {"result": "pass", "evidence": "FID 433 outline, Lambertus north–south bar and west name; separated from Dudley FID 432."},
    "reference_coverage": {"result": "fail", "evidence": "The north and east elevation photograph gaps remain. Plans, ortho and one interior-to-exterior east alcove provide partial coverage."},
    "no_unresolved_material_discrepancy": {"result": "fail", "evidence": "Interior daylight/fixture balance materially mismatches photographs and exterior daylight curtain walls still show many bright fixtures."},
    "reopen": {"result": "pass", "evidence": "Fresh open in Blender 5.3.0, exact SHA verified against both render metadata files."},
    "collection": {"result": "pass", "evidence": "Asset_lambertus_hall with AssetRoot identity transform and 526 collection objects."},
    "portability": {"result": "pass", "evidence": "No linked libraries or external images."},
    "no_footprint_regression": {"result": "pass", "evidence": f"Local geometry bounds {bounds} match r03 within its published precision. GIS outline and canopy offset agree in the top render."},
}
for sample in probe["west_recess_slab_checks"]:
    assert (sample["hit"] is not None) == (sample["xyz"][0] == -1.8)
assert not probe["catwalk_objects"]

out = {
    "building_id": "lambertus_hall", "revision": "r04", "asset_path": "modular/buildings/lambertus_hall.blend",
    "asset_sha256": sha, "reviewer": "independent visual reviewer", "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "review_type": "independent_visual", "review_mode": "exterior_and_interior",
    "score": exterior_score, "exterior_score": exterior_score, "interior_score": interior_score, "max_score": 10,
    "criteria": exterior, "evidence": [source_dir + f"{name}.jpg" for name in ("zoom_ded_west", "crop_e0007_brick", "indiana_ortho_2023_lmbs", "ennead_int0028", "bsa_n292", "ennead_dsc6339")],
    "reviewed_views": [official_dir + f"{v}.jpg" for v in meta["views"]] + [revision_dir + p.name for p in sorted(review_dir.glob("*.jpg"))],
    "findings": [
        {"facade_or_feature": "High bay, north commons, east alcove and L4 lab", "required_correction": "Add effective fixture and daylight illumination and independently re-render under day conditions. Keep the curtain wall darker and more reflective on the exterior."},
        {"facade_or_feature": "North commons passage", "required_correction": "Verify and represent the approach slope and short end steps against the plan and photo."},
        {"facade_or_feature": "North/east facades", "required_correction": "Obtain current exterior photos sufficient to verify entry and individual glazing details."},
    ],
    "uncertainties": ["North and east glazing schedules have partial photographic coverage.", "Photographic exposures vary. Exact surface reflectance is uncertain.", "Some upper floor details are schematic and below-grade spaces are outside this review."],
    "gates": gates, "acceptance_threshold": 10.0, "threshold_approval": None,
    "accepted": exterior_score == 10 and all(gate["result"] == "pass" for gate in gates.values()),
    "interior": {"score": interior_score, "max_score": 10, "criteria": interior, "scope_exclusions": ["Dudley Hall", "Below grade basement"], "accepted": interior_score == 10},
    "valid": True,
}
out["overall_accepted"] = out["accepted"] and out["interior"]["accepted"]
(review_dir / "result.json").write_text(json.dumps(out, indent=2) + "\n")
print(f"Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted {out['overall_accepted']}")
