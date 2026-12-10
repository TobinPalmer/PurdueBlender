"""Independent Second-Pass Evaluator for R138 Ray W. Herrick Laboratories (review_r01)."""
import datetime
import json
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "ray_w_herrick_laboratories"
REV_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r01"
REVIEW_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "review_r01"
REPORT_PATH = REVIEW_DIR / "inspection_report.json"
RESULT_PATH = REVIEW_DIR / "result.json"

report = json.loads(REPORT_PATH.read_text())

c = report["contract"]
m = report["materials"]
sat4 = report["sat_coplanar_audit"]["4mm"]
sat6 = report["sat_coplanar_audit"]["6mm"]
cs = report["closed_shells_audit"]
fl18 = report["floating_audit"]["18mm_ground_12cm"]
fl25 = report["floating_audit"]["25mm_ground_12cm"]
uv = report["uv_mirror_audit"]
ex_col = report["forensic_exhaust_led_collisions"]

gates = {
    "sha256_verified": report["asset_sha256"] == "d82819876b36be80016bff7c1890cbc7113bcff6965f162f20d46b43ef751fb3",
    "scene_and_collection_contract": bool(c["sole_collection_ok"] and c["root_ok"]),
    "zero_stray_unparented_cameras_fonts_libs_massing": (
        len(c["stray_objects"]) == 0
        and len(c["unparented_objects"]) == 0
        and len(c["camera_objects"]) == 0
        and len(c["font_objects"]) == 0
        and len(c["curve_objects"]) == 0
        and len(c["font_datablocks"]) == 0
        and len(c["external_libraries"]) == 0
        and len(c["massing_datablocks"]) == 0
    ),
    "zero_visible_camera_lights": len(c["visible_camera_lights"]) == 0,
    "portable_packed_textures": len(c["unpacked_images"]) == 0 and len(c["bad_packed_image_paths"]) == 0,
    "zero_flat_2node_shaders": m["flat_2node_count"] == 0,
    "zero_brick_tex_object_coords": len(m["brick_tex_object_coord_materials"]) == 0,
    "zero_wave_wood_shaders": len(m["wave_wood_materials"]) == 0,
    "strict_sat_4mm_zero": (
        sat4["diff_mat_same_normal"] == 0
        and sat4["cross_obj_same_mat_same_normal"] == 0
        and sat4["same_obj_same_mat_same_normal"] == 0
    ),
    "strict_sat_6mm_zero": (
        sat6["diff_mat_same_normal"] == 0
        and sat6["cross_obj_same_mat_same_normal"] == 0
        and sat6["same_obj_same_mat_same_normal"] == 0
    ),
    "zero_inverted_closed_shells": cs["inverted_count"] == 0,
    "zero_floating_18mm": fl18["floating_count"] == 0,
    "zero_floating_25mm": fl25["floating_count"] == 0,
    "zero_mirrored_uvs": uv["mirrored_uv_face_count"] == 0,
    "zero_exhaust_led_collisions": len(ex_col) == 0,
}

