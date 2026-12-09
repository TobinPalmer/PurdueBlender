import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
REV_DIR = os.path.dirname(__file__)
GEOM_PATH = os.path.join(REV_DIR, "geometry_inspection.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "9f04a938c85768448bcf24e0f1ad8df79db8807bcc8cae97a49f8b9646b5c3a5"

exterior_criteria = {
    "windows_and_openings": {
        "score": 2.35,
        "max": 3.0,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_02_east_portico_closeup.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_07_south_gable_straight.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_11_west_alley_north_wing.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/sources/source_phi_mu_2010_portico.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_01_portico_and_east.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_02_south_gable_close.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_03_west_and_nw_wing.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [
            "-0.35: Independent 4-quadrant raycast caught 11/159 blocked exterior glazing panes (all 9 gabled dormers blocked 10 cm behind glass by PM_White_Trim + both East 2F Portico flanking windows blocked 26 cm behind glass by white interior furniture backs visible as blank white rectangles in ext_01_portico_and_east.png), plus 2F NW North-Wing window 90% walled over by tiled shower enclosure (ext_03_west_and_nw_wing.png, probe_05_f2_nw_fire_stair.png).",
            "-0.30: South gable 2F center chimney window lacks white window casing/sash/muntins, reading as a raw dark brick opening with a white cabinet back & black laptop poking up inside (ext_02_south_gable_close.png vs sv_07_south_gable_straight.jpg)."
        ],
        "notes": "Accurate overall window counts, 1-3-1 Parlor bay & West Dining picture windows, shutter rhythm, and 4-window West shed dormer."
    },
    "signature_architecture": {
        "score": 2.15,
        "max": 2.5,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_01_east_front_straight.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_07_south_gable_straight.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_10_west_alley_mid_notch.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_11_west_alley_north_wing.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_02_south_gable_close.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_03_west_and_nw_wing.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_01_east_front_sv01.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_08_west_alley_rear.png"
        ],
        "deductions": [
            "-0.20: Missing the twin white triangular slatted attic gable vents flanking the upper South chimney directly beneath the white rake cornice (ext_02_south_gable_close.png vs sv_07_south_gable_straight.jpg).",
            "-0.15: North-Wing West twin stacked red mechanical vents are featureless flat pink-red squares (missing horizontal louver blades per sv_11), West kitchen circular exhaust hood is a flat blank beige disc (should be ribbed concentric stainless mushroom hood per sv_10), mini-splits lack fan grille slats, and SE courtyard white service door (ext_01) is a featureless flat white slab with no frame/panels/handle/step."
        ],
        "notes": "Superb colossal 4-column white Tuscan portico w/ dentils & gold Phi Mu letters, SE courtyard gold barbed Quatrefoil crest, SE brick 'PHI MU / Founded 1929' monument sign, navy kitchen awnings, and West white privacy sundeck parapet."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/sources/aerial_esri_z20_gis_overlay.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_04_full_roof_aerial.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [],
        "notes": "Exact 18-vertex Purdue GIS FID 772 5-block Georgian massing (Main 2.5-story house, colossal East portico, 1-story West rear addition w/ white TPO sundeck, 2-story bridge, 2-story North addition wing) matching Esri z20 aerial & 2018 3DEP LiDAR heights 1:1."
    },
    "material_color_trim_depth": {
        "score": 1.2,
        "max": 1.5,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_01_east_front_straight.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/sources/sv_04_ne_wing_and_court.jpg",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_01_portico_and_east.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_04_ne_wing_courtyard.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [
            "-0.20: Foundation shrubs along the East front, North Wing, and monument sign read as tiny spaced-out low-poly faceted light-green icosphere lumps rather than lush dark-evergreen trimmed foundation hedge beds (ext_01_portico_and_east.png, ext_04_ne_wing_courtyard.png vs sv_01, sv_04).",
            "-0.10: 169 same-material coplanar overlaps (including 2.21 m^2 portico white trim overlap) should be tidied alongside window/dormer fixes."
        ],
        "notes": "Well-calibrated neutral-daylight Georgian red-brown running-bond brick, dark charcoal-brown eave-parallel shingles, and 3 crisp packed RGBA graphics."
    },
    "whole_building_consistency": {
        "score": 0.75,
        "max": 1.0,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [
            "-0.25: 11/159 blocked exterior glazing panes (9 dormers + 2 East 2F portico windows) plus NW 2F shower wall obstructing exterior window."
        ],
        "notes": "0 leaked objects, 0 cameras, 0/50 bad visible lights, 3 self-contained packed RGBA textures, 0 external links, 0 diff-material SAT overlaps."
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.0,
        "max": 3.0,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_04_f1_se_powder_room.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_05_f2_nw_fire_stair.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_06_f2_ne_east_wing_room.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_07_f3_cold_dorm_south.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_11_f3_attic_cold_dorm.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/plan_f1_cutaway.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/plan_f2_cutaway.png"
        ],
        "deductions": [
            "-0.45: All 10 roof dormers (7 East gabled + 2 West gabled + 4-window West shed dormer) are completely walled over from inside the 3F Cold Dorm, turning F3 into a dim windowless tunnel despite 13 exterior dormer windows (int_11_f3_attic_cold_dorm.png, probe_07_f3_cold_dorm_south.png).",
            "-0.35: 2F NW Community Bathroom tiled shower enclosure walls over 90% of the 2F NW exterior window leaving only a narrow glass sliver at the top (probe_05_f2_nw_fire_stair.png, ext_03_west_and_nw_wing.png), and 2F East Portico flanking windows are blocked 26 cm inside by white furniture backs.",
            "-0.20: Awkward oversized empty spatial allocation in F1 SE North-Wing Powder Room (~24 m^2 bare room holding 1 lone toilet) and F2 NE East-Wing Suite (~3.5 x 12 m bowling-alley room with 1 bed at the far North end)."
        ],
        "notes": "Logical overall 3-level Greek house zoning across Foyer, Parlor, Dining, Kitchen, Library, Chapter Hall, 2F suites/baths, and F3 Cold Dorm."
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 1.65,
        "max": 2.5,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_04_f1_se_powder_room.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_05_f2_nw_fire_stair.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_06_f2_ne_east_wing_room.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_07_f3_cold_dorm_south.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_01_f1_foyer_stair.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_02_f1_parlor_fireplace.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_08_f2_bathroom_main.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_10_f2_stair_and_lounge.png"
        ],
        "deductions": [
            "-0.35: Raw red exterior brick is exposed indoors across the entire 3F Cold Dorm South gable end wall (probe_07_f3_cold_dorm_south.png), F1 SE Powder Room East doorway jamb (probe_04), F1 Parlor South window jambs (int_02), and F2 NE window jambs (probe_06).",
            "-0.30: BOTH F1->F2 and F2->F3 upper return flights of the Georgian switchback staircase expose raw zig-zag sawtooth step undersides with no smooth sloped plaster soffits (int_01_f1_foyer_stair.png, int_10_f2_stair_and_lounge.png).",
            "-0.20: Missing white baseboards & crown molding across F1/F2 rooms, abrupt half-wall subway-tile wainscot cutoffs in both 2F bathrooms (int_08, probe_05), and missing lever handles on interior walnut doors (int_09)."
        ],
        "notes": "Clean lower-flight stair stringer, dense vertical white balusters, walnut handrails, grounded mid-landing posts, and 3-sided stairwell guardrails."
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 1.2,
        "max": 2.0,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_02_f1_kitchen_sink_west.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_03_f1_ne_house_director.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_04_f1_se_powder_room.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_06_f2_ne_east_wing_room.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_02_f1_parlor_fireplace.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_04_f1_dining_hall.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_05_f1_commercial_kitchen.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_06_f1_study_library.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_08_f2_bathroom_main.png",
            "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_09_f2_sister_bedroom.png"
        ],
        "deductions": [
            "-0.35: Severe under-furnishing in probed rooms — F1 SE Powder Room (probe_04) has ONLY 1 lonely low-poly toilet with zero vanity/sink/mirror/partitions; F1 House Director Suite (probe_03) has only 1 bare desk & 3 chairs in a massive ~40 m^2 room; F2 NE East-Wing Suite (probe_06) has 1 bed at the far end & 1 plain white cube 8 m away; 2F Sister Bedrooms (int_09) lack wardrobes, nightstands, lamps, rugs, and wall art.",
            "-0.25: Primitive/blocky hero furniture — Parlor & 2F Lounge sofas/armchairs are sharp 1-segment chamfered rectangular slabs with spherical ball pillows (int_02, int_10); Baby Grand Piano is a flat rectangular box lacking S-curve rim/lid prop/pedal lyre (int_02, int_03); Dining carnation vases are pink lollipop balls on cylinders (int_04); dining/chapter/library chairs are flat 90-deg slabs; Library bookcases lack vertical dividers & have flat-box unlit green banker's lamps (int_06); fireplace firebox lacks brick lining & grate.",
            "-0.20: Kitchen & Bathroom fixture polish — Kitchen range hood extends past backsplash crowding the North window (int_05), West cabinets are flat slabs lacking Shaker frames, South kitchen upper wall shows tan-drywall strip gap & flat un-recessed sink/boxy 90-deg faucet (probe_02); 2F Bath shower lacks showerhead/valve/drain & uses boxy matte-grey 90-deg faucets (int_08)."
        ],
        "notes": "Strong thematic Phi Mu rose/gold/Georgian identity with crisp Phi Mu Coat of Arms, glowing hearth, checkered foyer marble, and 3-basin quartz bath vanity."
    },
    "interior_materials_lighting_realism": {
        "score": 1.3,
        "max": 1.5,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/geometry_inspection.json",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_02_f1_kitchen_sink_west.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_03_f1_ne_house_director.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_07_f3_cold_dorm_south.png"
        ],
        "deductions": [
            "-0.10: Dim windowless 3F Cold Dorm (walled-over dormers) and dim under-lit F1 House Director Suite & F2 NE East-Wing Suite.",
            "-0.10: Untextured flat uniform white/grey floor slabs in 2F Sister Bedrooms (int_09, probe_06) and F1 Commercial Kitchen (int_05, probe_02)."
        ],
        "notes": "100% native Cycles illumination with 0/50 bad visible lights (visible_camera=visible_glossy=visible_transmission=False on all 50) and balanced F1 public rooms."
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 0.7,
        "max": 1.0,
        "citations": [
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_04_f1_se_powder_room.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_05_f2_nw_fire_stair.png",
            "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_07_f3_cold_dorm_south.png"
        ],
        "deductions": [
            "-0.30: Significant exterior-interior disconnects caught by independent probes (walled-over 3F dormers, 2F NW shower blocking window, 2F Portico blocked panes, raw 3F South brick wall, barren F1 SE Powder Room & F2 NE Suite)."
        ],
        "notes": "Strong structural bones and clean floor-plan connectivity ready to jump straight to 10/10 once all 5 findings are addressed."
    }
}

