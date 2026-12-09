# Sigma Pi (`massing_house_301836568_0fbca0e`) — Research Report

```
STATUS: DONE

Changed:
- research/second_pass/buildings/massing_house_301836568_0fbca0e/interior_layout.md: created second-pass interior layout & glazing dossier (4-level program reconciling 18,680 sq ft Assessor area against FID 776, +0.92 m First Deck + split +3.55/+4.05 m Second Deck + +6.55/+7.05 m Third Deck slab schedule, stairwell slab cutouts, sp_render z >= 0.00 m basement exclusion, 360-deg First-Deck room mapping across 1912 & 1989 wings, 2F/3F 10x12 ft bedroom & VCT corridor layout, calibrated PBR material/colour/lighting table, through-glazing rules, and explicit gaps register)
- research/second_pass/buildings/massing_house_301836568_0fbca0e/coverage_matrix.md: preserved exterior table and added 12-row Interior Evidence & Glazing Coverage Block cross-referenced to interior_layout.md and reference_index.json
- research/second_pass/buildings/massing_house_301836568_0fbca0e/README.md: updated mode header and Section 7 to cross-link interior_layout.md and disambiguate the Lilly Hall ACE photo while preserving all exterior schedules and dimensions
- research/second_pass/buildings/massing_house_301836568_0fbca0e/discrepancy_checklist.md: updated D7.4 to full interior scope and added D8 resolving hollow R5 interior and disambiguating etadata2005.pdf p. 1 (Lilly Hall lobby vs. Sigma Pi 1912 foyer)
- research/second_pass/buildings/massing_house_301836568_0fbca0e/viewpoint_log.json: appended 5 calibrated interior camera viewpoints in Purdue campus world metres
- research/second_pass/buildings/massing_house_301836568_0fbca0e/research_report.md: updated report for second-pass interior evidence completion
- audit/massing_house_301836568_0fbca0e/second_pass/reference_index.json: updated mode to exterior_and_interior and indexed 13 interior visual & documentary sources (29 total sources) with URLs, capture/retrieval dates, SHA-256 hashes, stored dimensions, and campus-world viewpoints
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-1912-STAIR-FORMAL_staircase_and_alcove_1560.jpg: 1912 Main Oak Staircase, NW Formal Alcove & Oak French Doors (137 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-FORMAL-ALCOVE_hc2004_12_bay_windows_1600.jpg: 1912 Formal Living Room NW 6-window bay/loggia alcove, Tudor oak trim & dark wood blinds (440 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-FORMAL-HEARTH_hc2004_11_copper_hood_fireplace_1600.jpg: CH-1 brick fireplace, trapezoidal hammered-copper hood, 3-sash diamond-leaded interior window & 2004 leather seating (362 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-FORMAL-PORTAL_hc2004_04_french_doors_to_billiards_1600.jpg: Formal Room looking South through 4-panel glazed oak French-door partition into Billiards Room (460 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-BILLIARDS_hc2004_16_26_pool_room_west_bays_1580.jpg: First-Deck Billiards & Foosball Lounge proving G-WC 4-light bay, Zone W4 French doors, 0.52 m wall step & 11 wooden paddles (214 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-SW-LOBBY_hc2004_06_1989_stair_and_purple_foyer_1600.jpg: 1989 SW Ceremonial Entry Lobby, royal-purple donor wall, terracotta tile & golden-oak turned-baluster staircase (434 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-DINING-HALL_hc2004_01_21_banquet_and_south_exit_1580.jpg: 1989 SE Chapter Dining Hall, 2x4 ceiling grid, fans, banquet rows, burgundy chairs, F-E2/F-S3 windows & F-S2 EXIT door (222 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-KITCHEN-SERVING_hc20_23_carlos_westerkamp_1560.jpg: Commercial stainless kitchen, sneeze-guard serving counter, double black doors & high kitchen daylight windows (323 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-UPPER-DECKS_corridors_stairs_doors_1560.jpg: Stairwell landing and 2nd/3rd Deck VCT residential corridors with slate-blue frames, numbered oak bedroom doors & EXIT signs (232 KB)
- audit/massing_house_301836568_0fbca0e/second_pass/sources/INT-BASEMENT-SCHOLARSHIP_dan_stillson_oneill_1560.jpg: 1F G-SW Scholarship Room window view and excluded below-grade Basement Bar Room & Dance Floor (264 KB)

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301836568_0fbca0e\refs\scratch_validate_interior.py` -> `ALL 29 SOURCES & JSON FILES VALID; 10 new JPEGs 137-460 KB (all <= 2 MB); 0 missing hashes`
- 4-level occupied program & finished-area cross-check: Basement (~473 m2) + First Deck (~455 m2 enclosed) + Second Deck (~473 m2) + Third Deck (~345 m2) = ~1,746 m2 (18,790 sq ft), matching Tippecanoe County Assessor `FinishLivingArea = 18,680 sq ft` (`1,735.4 m2`) within 0.6%
- Public floor-plan & ownership check: Tippecanoe `Parcels2` (`OBJECTID 8626601`, `mdeededOwner = "SIGMA PI CHAPTER HOUSE OF PURDUE UNIVERSITY"`, `Class 699`), `TippecanoeCountyIN_WFS/MapServer/76` (`Permits` null), and Purdue GIS `FID 776` (`Building #6976`, `PU_Occupie = "N"`) confirm no public CAD floor plans or BEP maps exist
- Lilly Hall photo disambiguation (`D8`): extracted native `1911x969 px` JPEG from `etadata2005.pdf` p. 1 and matched green Verde Antique marble columns, checkerboard terrazzo, stainless rail, and ACE caption to Lilly Hall of Life Sciences (preventing misattribution to Sigma Pi's 1912 foyer)
- 360-degree First-Deck spatial & window lock: registered 1912 West Foyer + Oak Stair (`Zone W2`), Formal Living Room (`CH-1` `(-432.6, -156.1)` copper-hooded hearth + 3-sash leaded interior window + `G-NW` 6-window bay/loggia alcove), Billiards Lounge (`G-WC` 4-light bay + `Zone W4` French doors + `0.52 m` `Y = -164.80 m` wall step), 1989 SW Purple Lobby + Golden-Oak Stair, `G-SW` Scholarship Room, `112 m2` SE Dining Hall (`F-E2` & `F-S3` 2-light windows + `F-S2` Courtyard `EXIT`), and NE Stainless Commercial Kitchen (`CH-2` stack), plus `PURDUE-OCH-SOSP` (`ocpjv0sz75`) `10 x 12 ft` single-room standard and `INT-UPPER-DECKS` 2F/3F corridors

Unverified:
- Exact architectural partition coordinates for private `2F` and `3F` student bedrooms and communal tiled bathrooms (`no public floor plan exists; bounded to 10x12 ft single-room module aligned strictly to exterior window/dormer piers`)
- Exact millimeter thickness of wood floor joists (`constrained to 0.27-0.30 m inside exterior jetty/spandrel bands with full cutouts at Zone W2 and Zone W4 stepped stairwells`)
- Post-2006 cosmetic interior paint, carpet, or sofa replacements after the 2004-2006 chapter photo sets (`2026 Purdue Off-Campus Housing listing ocpjv0sz75 confirms unchanged private 10x12 ft single-room, shared-bath, laundry, A/C, and meal-plan program`)

Skipped (out of scope):
- Editing `.blend` assets, builder scripts, or shared repository files, and launching Blender (`SESSION_2026-12-08.md` §C)
- Modeling below-grade Basement Bar Room, Dance Floor, Laundry, and Furnaces below `z = 0.00 m` (`documented in interior_layout.md §1.2 and excluded per AGENT_BRIEF.md §1.5 sp_render.py ground-plane rule`)

Concerns:
- Stairwell slab-cut hazard: `Zone W2` stepped window 4 (`z = 5.45..6.40 m`) and `Zone W4` stepped windows 3-4 (`z = 5.65..7.25 m`) cross the nominal `2F`/`3F` ceiling-slab elevations; the builder must cut open stairwell voids (`X = -438.68..-435.4, Y = -153.4..-157.2 m` and `X = -438.58..-435.2, Y = -167.4..-170.8 m`) through both upper slabs as specified in `interior_layout.md` §1.1.
```
