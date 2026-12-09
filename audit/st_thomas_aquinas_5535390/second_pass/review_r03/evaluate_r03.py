import json
from datetime import datetime, timezone
from pathlib import Path

OUT_DIR = Path("audit/massing_st_thomas_aquinas_5535390/second_pass/review_r03")
INSPECT = json.loads((OUT_DIR / "inspection_report.json").read_text(encoding="utf-8"))

exterior_criteria = {
    "windows_and_openings": {
        "score": 3.0,
        "max": 3.0,
        "notes": "Continuous dark-framed clerestory ribbon, accurate staggered 7/8-slot pale limestone vertical panel, recessed glazed North entry doors under dark canopy, 8 tall polygonal-apse stained-glass lancets, 3 tall limestone-framed + 4 lower West nave stained-glass windows, and recessed two-story South wing casement windows with limestone sills & glazed south entry."
    },
    "signature_architecture": {
        "score": 2.4,
        "max": 2.5,
        "notes": "NW brick Bell Tower with Mondrian limestone grilles, interior bronze bells, cross, Virgin Mary statue on brick corbel, 3D cream 3-arch emblem + 'ST. THOMAS AQUINAS / THE CATHOLIC CENTER AT PURDUE' lettering, 1950 windowless gable, polygonal East apse hip roof, and hyphen 2x3 chiller bank are strong; -0.10 for jagged raw rotated-cube planter shrubs/conifer detracting from the North entrance composition (EXT-1)."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "notes": "Exact Purdue GIS FID 852 footprint match (42.93 x 66.41 x 20.10 m) with faithful three-component massing and roof hierarchy."
    },
    "material_color_trim_depth": {
        "score": 1.1,
        "max": 1.5,
        "notes": "Warm red-brown brick, pale limestone trim, bronze mullions, and stained glass read well; -0.40 because the 1964 Sanctuary and South Wing flat roofs are bright pale light-grey instead of weathered dark charcoal EPDM membrane shown in indiana_2023_ortho_st_thomas_overlay.jpg (EXT-2), plus raw cube planter foliage (EXT-1) and minor East apse apex ground-plinth corner protrusion."
    },
    "whole_building_consistency": {
        "score": 0.9,
        "max": 1.0,
        "notes": "All four elevations and roof aerial align cleanly; -0.10 for flat-roof membrane color mismatch in aerial (ext_06) and cube shrubs visible both outside (ext_02) and through Gather Space glass (int_05)."
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.65,
        "max": 3.0,
        "notes": "Sanctuary, 1950/1964 Nave, Baptistry, Adoration Chapel, Gather Space, Newman Hall, Library, Restrooms, and L2 Classrooms/Offices align accurately with exterior fenestration; -0.35 for the impassable ~0.5 m raised solid concrete wall/ledge with no steps or ramp separating the Hyphen from Newman Hall (int_06, plan_01) and pinched L1-L2 stairwell clearance (int_10, INT-2)."
    },
    "architectural_structure_walls_circulation_ceilings_doors": {
        "score": 1.80,
        "max": 2.5,
        "notes": "Exposed wood deck ceiling, dark steel king-post trusses, ACT ceilings, restrooms, and interior doors are well-framed; -0.70 for (a) two flat rectangular LED troffers floating in mid-air inside the tall sloped 1950 Nave volume (int_02, int_03, plan_03, INT-1), (b) broken South Wing stairwell missing L2 guardrail on half the floor opening plus a stray diagonal bar plunging into the mid-landing (int_10, INT-2), and (c) missing baseboards and raw exterior brick visible in stairwell window reveals (int_06, int_07, int_09, int_10, INT-4)."
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 1.45,
        "max": 2.0,
        "notes": "1964 Sanctuary (granite altar, sepulchre block, candle pillars, Bible-Shrine-Lectern, wood offertory table, crucifix, fan pews), pipe organ, spring-2026 confessionals with occupied lamps, ADA ramp, and octagonal Baptistry/Adoration Chapel are strong; -0.55 for rigid 90-degree flat-slab red chairs across Newman Hall/Library/Classrooms (int_06, int_07, int_09, INT-3), uniform repeating 3-color toy-block library books (int_07, INT-3), featureless flat orange-box kitchen cabinetry (int_06, INT-4), sparse Gather Space with protruding water discs on holy water fonts (int_05, INT-4), and bare cube Adoration altar (int_04)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.20,
        "max": 1.5,
        "notes": "Stained-glass light projection onto pews/floor, timber decks, and 100% native lighting look great in the church; -0.30 for single-troffer under-lit L2 classroom ceiling (int_09), flat untextured grey L2 floor (int_09, int_10), and bare untrimmed plaster walls across South Wing & Gather Space (INT-4)."
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 0.70,
        "max": 1.0,
        "notes": "Full program modeled across all three wings and both levels; -0.30 for unwalkable Hyphen-to-Newman-Hall ledge & unsafe stairwell (INT-2) plus repetitive bare 5 north L2 offices and bare SE conference room (plan_02, INT-4)."
    }
}