exterior_criteria = {
    "massing_footprint_and_roof_fidelity": {
        "score": 1.8,
        "max": 2.0,
        "notes": (
            "Strong fidelity to Purdue GIS FID 878 footprint (46.32 x 78.06 x 16.67 m), 2018 LiDAR stepped tiers, "
            "and 2023 ortho S01 rooftop layout (twin 8-fan chillers, 4 white exhaust flues, central 4x2 skylight, zero "
            "fictional PV). -0.2 for the awkward stepped fascia/box junction at X=+4.7 m between the 3F Double-Skin "
            "canopy and Bay 4 Solar Louver Trellis (r01_probe_ext_02 vs S04/S10A)."
        ),
    },
    "facade_fenestration_and_openings": {
        "score": 1.6,
        "max": 2.0,
        "notes": (
            "Excellent symmetrical East/West 8x6 High-Bay bi-fold curtainwalls, 4 North translucent Kalwall portals, "
            "South 3-bay brick portal, SE wraparound ribbon window, and 3F Double-Skin facade. -0.4 for mirrored "
            "North-South door order on NW Loading Portal E71-E75 (narrow exit door placed North and wide overhead door "
            "placed South, opposite to July 2014 photo S08B and plan S12; r01_probe_ext_01)."
        ),
    },
    "materials_color_and_surface_craft": {
        "score": 1.9,
        "max": 2.0,
        "notes": (
            "Crisp horizontal running-bond red-brown brick (0 Object-coord ShaderNodeTexBrick), 8-course slate-charcoal "
            "flat-lock SE zinc cube, horizontal corrugated penthouse metal, smooth silver Alucobond, milky translucent "
            "Kalwall, 4/4 portable packed RGBA textures, 0 flat 2-node shaders. -0.1 for featureless flat slab on NW "
            "overhead roll-up door."
        ),
    },
    "architectural_detail_signage_and_site_context": {
        "score": 1.9,
        "max": 2.0,
        "notes": (
            "Crisp antialiased brushed-silver dedication plaque on South brick pier, tie-rod canopy, 2 L-head bollards, "
            "+12.2 m tall brick blade pier, and detailed rooftop chiller fans/flues. -0.1 for lobby waiting chairs "
            "visibly pressing right against the paired South Main Entry glass doors (r01_probe_ext_03)."
        ),
    },
    "geometry_cleanliness_and_contract": {
        "score": 1.2,
        "max": 2.0,
        "notes": (
            "Clean top-level collection Asset_ray_w_herrick_laboratories with semantic subcollections, AssetRoot at "
            "identity, 0 massing/font/camera datablocks, 0 inverted shells, 0 mirrored UVs. -0.8 for failing strict "
            "BVH SAT 4 mm & 6 mm gate (686 total coplanar same-facing overlaps, including huge exterior overlaps of "
            "7.90 m^2 & 3.71 m^2 on HLAB_Ext_Foundation_Plinth, 0.19 m^2 on HLAB_Ext_Roof_Decks, and 0.09 m^2 on "
            "HLAB_Ext_Silver_Alucobond)."
        ),
    },
}

interior_criteria = {
    "architectural_layout_and_circulation": {
        "score": 1.3,
        "max": 2.0,
        "notes": (
            "Strong 3-story spatial program faithful to S12, open High-Bay double-height sightline (S09B), open Atrium "
            "feature stair headroom (0/123 blocked treads), S10C 2F Collaboration Lounge, and 3F Living Labs. -0.7 for "
            "waiting chairs/table blocking immediately inside paired main entrance doors (r01_probe_ext_03), pitch-black "
            "unlit 1F E-W Loading Corridor, West Core/Elevator Corridor & 2F North Mezzanine (24/25 cutaways), and "
            "missing interior connecting doorways into key rooms (Engine Cells, PBE rooms, 3F East conference rooms)."
        ),
    },
    "furnishings_fixtures_and_equipment": {
        "score": 1.2,
        "max": 2.0,
        "notes": (
            "Good High-Bay yellow bridge crane & spiral duct, 2F Lounge wood-slat ceiling & beveled chairs, carved hollow "
            "restroom vanity sinks, and 3F radiant chilled beams. -0.8 for fake DAQ waveform monitors pasted as "
            "'observation windows' onto Psychrometric Chambers (17), primitive blocky engine/dyno on unslotted bedplate "
            "(16), plain task chair + DAQ TV as PBE driving simulator + missing control desk chairs (18), flat-black-"
            "rectangle AHU boxes (23), unarticulated box restroom stalls missing P-traps/dispensers (19), and identical "
            "sine-wave graphic repeated on every monitor across all 3 floors."
        ),
    },
    "materials_lighting_trim_and_signage": {
        "score": 1.3,
        "max": 2.0,
        "notes": (
            "Crisp antialiased signage & thermal-loop whiteboards, authentic S10C wood-slat acoustic ceiling & Purdue "
            "Gold accent wall, 0 camera-visible lights. -0.7 for raw exterior red brick & exterior Alucobond exposed "
            "inside finished interior rooms (2F PBE Semi-Anechoic Chamber r01_probe_int_03, 1F PBE Control & Simulator "
            "18, 2F South Offices 20, North Engine Test Cells r01_probe_int_02, Thermal Lab 15), daylight leaks in the "
            "windowless 2F Anechoic Chamber (r01_probe_int_03), raw grey L2 slab stripe across the Atrium Purdue Gold "
            "wall (r01_probe_int_01), and missing L1 Atrium ceiling fixtures."
        ),
    },
    "zero_clipping_floating_and_errors": {
        "score": 1.1,
        "max": 2.0,
        "notes": (
            "0/5,312 inverted closed shells and 0/1,044 mirrored image UVs. -0.9 for 4/4 Engine Test Cell exhaust stacks "
            "piercing straight through glowing ceiling linear LED troffers (r01_probe_int_02), 4 detached floating East "
            "Fire Stairwell treads (>25 mm gap in HLAB_Int_Stairs_Elevators), and hundreds of interior BVH SAT coplanar "
            "overlaps (up to 4.66 m^2 on HLAB_Int_Floor_Slabs, 0.08 m^2 on HLAB_Int_Walls_Partitions, 0.08 m^2 on "
            "HLAB_Int_Penthouse_MEP, plus furniture/floor overlaps)."
        ),
    },
    "cutaway_and_room_by_room_polish": {
        "score": 1.7,
        "max": 2.0,
        "notes": (
            "Clean uncropped 3-level orthographic cutaways (24-26) and standout High-Bay (15), 2F Collaboration Lounge "
            "(20), and 3F Living Labs (22) views. -0.3 for pitch-black corridors/mezzanine and unfinished acoustic, "
            "psychrometric, and penthouse equipment rooms."
        ),
    },
}