ext_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
overall = min(ext_score, int_score)

reviewed_views = [
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_01_portico_and_east.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_02_south_gable_close.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_03_west_and_nw_wing.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/ext_04_full_roof_aerial.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_01_f1_foyer_east_wall.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_02_f1_kitchen_sink_west.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_03_f1_ne_house_director.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_04_f1_se_powder_room.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_05_f2_nw_fire_stair.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_06_f2_ne_east_wing_room.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/renders/probe_07_f3_cold_dorm_south.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_01_east_front_sv01.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_02_portico_closeup.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_03_se_oblique_sv03.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_04_ne_wing_courtyard.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_05_se_corner_monument.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_06_south_gable_sv07.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_07_sw_oblique_sv08.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_08_west_alley_rear.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_09_nw_rear_oblique.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_exterior/ext_10_roof_aerial_top.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_01_f1_foyer_stair.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_02_f1_parlor_fireplace.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_03_f1_parlor_piano.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_04_f1_dining_hall.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_05_f1_commercial_kitchen.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_06_f1_study_library.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_07_f1_chapter_hall.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_08_f2_bathroom_main.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_09_f2_sister_bedroom.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_10_f2_stair_and_lounge.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/int_11_f3_attic_cold_dorm.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/plan_f1_cutaway.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/plan_f2_cutaway.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r01/renders_interior/plan_f3_cutaway.png"
]