exterior_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
score = min(exterior_score, interior_score)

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
    "no_clipping_or_zfighting": False
}

accepted = (exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()))

result = {
    "building_id": "massing_st_thomas_aquinas_5535390",
    "revision": "r03",
    "asset_path": INSPECT["asset_path"],
    "asset_sha256": INSPECT["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "real_sources_inspected": [
            "audit/massing_st_thomas_aquinas_5535390/second_pass/sources/homeofpurdue_exterior_2020.jpg",
            "audit/massing_st_thomas_aquinas_5535390/second_pass/sources/wbaa_exterior_2017.jpg",
            "audit/massing_st_thomas_aquinas_5535390/second_pass/sources/pinola_photo_2025-01-03.jpg",
            "audit/massing_st_thomas_aquinas_5535390/second_pass/sources/indiana_2023_ortho_st_thomas_overlay.jpg",
            "audit/massing_st_thomas_aquinas_5535390/second_pass/sources/indiana_architect_p-13.png",
            "audit/massing_st_thomas_aquinas_5535390/second_pass/sources/projected_footprint_evidence_r4.json",
            "research/second_pass/buildings/massing_st_thomas_aquinas_5535390/README.md"
        ],
        "inspection_report": "audit/massing_st_thomas_aquinas_5535390/second_pass/review_r03/inspection_report.json",
        "sha256_matches_builder_claim": True,
        "geometry_stats": {
            "object_count": INSPECT["object_count"],
            "mesh_object_count": INSPECT["mesh_object_count"],
            "font_object_count": INSPECT["font_object_count"],
            "total_verts": INSPECT["total_verts"],
            "total_faces": INSPECT["total_faces"],
            "materials_count": INSPECT["materials_count"],
            "bounds_min": INSPECT["bounds_min"],
            "bounds_max": INSPECT["bounds_max"],
            "size_m": INSPECT["size_m"]
        }
    },
    "reviewed_views": sorted([
        f"audit/massing_st_thomas_aquinas_5535390/second_pass/review_r03/renders/{p.name}"
        for p in (OUT_DIR / "renders").glob("*.png")
    ]),
    "findings": [
        {
            "id": "EXT-1",
            "severity": "major",
            "area": "North entrance planter box (ext_01, ext_02, int_05)",
            "issue": "Planter shrubs and corner conifer are built from un-subdivided, sharp-edged rotated cubes stacked in a jagged sawtooth cone, reading as low-poly Minecraft blocks from both exterior and interior Gather Space views.",
            "fix": "Replace rotated-cube foliage with smooth, organically sculpted multi-lobe evergreen shrub clusters and a softly tapered multi-tier conifer on a dark mulch bed inside the concrete planter, matching wbaa_exterior_2017.jpg and homeofpurdue_exterior_2020.jpg."
        },
        {
            "id": "EXT-2",
            "severity": "major",
            "area": "1964 Sanctuary & South Wing flat roofs + East apse plinth apex (ext_04, ext_06)",
            "issue": "Both flat roofs are rendered bright pale light-grey instead of the dark charcoal / weathered black EPDM membrane clearly visible in indiana_2023_ortho_st_thomas_overlay.jpg; additionally, a small triangular concrete plinth plate protrudes slightly beyond the East apse apex corner at ground level (ext_04).",
            "fix": "Change the flat-roof EPDM membrane material to weathered dark charcoal/slate (albedo ~0.08-0.13 with subtle seam/roughness variation) matching the 2023 orthophoto, and trim/miter the East apse ground plinth corner cleanly."
        },
        {
            "id": "INT-1",
            "severity": "critical",
            "area": "1950 West Nave upper volume above North Gather Space wall (int_02, int_03, plan_03)",
            "issue": "Two glowing white rectangular LED troffers float completely unattached in mid-air at Z ~7.2 m beneath the sloped 1950 Nave gable roof, with no ceiling deck, housing mounts, or suspension rods.",
            "fix": "Remove the two floating horizontal troffers under the pitched 1950 roof (or replace with rod-suspended pendant cylinders anchored cleanly into the pitched wood roof rafters/deck) so zero fixtures float in open air."
        },
        {
            "id": "INT-2",
            "severity": "critical",
            "area": "South Wing L1-L2 Stairwell & Hyphen-to-Newman-Hall transition (int_06, int_10, plan_01, plan_02)",
            "issue": "(a) In int_10, the right half of the L2 stairwell floor opening has no guardrail (open 3.5 m drop), the stair handrail has a stray diagonal metal bar plunging straight into the mid-landing slab, and the lower flight pinches into the L2 floor edge with inadequate headroom. (b) In int_06 & plan_01, the Hyphen lounge floor sits ~0.5 m higher than Newman Hall behind a continuous solid concrete ledge with zero steps or ADA ramp, making the Church-to-Newman-Hall route unwalkable.",
            "fix": "(a) Rebuild the South Wing L1-L2 switchback stairwell cleanly inside its NW enclosure with proper full headroom, continuous guardrails + balusters along every open L2 slab edge, and clean continuous handrails with no stray plunging bars. (b) Make the Hyphen-to-Newman-Hall transition walkable with either a flush floor level or an explicit wide set of steps + ADA ramp with handrails."
        },
        {
            "id": "INT-3",
            "severity": "major",
            "area": "Newman Hall, Library, and L2 Classrooms/Offices furniture (int_06, int_07, int_09)",
            "issue": "All fellowship/study/classroom chairs are rigid, un-beveled 90-degree flat red slabs with a gap between seat and vertical back; all Library bookshelves are populated with identical, equal-height oversized rectangular blocks in a repeating red/blue/yellow stripe pattern.",
            "fix": "Replace slab chairs with contoured, beveled ergonomic chairs (curved/padded seat, angled contoured backrest, clean steel frame/stretchers, realistic muted fabric/wood finish) and replace uniform toy-block books with varied-height, varied-thickness slim volumes in realistic muted book-binding colors with natural gaps/leaning books."
        },
        {
            "id": "INT-4",
            "severity": "major",
            "area": "South Wing rooms, L2 offices/conference room, kitchen, Gather Space & Adoration Chapel (int_04..09, plan_01..02)",
            "issue": "(a) South Wing rooms lack baseboards, interior window casings/jamb liners (raw exterior brick shows inside stairwell reveals in int_10), wall art/crucifixes/bulletin boards/clocks, and textured L2 flooring (flat untextured grey in int_09/10). (b) L2 Classroom has only 1 ceiling troffer; all 5 north L2 offices are identical bare desks + 3 chairs with no bookshelves/monitors/cabinets; SE Conference Room lacks credenza/display/table details. (c) Newman Hall kitchen cabinets are plain flat featureless orange boxes. (d) Gather Space is sparse with holy-water discs protruding above the stone font rims, and the Adoration Chapel altar is a bare white cube.",
            "fix": "Add baseboards, plaster interior window reveal liners/sills, balanced 2x2/2x3 ceiling troffer grids in L2 classrooms, subtle architectural carpet-tile texture on L2 floors, varied furnishings (bookshelves, monitors, filing cabinets, wall art/crucifixes/clocks) across the 5 L2 offices & SE Conference Room (credenza + wall display + table grommets), recessed cabinet doors/pulls/appliances in Newman Hall kitchen, carved recessed stone basins + welcome desk/brochure display/parish signage/bench in Gather Space, and altar cloth/frontal + tabernacle + Stations/sacred wall art in the Adoration Chapel & Nave."
        }
    ],
    "uncertainties": [
        "Exact South/East exterior office-wing window schedules and interior layouts for non-sanctuary parish rooms are not documented by public measured drawings and are assessed for architectural plausibility, realism, and consistency with Purdue GIS FID 852 and the 2023 orthophoto."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

(OUT_DIR / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"SAVED {OUT_DIR / 'result.json'} | ext={exterior_score} int={interior_score} score={score} accepted={accepted}")