findings = [
    {
        "id": "R01-F01",
        "severity": "critical",
        "scope": "exterior+interior",
        "title": "686 strict BVH SAT coplanar overlaps (4 mm & 6 mm) and 4 floating East Fire Stairwell treads (>25 mm)",
        "location": (
            "HLAB_Ext_Foundation_Plinth, HLAB_Int_Floor_Slabs, HLAB_Ext_Roof_Decks, HLAB_Ext_Silver_Alucobond, "
            "HLAB_Int_Walls_Partitions, HLAB_Int_Penthouse_MEP, HLAB_Int_Ceilings_Baffles, HLAB_Int_L3_LivingLabs, "
            "HLAB_Int_L2_Furnishings, HLAB_Int_Restrooms, HLAB_Int_Stairs_Elevators (East Fire Stairwell @ "
            "(16.47,-11.38,2.13), (14.23,-13.18,4.33), (16.47,-11.38,6.83), (14.23,-13.18,9.37))"
        ),
        "required_fix": (
            "Eliminate all 686 strict same-facing coplanar overlaps (>=0.1 cm^2 at 4 mm & 6 mm, including 7.90 m^2 "
            "plinth and 4.66 m^2 floor-slab overlaps, wall/MEP overlaps, and furniture-leg/seat interfaces) so strict "
            "3-category BVH SAT hits literal 0/0/0 at BOTH 4 mm and 6 mm. Connect the 4 floating East Fire Stairwell "
            "treads cleanly to their stringers/landings so symmetric BFS floating at 18 mm & 25 mm hits literal 0."
        ),
    },
    {
        "id": "R01-F02",
        "severity": "high",
        "scope": "exterior",
        "title": "Mirrored NW Loading Portal (E71-E75 vs S08B), flat roll-up door slab, and 3F Trellis-to-Double-Skin junction step",
        "location": (
            "West facade NW Loading Portal (X=-15.8, Y=+25.2..+29.5, r01_probe_ext_01) and 3F South Double-Skin/Trellis "
            "transition (X=+4.7, Y=-31.2, Z=+15.0..+16.67, r01_probe_ext_02)"
        ),
        "required_fix": (
            "Match S08B and plan S12 on NW Loading Portal E71-E75: place the wide 2.86 m overhead roll-up door + 2 wide "
            "transom lites on the NORTH side and the 1.41 m glazed exit swing door + 2 stacked transom lites on the SOUTH "
            "side, and articulate the roll-up door with horizontal sectional panels/stiles. Align the 3F Double-Skin canopy "
            "fascia cleanly into the Bay 4 Solar Louver Trellis without a protruding step box (per S04/S10A) and verify "
            "the 2F Bay 4 terrace 2-rail galvanized pipe guardrail."
        ),
    },
    {
        "id": "R01-F03",
        "severity": "critical",
        "scope": "interior",
        "title": "4/4 Engine Test Cell exhaust stacks pierce ceiling LED fixtures + raw exterior brick & daylight leaks inside finished rooms",
        "location": (
            "1F North Engine Test Cells (X=-11.55,-3.55,+4.35,+12.80, Y=35.0, Z=4.15..4.30, r01_probe_int_02); "
            "2F PBE Semi-Anechoic Chamber (r01_probe_int_03); 1F PBE Control/Simulator (18); 2F South Offices (20); "
            "1F Thermal Lab (15)"
        ),
        "required_fix": (
            "Offset or split ceiling linear LED fixtures in all 4 North Engine Test Cells so zero exhaust stacks intersect "
            "light fixtures (0/4 collisions). Line interior faces of exterior brick/Alucobond walls inside all finished "
            "interior rooms (CMU jambs right up to North Kalwall per S11A; drywall/acoustic lining inside 1F PBE, 2F PBE "
            "Anechoic Chamber, 2F South Offices, and Thermal Lab). In 2F PBE Semi-Anechoic Chamber, seal the ceiling-edge "
            "and door-bottom daylight leaks completely, extend the dark acoustic ceiling across the full room, line all "
            "four walls with triangular/beveled acoustic wedge panels, and add an acoustic measurement rack."
        ),
    },
    {
        "id": "R01-F04",
        "severity": "high",
        "scope": "interior",
        "title": "Main Entry threshold obstructed by lobby chairs, dark unlit corridors/2F mezzanine, missing room doors, and Atrium slab stripe",
        "location": (
            "1F South Main Entry Atrium (HLAB1, X=+6..+9, Y=-31..-24, r01_probe_ext_03, r01_probe_int_01); "
            "1F E-W Loading Corridor (Y=+25..+29.5); 1F/2F West Core & Elevator Corridor; 2F North Mezzanine (24/25)"
        ),
        "required_fix": (
            "Relocate the 1F Atrium waiting chairs & coffee table cleanly out of the paired main entrance door swing zone, "
            "add recessed ceiling downlights/linear fixtures to the L1 Atrium soffit, and finish/paint the raw grey L2 "
            "slab edge slicing across the double-height Purdue Gold feature wall. Add physical ceiling fixtures + "
            "invisible AREA lighting to the pitch-black 1F E-W Loading Corridor, West Core/Elevator Corridor, and 2F "
            "North Mezzanine, and ensure doorway openings connect Engine Cells, Thermal Lab, PBE rooms, and 3F East "
            "conference rooms."
        ),
    },
    {
        "id": "R01-F05",
        "severity": "moderate",
        "scope": "interior",
        "title": "Lab equipment, psychrometric chamber windows, PBE simulator, penthouse AHUs, restroom stalls & screen variety need architectural polish",
        "location": (
            "1F Thermal Psychrometric Chambers (17); 1F Engine Test Cells (16); 1F PBE Control/Simulator (18); "
            "3F Mechanical Penthouse AHUs (23); 1F/2F Restrooms (19); 3F Living Labs desks (22)"
        ),
        "required_fix": (
            "Replace giant DAQ waveform monitors pasted onto the stainless Psychrometric Chambers with real recessed "
            "transparent glass observation portholes + insulated walk-in doors, valves/gauges & overhead ducts. Add "
            "cast-iron T-slot bedplate grooves (S11A) and articulated engine manifold/valve cover/dyno coupling in Engine "
            "Cells. Upgrade 1F PBE Simulator with a sculpted bucket seat, steering rig & curved panoramic display plus "
            "Control Room task chairs & console hardware. Replace flat black rectangles on the 3F Penthouse AHUs with "
            "recessed louvered intake grilles, bolted access hatches, gauges & ductwork risers. Articulate restroom "
            "stalls with pilasters/doors/latches, under-sink P-traps & soap/towel dispensers, and add keyboards/mice "
            "plus 2-3 varied packed screen graphics so not every monitor shows the identical sine-wave image."
        ),
    },
]