inspected_sources = [
    "audit/massing_house_301836574_fff1661/second_pass/sources/aerial_esri_z20_gis_overlay.png",
    "audit/massing_house_301836574_fff1661/second_pass/sources/source_phi_mu_2010_portico.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_01_east_front_straight.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_02_east_portico_closeup.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_04_ne_wing_and_court.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_06_se_corner_2nd_waldron.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_07_south_gable_straight.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_08_sw_corner_2nd_alley.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_09_west_alley_south_rear.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_10_west_alley_mid_notch.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_11_west_alley_north_wing.jpg",
    "audit/massing_house_301836574_fff1661/second_pass/sources/sv_12_nw_rear_oblique.jpg"
]

findings = [
    "EXT-1 [CRITICAL — 11/159 Blocked Exterior Glazing Panes & 2F South Chimney Window Frame — ext_01_portico_and_east.png, ext_02_south_gable_close.png, ext_03_west_and_nw_wing.png, geometry_inspection.json]: (a) Clear ALL 11 blocked exterior glazing panes caught by independent 4-quadrant raycast (9 gabled dormers backed 10 cm behind glass by PM_White_Trim + 2 East 2F Portico flanking windows at uvz=[4.93,-11.15,4.6] & [4.93,-1.8,4.6] blocked 26 cm behind glass by white interior furniture backs) AND relocate/redesign the 2F NW Community Bath shower wall currently blocking 90% of the 2F NW exterior window (ext_03, probe_05) so blocked_glazing_count == 0/159. (b) Add full white perimeter window casing, 6-over-6 sashes/muntins & limestone sill to the 2F South center chimney window (ext_02 vs sv_07) and clear the white cabinet/laptop blocking its view.",
    "EXT-2 [South Gable Vents, West Mechanical/Service Details & Foundation Hedges — ext_02_south_gable_close.png, ext_03_west_and_nw_wing.png, ext_01_east_front_sv01.png, ext_04_ne_wing_courtyard.png vs sv_01/04/07/10/11]: (a) Add the twin white triangular slatted attic gable vents flanking the South chimney right beneath the white rake cornice (sv_07). (b) Add horizontal louver blades to the twin stacked red mechanical vents on the North-Wing West wall (sv_11), upgrade the flat beige kitchen exhaust disc to a ribbed concentric stainless mushroom hood & add fan grille slats to the mini-split condensers (sv_10). (c) Detail the featureless flat white SE courtyard service door (frame, recessed panels, handle, concrete threshold step). (d) Replace tiny spaced-out low-poly faceted light-green icosphere lumps with lush dark-evergreen trimmed foundation hedge clusters & tidy the 169 same-material coplanar overlaps.",
    "INT-1 [CRITICAL — Open 3F Cold Dorm Dormer Alcoves, Seal Exposed Raw Interior Brick & Fix Stair Upper-Flight Sawtooth Undersides — probe_07_f3_cold_dorm_south.png, probe_04_f1_se_powder_room.png, probe_06_f2_ne_east_wing_room.png, int_01_f1_foyer_stair.png, int_10_f2_stair_and_lounge.png, int_11_f3_attic_cold_dorm.png]: (a) Punch ALL 10 roof dormers (7 East gabled + 2 West gabled + 4-window West shed dormer) cleanly open through the 3F sloped ceiling plaster liners with airtight white-plaster dormer alcoves & oak sills so natural daylight floods the 3F Cold Dorm (and pull beds/headboards cleanly clear of sloped eaves). (b) Line the ENTIRE 3F Cold Dorm South gable end wall in warm white plaster (currently 100% raw red exterior brick indoors in probe_07!) and wrap all exposed red-brick door/window jambs (F1 SE Powder Room doorway in probe_04, F1 Parlor South windows in int_02, F2 NE East windows in probe_06). (c) Add continuous smooth sloped white plaster soffits underneath BOTH the F1->F2 and F2->F3 upper return stair flights (eliminating the exposed zig-zag sawtooth step undersides in int_01 & int_10).",
    "INT-2 [CRITICAL — Furnish & Partition Unshown Rooms (F1 SE Powder Room, F1 House Director Suite, F2 NE Suite, 2F NW Bath & 2F Bedrooms) — probe_03..06, int_08, int_09, plan_f1/f2]: (a) F1 SE North-Wing Powder Room (probe_04): partition down to realistic Powder Room + Coat/Storage Closet (or multi-stall ADA restroom) with carved recessed vanity/sinks, gooseneck faucets, framed mirror, vanity light, toilet stall/grab bars & continuous subway-tile wainscot (currently 1 lonely boxy toilet in a bare 24 m^2 room!). (b) F1 House Director Suite (probe_03): furnish into an inviting parlor/office with woven rug, stocked bookcase, armchair/sofa seating, desk lamp, computer, framed art & brighter lighting. (c) F2 NE East-Wing Suite (probe_06): divide the 3.5 x 12 m bowling-alley hall into two properly proportioned furnished 2-sister bedrooms (or bedroom + lounge) with beds, bedside nightstands/lamps right beside beds, desks, wardrobes & framed art. (d) F2 Bathrooms (int_08, probe_05): keep 2F NW exterior window 100% unobstructed, run continuous level subway-tile wainscot around all wet walls (no abrupt mid-wall cutoffs), add showerhead/valve/drain inside showers & replace matte-grey 90-deg box faucets w/ curved polished chrome goosenecks. (e) 2F Sister Bedrooms (int_09): add wardrobes, nightstands/lamps, textured carpet/woven rugs, framed art & door lever handles.",
    "INT-3 [Furniture, Millwork & Kitchen Craftsmanship — int_02..06, int_10, probe_02]: (a) Add continuous white baseboards (and F1 public-room crown molding) across F1/F2. (b) Upgrade blocky 1-segment chamfered slab sofas/armchairs & ball pillows (int_02, int_10) to smooth rounded/beveled upholstered cushions & square throw pillows; sculpt a true S-curve Baby Grand Piano rim w/ angled raised lid prop, music rack & pedal lyre (int_02, int_03); add brick firebox lining, iron grate & molded Georgian pilasters to the Parlor fireplace. (c) Replace pink lollipop-ball dining carnation vases w/ multi-petal floral sprigs & contoured curved-back dining/chapter/library chairs; add vertical stiles/plinth/crown to Library bookcases & curved glowing emerald shades to banker's lamps (int_06). (d) Commercial Kitchen (int_05, probe_02): shift/size range hood cleanly clear of North window, add true Shaker panel frames & recessed double stainless sink cutout w/ curved pre-rinse sprayer, seal South upper tan-drywall strip gap, and add speckled epoxy tile/cove-base floor."
]

