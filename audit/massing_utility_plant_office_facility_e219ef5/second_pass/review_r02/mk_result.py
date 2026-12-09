import json, datetime
R="audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r02"
rep=json.load(open("inspection_report.json"))
def F(i,sev,cat,loc,summ,ev,fix): return dict(id=i,severity=sev,category=cat,location=loc,summary=summ,evidence=[f"{R}/renders/{e}" for e in ev],fix=fix)
crit=dict(
 exterior_windows_openings=2.6, exterior_signature_architecture=2.1, exterior_proportions_roof_silhouette=1.7,
 exterior_materials_trim_depth=1.3, exterior_whole_building_consistency=0.9,
 interior_enclosure_trim=8.0, interior_circulation_stairs=8.2, interior_kitchen_bath_fixtures=7.4,
 interior_furniture_props_artwork=7.0, interior_materials_lighting=7.8, interior_technical_hygiene=8.8)
ext=round(sum(v for k,v in crit.items() if k.startswith("exterior")),2)
ints=[v for k,v in crit.items() if k.startswith("interior")]
intr=round(sum(ints)/len(ints),2)
overall=round((ext+intr)/2,2)
print(ext,intr,overall)
d=dict(
 asset_id="massing_utility_plant_office_facility_e219ef5", rank=184,
 building_name="Utility Plant Office Facility (UPOF)", address="419 S Grant St, West Lafayette, IN 47906",
 review_id="review_r02", reviewed_revision="revision_r02", reviewer="verifier-1",
 reviewed_at=datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"+00:00",
 asset_path="modular/buildings/massing_utility_plant_office_facility_e219ef5.blend",
 asset_sha256=rep["blend_sha256"], max_score=10, acceptance_threshold=9.9, threshold_approval=None,
 accepted=False,
 verdict="NOT ACCEPTED (below 9.9) - all r01 critical/major geometry and furniture-collision defects are resolved and technical gates pass; remaining deductions are generic/placeholder furniture and art, a mirrored wall-display texture, plain facade detail, and absence of ground-level photo references.",
 overall_score=overall, exterior_score=ext, interior_score=intr, criterion_scores=crit,
 r01_findings_status={
  "EXT-CRIT-01_west_downspouts":"resolved (x12: downspouts on piers, clear of windows, grounded with elbows)",
  "EXT-CRIT-04_sign_canopy_lights":"resolved (x10/x19: letters inside backing panel, tie-rods clear, 0 out-of-bounds lights)",
  "EXT-MAJ-01_cladding_ribs":"resolved (x16/x03: continuous ribs, only interrupted at openings)",
  "EXT-MAJ-02_rtu_curbs_louvers":"resolved (x13: RTUs on curbs, louvers/fan rings/access panels); tiny shadow notch at one curb, cosmetic",
  "EXT-MAJ-03_ada_terrace_ramp":"mostly resolved (x11: guard rails and landings present; curb/edge-protection returns not exhaustively verifiable)",
  "INT-CRIT-02_vestibule_exposed_wall":"resolved (i02/i29: interior-finished wall, trim frame)",
  "INT-CRIT-03_scada_door_bookcase":"resolved (i21/i22: bookcase beside the door, doorway clear)",
  "INT-MAJ-04_exec_desks_chairs":"resolved/improved (i19/i20 orientation plausible)",
  "INT-MAJ-05_plotter_flat_file":"resolved (i23: flat-file drawers accessible, one drawer open)",
  "INT-MAJ-06_placeholder_fixtures":"partially resolved (restrooms tile/stalls/sinks, breakroom appliances, server/mech present; chairs, sofas and urinals remain blocky)",
  "TECH-MAJ-07_sat_overlaps":"resolved (0 same-facing coplanar overlaps at 4 mm and 6 mm; 128,446 tris)",
  "INT-MIN-01_low_res_textures":"mostly resolved (10 packed images, 0 flat materials; wall art still clipart-like)"},
 technical_gates=dict(
  sha256_match=rep["sha256_match"], scene_ok=rep["scene_ok"], collection_ok=rep["collection_ok"],
  root_empty_ok=rep["root_empty_ok"], unparented=len(rep["unparented_objects"]), cameras=rep["cameras"],
  font_objects=rep["font_objects"], unpacked_images=len(rep["unpacked_images"]), packed_images=len(rep["packed_images"]) if isinstance(rep["packed_images"],list) else rep["packed_images"],
  light_count=rep["light_count"], bad_visible_lights=rep["bad_visible_lights"], out_of_bounds_lights=rep["out_of_bounds_lights"],
  sat_overlaps=rep["sat_overlaps"], interior_protrusions=rep["interior_protrusions_count"],
  below_f1_slab=rep["interior_below_f1_slab_count"], glazing_panes_checked=rep["ext_glazing_panes_checked"],
  glazing_blocked_lt45cm=rep["blocked_exterior_glazing_count"], exposed_exterior_materials_indoors=rep["exposed_exterior_materials_indoors_count"],
  bounds_world_m=rep["bounds_world_m"], bounds_delta_vs_manifest_m=rep["bounds_delta_m"], pbr_summary=rep["pbr_summary"]),
 reviewed_views=["x01-x22 exterior (4 elevations, 4 hero obliques, aerial, sign, ADA ramp, west downspouts, RTU, eaves, doors, canopy, east pavilion)",
  "i01-i29 interior (vestibule, reception, Room 102, restrooms, breakroom, bullpen, offices, stair, F2 SCADA, plan archive, mech/server, studio, corridors)",
  "c1-c3 F2 plan/iso cutaways (roof + F2 ceiling hidden)"],
 findings=[
  F("F01","moderate","interior_props","Vestibule wall display (i02, i01)",
    "The 'ELECTRICAL DISTRIBUTION 12.47 kV' one-line wall display texture is mirrored (reads right-to-left) when viewed from the room; inverted UV/plane facing.",["i02_vestibule_nw_corner.png","i01_vestibule_directory.png"],
    "Flip the U coordinate (or rotate the plane 180 deg about Z) on the vestibule display so text reads left-to-right; re-check every other screen/sign for mirrored text."),
  F("F02","moderate","interior_props","Lounge, task and conference chairs, urinals (i02, i06, i04, i11)",
    "Lounge chairs are plain cube-with-back blocks, task/conference chairs are slab-back shapes without arms/base detail, urinals are crude open boxes.",["i02_vestibule_nw_corner.png","i06_mens_urinal_stall.png","i11_f1_bullpen.png"],
    "Model chairs with seat cushion, tapered back, arms and 5-star base; give urinals a bowl shape, flush valve and privacy dividers."),
  F("F03","minor","interior_artwork","Corridors/offices (i26, i13)",
    "Wall art is clipart-like (repeated house/landscape picture) and bookshelf books are uniform colour blocks.",["i26_f2_corridor.png","i21_f2_scada.png"],
    "Use varied textured prints/utility-plant photos and vary book heights/colours."),
  F("F04","minor","interior_materials","Whole interior",
    "Walls, floors and ceilings are largely uniform white/grey; little per-room finish variation (accent walls, carpet vs tile zones, wall base variety).",["i14_f1_corridor_s_n.png","i11_f1_bullpen.png"],
    "Add per-room finish variation (carpet tile in offices, accent paint, resilient flooring in corridors)."),
  F("F05","minor","glazing_clearance","East pavilion window u~19.9 v~6.9",
    "My glazing audit flags 2 east-pavilion panes with the Int_Plant_Leaf of UPOF_Furniture_F1 0.41 m behind the glass (builder reported 0); not a hard block but leaves touch the sill zone.",["i29_vestibule_door_back.png"],
    "Move plants 0.15+ m inboard or confirm the leaf does not intersect the glass plane."),
  F("F06","minor","interior_materials","Breakroom (u~3.9, v~10.6, z~1.8)",
    "One light ray hits Ext_Limestone_Plinth on UPOF_Furniture_F1 indoors; likely a countertop/furniture reusing the exterior limestone material. Not visibly objectionable in i10.",["i10_breakroom_wide.png"],
    "Assign an interior countertop material to that piece."),
  F("F07","minor","exterior_detail","East/south/west facades",
    "Facade is clean but simple: panel-rib cladding and window frames are uniform; no visible reveal/shadow-gap details, vents or conduit/utility penetrations expected on a utility office; small shadow notch near one RTU curb (x13).",["x13_roof_rtu_close.png","x03_north_elev.png"],
    "Add reveal/trim detail, a few wall louvers/conduits as seen in reference photos once available."),
  F("F08","moderate","reference_evidence","Whole building",
    "sources/ contains only Esri aerials, OSM and GIS data; no ground-level photos. Window rhythm, cladding colour, sign wording and interior cannot be photo-verified.",[],
    "Add dated street-view/ground photo crops and an annotated comparison sheet to sources/.")],
 uncertainties=["No ground-level photo references: facade/window detail beyond aerial massing, roof colour and pavilion/terrace layout is unverified.",
  "Interior layout is scored for plausibility/completeness only; no real interior documentation.",
  "ADA ramp edge-protection curbs/returns not exhaustively verified at close range.",
  "Several probe cameras for stalls/stair landings were inside partitions (i05, i09, i16, i18, i24); substitute views used."],
 inspection_report=f"{R}/inspection_report.json", independent_probe_renders_dir=f"{R}/renders")
json.dump(d,open("result.json","w"),indent=2)