exterior_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)
accepted = bool(all(gates.values()) and exterior_score == 10.0 and interior_score == 10.0)

reviewed_views = sorted(
    [f"revision_r01/{p.name}" for p in REV_DIR.glob("*.png")]
    + [f"review_r01/renders/{p.name}" for p in (REVIEW_DIR / "renders").glob("*.png")]
)

result = {
    "building_id": BUILDING_ID,
    "building_name": "Ray W. Herrick Laboratories (HLAB)",
    "revision": "r01",
    "asset_path": f"modular/buildings/{BUILDING_ID}.blend",
    "asset_sha256": report["asset_sha256"],
    "reviewer": "verifier-3 (Independent Gemini Reviewer)",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10.0,
    "criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "primary_sources_reviewed": 14,
        "revision_r01_renders_reviewed": 26,
        "independent_verification_probes_rendered": 6,
        "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r01/inspection_report.json",
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [
        "G01: No post-2013 frontal ground-level photo of the restricted North service apron; Engine Test Cell Kalwall portals verified jointly by S01, S02, S11A/B, and S12.",
        "G02: Fine sub-line wording on the brushed-silver East pier plaque (E05) is unreadable in S04/S07D; position and scale are verified.",
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "score": overall_score,
    "accepted": accepted,
    "gates_failed": [k for k, v in gates.items() if not v],
    "findings_count": len(findings),
    "reviewed_views_count": len(reviewed_views),
}, indent=2))
