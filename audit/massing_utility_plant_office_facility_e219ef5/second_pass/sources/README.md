# Verification Sources — Utility Plant Office Facility (`massing_utility_plant_office_facility_e219ef5`)

## Saved Visual & GIS Verification Files
1. **`esri_world_imagery_z19.png`** — 3×3 stitched Zoom-19 Esri World Imagery orthophoto tile mosaic centered on `(40.4179244, -86.9124483)` (`0.227 m/px` native tile resolution).
2. **`esri_closeup_clean.png`** — Clean zoomed aerial orthophoto of UPOF (`0.091 m/px`) confirming:
   - Bright cool-white / galvanized standing-seam metal roof with continuous east-west standing seams.
   - Trapezoidal north-cast shadow (`11.0 m` at west edge → `13.0 m` at east edge), proving a west-sloping monoslope roof matching Purdue GIS `R = 32.5 ft` (`9.91 m`) east ridge / `~8.25 m` west eave.
   - Projecting 1-story bright-roofed East Entry Pavilion (`~3.0 m × 6.7 m`, `~5.1 m` north shadow → `~3.85–4.10 m` roof height).
   - Northeast concrete terrace/ramp and ADA accessible parking stall directly north of the East Entry Pavilion.
   - Straight concrete sidewalks connecting to the South entrance (leading straight to the crosswalk into Walter W. Wade Utility Plant) and West entrance (leading to the staff parking lot).
3. **`esri_bounds_overlay.png`** — Comparison of `manifest.json` `bounds_world_m` (yellow box) vs. first-pass shifted baseline polygon re-centered onto campus world coordinates (cyan).
4. **`esri_osm_exact_overlay.png`** — Exact pixel-accurate overlay of OSM Way `301832277` (green polygon) and `manifest.json` `bounds_world_m` (yellow rectangle) over Esri z19 aerial imagery, verifying sub-5cm footprint alignment.
5. **`esri_context_z18.png`** — Wider Zoom-18 campus district context showing UPOF directly north of Walter W. Wade Utility Plant (`WADE`, twin smokestacks casting shadows across the UPOF south lawn) and west of Purdue's brick-and-metal Chiller Plant.

## Primary Authoritative Data Sources
- **Purdue BuildingShapes ArcGIS Service (`FID 296`)** via `research/second_pass/shared/official_location_matches.json`:
  - `BLDG_ABBR = "UPOF"`, `BUILDING_N = "Utility Plant Office Facility"`, `BUILDING_1 = "1384"`, `ADDRESS = "419 S Grant Street"`, `BUILT = 2000`, `OCCUPIED = 2001`, `NUM_LEVELS = 2`, `F01 = 0`, `F02 = 13.3 ft (4.054 m)`, `R = 32.5 ft (9.906 m)`.
- **OpenStreetMap Way `301832277`** (fetched live via `api.openstreetmap.org/api/0.6/map`):
  - Exact source polygon for `manifest.json` `bounds_world_m: [[95.5476, 116.7672], [-1064.2407, -1040.1006], [0.0, 16.0]]`.
- **Purdue Office of Emergency Preparedness (OEP) Building Emergency Plan (BEP)** & Purdue Physical Facilities Public Notices:
  - Confirms 2 floors, no elevator, East main entrance, Southwest Floor 1 restrooms, Room 102 pre-bid/conference room, Building Deputy Office 100.07, open cubicle offices, and Floor 2 Utility Engineering / BAS (Building Automation Systems) operations.

## Ground-Level Photo Reference Status (review_r02 F08) — honest disclosure
No ground-level (street-level / site-visit) photographs of UPOF could be legally obtained for this revision: Google Street View and similar viewers are not downloadable under their terms, Purdue's public pages carry no UPOF exterior or interior photos, and no openly licensed (Wikimedia Commons / Flickr CC) photo of 419 S. Grant St. exists. Scraping or screenshot-harvesting restricted imagery was deliberately **not** done. The exterior and interior therefore remain evidence-driven *reconstructions*, not photo-matched:
- **Footprint, orientation, height, roof form** — OSM Way `301832277`, Purdue GIS `FID 296` (`F02 = 13.3 ft`, `R = 32.5 ft`) and the Esri z19 aerial shadow geometry (files above).
- **Program and room names/numbers** — Purdue OEP Building Emergency Plan (2 floors, no elevator, east main entrance, SW restrooms, Room 102, Deputy Office 100.07, BAS/Utility Engineering on F2).
- **Typical-detail choices** (meter/disconnect, Knox box, wall-pack lights, louvers, wainscot, hydration station, extinguishers, evacuation-map frames, ADA plates) follow standard code-required items for a 2000-built two-story institutional office/utility building; they are plausible, not claimed as photographed. Any future photo evidence should replace these.
- r03 adds these ground-level service details on the main facades and varies interior finishes/art/furniture per room to address the "simple facade / uniform interior" findings (F04, F07).
