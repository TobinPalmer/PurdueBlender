import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03"
GI = json.loads((REV_DIR / "geometry_inspection.json").read_text())

exterior_criteria = {
    "windows_and_openings": {
        "score": 2.55,
        "max": 3.0,
        "notes": (
            "Strong 5-bay SW limestone portal with 5 glazed double doors & 6 sconces, 4 upper brick-framed windows, "
            "NE gabled entrance pavilion with 3-story glazed stairwell & oculus, and consistent wing fenestration. "
            "Deductions (-0.45): 35 blocked exterior glazing panes (ground-level entry doors at NW/NE/SW/SE entries & curved glass courtyard panes backed 0.00-0.126 m by opaque plinth/wall geometry, visibly cutting across the NE entrance base in ext_match_CE_back_ne_gable.png); "
            "curved glass courtyard corner has a thin white vertical fin protruding above the Green Roof parapet + a black corner gap in the front-left brick parapet coping (ext_green_roof_courtyard.png)."
        ),
    },
    "signature_architecture": {
        "score": 2.15,
        "max": 2.5,
        "notes": (
            "Faithful SW 5-bay limestone portal, raised 3D white Hampton Hall lettering, entry steps/handrails/bollards, octagonal terracotta cupola, and NE gabled pavilion. "
            "Deductions (-0.35): The 5 scalloped limestone medallion spandrel panels read as cold bluish-gray flat metal squares with plain rectangular boxes instead of warm cream Indiana limestone with scalloped vertical borders & carved relief crests (ext_match_H2_portal_closeup.png vs purdue_hamp_2024.jpg); "
            "Banks Green Roof sedum beds are flat olive slabs dotted with identical concentric button discs instead of varied sedum/grass tufts, and the accessible rooftop deck lacks a perimeter safety guardrail (ext_green_roof_courtyard.png)."
        ),
    },
    "proportions_wings_roof_silhouette": {
        "score": 1.75,
        "max": 2.0,
        "notes": (
            "Exact 36-vertex GIS FID 272 multi-wing footprint preserved in identity campus world frame (103.90x110.64x20.65 m), stepped wing heights, cupola, and central dark EPDM roof w/ L-shaped penthouse & stacks. "
            "Deduction (-0.25): SW portal roof deck cuts a giant smooth blank light-gray square through the terracotta mansard roof instead of continuing the mansard/parapet rhythm per indianamap_current_ortho.png, "
            "and SE L-wing mechanical ductwork is 3 straight parallel bars rather than the continuous L-shaped duct run turning the SE corner."
        ),
    },
    "material_color_trim_depth": {
        "score": 1.15,
        "max": 1.5,
        "notes": (
            "Crisp variegated clinker brick on SW portal & NE gable. "
            "Deductions (-0.35): Inner courtyard walls, NW wing return, and parts of NW facade render smooth/smeared flat brown brick due to non-triplanar/axis-dependent brick UV projection (ext_green_roof_courtyard.png, ext_nw_wing_oblique.png, ext_match_CE_back_ne_gable.png); "
            "terracotta mansard roof slopes look smooth glossy pale pink-salmon on NW/SE exteriors lacking uniform standing-seam ribbing and rich terracotta depth across all 4 slope orientations."
        ),
    },
    "whole_building_consistency": {
        "score": 0.75,
        "max": 1.0,
        "notes": (
            "Deduction (-0.25): 132 true 2D in-plane different-material coplanar overlaps (including 17 brick/concrete, 12 brick/limestone, 5 brick/roof_dark, 4 brick/roof_gray, 4 limestone/terrazzo, 3 concrete/limestone, 3 limestone/roof_gray, 2 bronze/paver), "
            "35 blocked glazing hits, and green roof parapet corner hole/fin."
        ),
    },
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.15,
        "max": 3.0,
        "notes": (
            "All 4 walkable levels (Ground, F1, F2, F3) with Wood Commons double-height atrium, Teaching Labs 1-3, Swanlund Lounge, HAMP 1144 & 1252, HAMP 3144 ITaP lab, Green Roof Lounge, and 4 stairwells. "
            "Deductions (-0.85): Severe dark/unlit cavern zones & pitch-black corridors across all 4 floor cutaways (cutaway_ground.png SE SW rooms; cutaway_f1.png huge central wing & SE corridor pitch black; cutaway_f2.png mid-left & SE corridor; cutaway_f3.png huge central cavern, SE corridor & dark SW room); "
            "NE glazed stairwell upper flight juts floating into mid-air with clipped rail & floating low light strip (int_ne_glazed_stairwell.png); "
            "Wood Commons F1 right-hand mezzanine edge completely lacks a safety guardrail above the atrium drop-off (int_wood_commons_stair.png)."
        ),
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 1.75,
        "max": 2.5,
        "notes": (
            "Wood Commons coffered oak beams & grand stair, Swanlund glazed corridor partition, and tiled restrooms present. "
            "Deductions (-0.75): Flat featureless drywall ceilings across every classroom, lab, and lounge (missing 2x2/2x4 ACT ceiling grids, HVAC supply diffusers, dark rubber baseboards & glowing green EXIT signs vs MSKTD Pages 2-3); "
            "unframed plain tan rectangle doors lacking vision lites, panic hardware & kickplates (plus oversized ~2.4 m single tan door slab in Lab 1); "
            "High-Bay Crane Lab 3 shows raw exterior red brick poking inside corners, flat smooth gray rectangle instead of ribbed roll-up door + overhead drum header, and exposed interior office windows on left wall (int_highbay_crane_lab3.png vs MSKTD Page 4)."
        ),
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 1.15,
        "max": 2.0,
        "notes": (
            "Recognizable spatial concepts & crisp packed signage plaques. "
            "Deductions (-0.85): Rigid 90-degree flat-plank chairs & blocky furniture across every room (Wood Commons, Lab 1, HAMP 1144 burgundy L-blocks, HAMP 3144 ITaP lab w/ 60 blank white monitor slabs & slab keyboards); "
            "Conner Structural Lab 2 has toy-like chunky gray arches w/ giant blue cylinders instead of MSKTD Page 3's 4 sleek dark-steel grated testing tables with bolted gray H-frame portals, truss specimens, background seminar tables & wide ribbed roll-up garage door; "
            "High-Bay Crane Lab 3 yellow bridge crane is a solid yellow box w/ hanging yellow cube (no hoist/cables/hook/rail tracks) and plain 1-stick disc stools instead of contoured white bar-height task stools w/ footrings & 5-star caster bases (MSKTD Page 4); "
            "Swanlund & Green Roof Lounges have coarse 10-sided faceted green barrel chairs in sparse empty halls (int_greenroof_lounge_f2.png has only 3 chairs & 1 bare table); Lab 1 oak cabinets lack door seams/pulls/equipment & whiteboards lack aluminum frames/marker trays."
        ),
    },
    "interior_materials_lighting_realism": {
        "score": 1.00,
        "max": 1.5,
        "notes": (
            "100% native lighting renders cleanly in the hero Ground rooms (0 visible lights). "
            "Deductions (-0.50): Large pitch-black / unlit corridors and central floor wings across Ground-F3 cutaways (missing overhead linear/troffer lighting); "
            "monotonous smooth featureless gray floors lacking crisp linear architectural carpet tile in lounges/labs/classrooms (MSKTD Pages 1-4) and epoxy/concrete detail in Crane Lab 3; "
            "smooth grainless tan oak material on Wood Commons walls/stair and Lab 1 cabinetry."
        ),
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 0.55,
        "max": 1.0,
        "notes": (
            "Deductions (-0.45): 132 true 2D in-plane different-material coplanar overlaps (52 concrete/steel load frame, 8 concrete/blue crane col, 8 teal/plaster, 4 alum/plaster, 2 concrete/oak, etc.) + 35 blocked glazing hits; "
            "missing F1 right mezzanine guardrail in Wood Commons, awkward NE stairwell landing/handrail, and dark barren upper-floor wings/corridors across cutaway_f1..f3."
        ),
    },
}

ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": False,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": True,
    "portable_dependencies": True,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": False,
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "massing_hampton_hall_of_civil_engineering_hamp_9715f0e",
    "revision": "r03",
    "asset_path": "modular/buildings/massing_hampton_hall_of_civil_engineering_hamp_9715f0e.blend",
    "asset_sha256": GI["asset_sha256"],
    "reviewer": "verifier-3",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/hampton_hall_of_civil_engineering/README.md",
        "source_index": "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/source_index.json",
        "inspected_sources": [
            "research/second_pass/buildings/hampton_hall_of_civil_engineering/sources/purdue_hamp_2024.jpg",
            "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/sources/purdue_hamp_facade_image.jpg",
            "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/ce_history_front.jpg",
            "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/ce_history_back.jpg",
            "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/indianamap_current_ortho.png",
            "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/esri_aerial_gis_overlay.png",
            "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/sources/purdue_2017_renovation_renderings.pdf",
        ],
        "geometry_inspection": "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": GI["object_count"],
        "mesh_count": GI["mesh_count"],
        "light_count": GI["light_count"],
        "visible_lights": GI["visible_lights"],
        "leaked_objects": GI["leaked_objects"],
        "true_2d_diff_mat_coplanar_total": GI["true_2d_diff_mat_coplanar_total"],
        "blocked_glazing_count": GI["blocked_glazing_count"],
    },
    "reviewed_views": [
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/ext_match_H1_sw_portal.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/ext_match_H2_portal_closeup.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/ext_match_CE_back_ne_gable.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/ext_green_roof_courtyard.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/ext_se_lwing_corner.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/ext_nw_wing_oblique.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/ext_roof_ortho.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_wood_commons_atrium.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_wood_commons_stair.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_highbay_crane_lab3.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_conner_lab2.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_lab1_seminar.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_swanlund_curved_vestibule.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_hamp1144_auditorium.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_hamp3144_itap_lab.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_greenroof_lounge_f2.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/int_ne_glazed_stairwell.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/cutaway_ground.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/cutaway_f1.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/cutaway_f2.png",
        "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r03/renders/cutaway_f3.png",
    ],
    "findings": [
        "EXT-1 [Blocked Glazing & Green Roof Parapet Defects]: Clear all 35 blocked exterior glazing panes (notably ground-level plinth/wall blocking NW/NE/SW/SE glazed entry doors at z=0.60, visible at the base of the NE gabled entrance in ext_match_CE_back_ne_gable.png, plus curved glass courtyard panes at z=1.865); trim the thin white curved vertical fin poking above the Green Roof parapet and seal the black corner hole in the front-left brick parapet coping (ext_green_roof_courtyard.png).",
        "EXT-2 [Uniform Brick & Terracotta Standing-Seam Mapping]: Fix axis-dependent brick texture mapping so crisp variegated clinker running-bond brick wraps uniformly across ALL 4 wall orientations (eliminating flat smooth brown brick on courtyard walls, NW wing return, and NW facade); add uniform crisp standing-seam ribs and richer terracotta albedo across ALL 4 mansard roof slope orientations (eliminating smooth glossy pale pink-salmon mansards in ext_nw_wing_oblique.png & ext_se_lwing_corner.png).",
        "EXT-3 [SW Portal Scalloped Limestone Spandrels & Roof Deck]: Recolor and refine the 5 SW portal spandrel panels from bluish-gray flat metal squares to warm cream Indiana limestone matching the pilasters, with scalloped/fluted vertical borders and carved relief medallions (purdue_hamp_2024.jpg); refine the SW portal roof deck & continuous L-shaped SE L-wing HVAC ductwork to match indianamap_current_ortho.png.",
        "EXT-4 [Banks Green Roof Realism & Guardrail]: Replace identical concentric button discs on the sedum beds with varied organic sedum/native-grass plant tufts + add a continuous perimeter safety guardrail around the accessible Green Roof deck (ext_green_roof_courtyard.png).",
        "EXT-5 [Zero True 2D Coplanar Overlaps]: Offset all 132 true 2D in-plane different-material coplanar face overlaps (52 concrete/steel load frame, 17 brick/concrete, 12 brick/limestone, 8 concrete/crane col, 8 teal/plaster, 5 brick/roof_dark, 4 brick/roof_gray, 4 alum/plaster, 4 limestone/terrazzo, etc.) by >=3-10 mm to hit 0.",
        "INT-1 [Eliminate Pitch-Black Corridors & Dark Upper-Floor Caverns]: Add calibrated native overhead linear/troffer lighting + furnished room programming across EVERY dark zone visible in cutaway_ground.png..cutaway_f3.png (Ground SE/SW classrooms & SE corridor; F1 huge central wing & SE corridor; F2 mid-left, SE corridor & NW offices; F3 central cavern, SE corridor & SW portal room).",
        "INT-2 [Wood Commons Guardrail & NE Stairwell Geometry]: Add a continuous glass/oak safety guardrail along the entire right-hand F1 Wood Commons mezzanine edge above the atrium drop-off (int_wood_commons_stair.png); fix the NE glazed stairwell upper flight landing/beam support, continuous steel balusters/guardrail infill, and remove the low floating light strip (int_ne_glazed_stairwell.png).",
        "INT-3 [ACT Ceiling Grids, Framed Doors, Baseboards & Lab 3 Envelope]: Add 2x2/2x4 acoustic ceiling tile grids, HVAC supply diffusers, dark rubber baseboards, and glowing green EXIT signs across classrooms, labs, corridors, and lounges (MSKTD Pages 2-3); replace plain tan rectangle doors (incl. oversized 2.4 m Lab 1 door) with properly proportioned framed oak doors w/ vertical vision lites, levers/panic bars & kickplates; in High-Bay Crane Lab 3 (int_highbay_crane_lab3.png vs MSKTD Page 4), cover exposed raw exterior brick corners with clean painted structural walls, detail the horizontal-ribbed roll-up garage door w/ overhead drum header, and close off the awkward left-wall interior office windows.",
        "INT-4 [Upgrade Blocky Furniture & Signature MSKTD Lab Fidelity]: Replace rigid 90-degree flat-plank chairs & 10-sided faceted green barrel chairs across every room with smooth sculpted ergonomic chairs/stools/armchairs; rebuild Conner Lab 2's 4 test frames as sleek dark-steel floor-grated tables topped w/ bolted gray H-frame load portals & truss specimens + background seminar tables & wide ribbed roll-up garage door (MSKTD Page 3); detail Crane Lab 3's yellow bridge crane (trolley hoist, cables, hook block, rail tracks) + white contoured high-top task stools w/ circular footrings & 5-star caster bases (MSKTD Page 4); add door seams/pulls & framed marker-tray whiteboards in Lab 1 (MSKTD Page 2); add realistic screen content/bezels, keyboards/mice & contoured chairs in HAMP 3144 ITaP lab and contoured upholstered seating in HAMP 1144; furnish Green Roof Lounge F2 & Swanlund Lounge densely.",
        "INT-5 [Interior Floor & Oak Materials]: Replace flat featureless smooth gray floors with crisp linear architectural carpet tile in lounges/classrooms/labs (MSKTD Pages 1-4) and subtle troweled epoxy/concrete texture in High-Bay Crane Lab 3; add realistic vertical oak wood grain to Wood Commons walls/stair and Lab 1 cabinetry.",
    ],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

out_path = REV_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n")
print(f"Saved {out_path}: ext={ext_score}/10.0 int={int_score}/10.0 score={score}/10.0 accepted={accepted}")