all_paths = list(reviewed_views) + list(inspected_sources) + [
    "research/second_pass/buildings/massing_house_301836574_fff1661/README.md",
    "audit/massing_house_301836574_fff1661/second_pass/review_r01/geometry_inspection.json"
]
for crit_map in (exterior_criteria, interior_criteria):
    for item in crit_map.values():
        all_paths.extend(item["citations"])
missing = [p for p in sorted(set(all_paths)) if not os.path.exists(os.path.join(ROOT, p))]
assert not missing, f"Missing cited files: {missing}"

result = {
    "building_id": "massing_house_301836574_fff1661",
    "revision": "r01",
    "asset_path": "modular/buildings/massing_house_301836574_fff1661.blend",
    "asset_sha256": geom["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "score": overall,
    "exterior_score": ext_score,
    "interior_score": int_score,
    "max_score": 10,
    "criteria": {
        "exterior": exterior_criteria,
        "interior": interior_criteria
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/massing_house_301836574_fff1661/README.md",
        "inspected_sources": inspected_sources,
        "geometry_inspection": "audit/massing_house_301836574_fff1661/second_pass/review_r01/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": geom["object_count"],
        "mesh_count": geom["mesh_count"],
        "light_count": geom["light_count"],
        "bad_visible_lights": geom["bad_visible_lights"],
        "leaked_objects": geom["leaked_objects"],
        "packed_images": geom["packed_images"],
        "sat_diff_material_total": geom["sat_diff_material_total"],
        "sat_same_material_total": geom["sat_same_material_total"],
        "glazing_checked": geom["glazing_checked"],
        "blocked_glazing_count": geom["blocked_glazing_count"]
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [],
    "gates": {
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
        "native_interior_illumination": True
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}: ext={ext_score}, int={int_score}, overall={overall}, accepted={result['accepted']}")
