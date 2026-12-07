STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_ralph_bettye_bailey_hall_406c4db/README.md: rewrote provisional dossier into full second-pass exterior specification (North-Up plan/photo registration, 22-vertex FID 411 schedule, 1m-grid 2018 LiDAR roof/well/canopy heights, per-face/per-floor opening & mullion schedules, signature details, multi-light material map, brief 1.6 interior note, and gap register)
- research/second_pass/buildings/massing_ralph_bettye_bailey_hall_406c4db/coverage_matrix.md: created face-and-feature × source coverage matrix across P1–P8, R1, A1, A2, G2, L4, OSM1, H4
- research/second_pass/buildings/massing_ralph_bettye_bailey_hall_406c4db/viewpoint_log.json: created structured camera/viewpoint log with positions, headings, heights, dates, and visibility limits
- research/second_pass/buildings/massing_ralph_bettye_bailey_hall_406c4db/discrepancy_checklist.md: created ranked 7-item exterior & gate discrepancy checklist against baseline asset 99e0f25c9028
- research/second_pass/buildings/massing_ralph_bettye_bailey_hall_406c4db/research_report.md: created verification report in think-like-claude section 10 format (brief 1.8)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/reference_index.json: created provenance index with URLs, providers, authors/licenses, capture/retrieval dates, viewpoints, and SHA-256 hashes
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P1_oep_west_south_2026.jpg: retained 2026-04-02 Purdue OEP West + SW exterior photo (1920x1440, 878 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P2_archives_nw_oblique_2016.jpg: retained Purdue Archives NW corner oblique photo (1007x558, 142 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P3_oep_first_floor_plan_northup.jpg: saved unrotated North-Up Schmidt Associates First Floor Plan (1275x1650, 263 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P4_purdue_lib304_north_frontal.jpg: saved Purdue Libraries #304 near-orthogonal frontal North elevation photo (1400x807, 235 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P5_purdue_news_2014_ne_oblique.jpg: saved downscaled Oct 2014 Purdue News NE oblique showing North face, NE 2-story wall, and 1-story East wing return (1920x1278, <600 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P6_lhb_structural_west_nw.jpg: saved LHB structural engineering portfolio photo (1315x500, 209 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P7_pmo_staff_2026_brick_letters_closeup.jpg: saved downscaled March 2026 PMO close-up of buff running-bond brick and BAILEY HALL lettering (1920x1210)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/P8_purdue_news_2014_dedication_detail.jpg: saved downscaled Oct 2014 red-brick and mortar close-up (1920x1521)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/R1_purdue_2013_schmidt_rendering_design_intent.jpg: saved 2013 Schmidt Associates architectural rendering flagged design_intent_only=true (1600x1200)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/A1_igio_2023_aerial_6in.jpg: retained IGIO Spring 2023 6-inch north-up orthophoto (1600x1000, 171 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/A2_esri_world_imagery_z20_mosaic.jpg: saved Esri World Imagery zoom-20 tile mosaic from tools/tiles.py (768x1024)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/D1_lidar_2018_zones_and_plan_registration.jpg: saved derived 2018 3DEP LiDAR elevation scatter + FID 411 vertex map + North-Up P3 alignment sheet (1500x1100)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/D2_homography_rectified_west_and_north_schedules.jpg: saved 4-corner planar projective homography orthographic rectifications of P4 (North Curtain Wall & NW Wing) and P1 (West Lounge e18 & West Long Wing e14) with 0.5m local coordinate grids (1600x1408, 766 KB)
- audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/sources/D3_west_site_cad_and_aerial_crickets.jpg: saved contrast-enhanced P3 Schmidt Associates West CAD site plan + georeferenced A1 1m grid + P1/P6 2x site zooms (1600x1485, 560 KB)

Verified:
- `python ...\analysis\analyze_gis_lidar_plan.py` & `measure_exact_geometry.py` -> segmented 3,458 LAS points (EPSG:2968/6360) into 2-story C-block (`Z=+10.03..+10.22 m` roof / `+10.64 m` parapet), recessed buff-brick bays (`+10.19 m`), 1-story LR1 East wing (`+7.40..+7.58 m` roof / `+8.00 m` parapet), sunken SE mechanical roof well (`+5.45 m` deck / `+8.33 m` RTUs behind `+8.00 m` screen wall), and BALY South loading canopy (`+5.12 m`, `4.98 m` above south drive)
- `python ...\analysis\req3_site_and_roof\extract_true_west_cad_and_drains.py` & `make_d3.py` -> contrast-stretched faint CAD site lines on P3 and cross-checked with A1 1m grid, L4 LiDAR (`+0.56 m` terrace jump right at `x=-15.8 m`), and P1/P6 2x zooms, verifying exact coordinates of `x=-15.80 m` concrete planter curbs (`y=+10.80..+18.88`, square box `+2.55..+4.70`, sidewalk entry gap `+1.15..+2.55`, south run `-11.00..+1.15 m`), 5-riser steps (`x=-15.80..-14.35, y=+4.95..+10.80 m`), extended top landing (`y=+4.70..+10.80 m`), 180-deg switchback 2-run ADA ramp (`y=-3.95..+4.70 m`), inner wall planter (`x=-12.75..-12.26 m`), and tapered roof drain crickets (`(-2.70,+11.00)`, `(-2.40,-6.80)`, and `(+8.60,+1.50) m`)
- `python ...\analysis\recheck_req2\verify_req4_cw_rows.py` & `update_d2_8rows.py` -> verified on native P4 & high-res P5 (`2580x1717`) that North curtain wall is **`9 cols x 8 rows`** (`7` intermediate transoms at `Z = +1.24, +1.69, +3.46, +3.91, +6.03, +6.45, +7.56 m` inside `+0.63..+8.01 m` frame, where `+1.24 m` aligns flush with the `+1.25 m` watertable cap and `+1.69 m` aligns with the NW Lounge F1 lower mullion), alongside NW/West Lounge `3x3` F1 (`Z=+1.28..+3.90m`) & `3x3` F2 (`Z=+5.90..+7.96m`), West Long Wing `6x2` (`1.18x1.44m`, F1 `Z=+2.31..+3.75m`, F2 `Z=+6.36..+7.80m`), and twin frieze bands agreeing within `±0.02 m` (`Z=+9.15/+9.56m`)
- `python ...\refs\neighbors_check\make_neighbor_sheet.jpg` -> checked public websites of southern/SE neighbors (`purduepikapps.com` 330 N Grant St and `weidaapartments.com` 331 Northwestern Ave); verified neither exposes BALY's East or South upper walls
- `read_file` visual inspection of downscaled sheets (`D2_homography_rectified_west_and_north_schedules.jpg`, `p4_curtainwall_2x_exact.jpg`, `sheet_arch1_north_ne.jpg`, `sheet_arch2_material_details.jpg`) -> verified 9x7 North curtain wall, clear-anodized silver aluminum frames, buff running-bond brick vs cast-stone trim, twin upper frieze bands, and BALY ownership of South loading canopy

Unverified:
- Direct street-level photograph of outer 1-story East wall (`e4`, `x=+13.99 m`) and SE screen wall (`e5`, `y=-16.65 m`) - no public ground photo exists across Purdue, architect/contractor, Commons, Flickr, KartaView, or Panoramax; Floor 1 window/door positions are measured from P3 plan (`±0.08 m`), while `E_W1..E_W4` sill heights (`Z=+1.98 m`) and small mechanical louvers are estimated
- Upper Floor 2 inner walls inside the East C-notch (`x=+1.50 m`) and South-Central stair bay (`x ∈ [-2.04, +7.85] m`) - obscured from ground views and `BALY-Second-Floor.jpg` is not publicly posted (HTTP 404)
- Calibrated colorimetric reflectance / exact brick manufacturer product name - colors are multi-lighting photographic descriptions only

Skipped (out of scope):
- Interior layout modeling and interior photo hunting (exterior-only mode per AGENT_BRIEF.md §1.6)
- Tippecanoe County Beacon property portal (`beacon.schneidercorp.com`, HTTP 403 bot-gated) and unofficial Google Street View endpoints (prohibited by brief §6)
- Blender inspection or edits to `.blend`, builders, `status.json`, or `HANDOFF.md` (owned by Opus modeler partner per brief §1.7)

Concerns:
- `FID 411` traces the enclosed building walls (`y ≥ -16.701 m`) and excludes BALY's attached South loading canopy (`y` to `-21.30 m`), just as it excludes the West entrance steps (`x` to `-14.8 m`, which were already in baseline bounds `x=-15.21 m`). The modeler should note this verified attached canopy explicitly in `change_log.md` for reviewer `no_footprint_regression` checks.
