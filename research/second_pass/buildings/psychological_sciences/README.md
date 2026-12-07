# Psychological Sciences Building — exterior research

**Queue rank:** 24 · **stable ID:** `psychological_sciences` · **model owner:** Unassigned
**Asset:** `modular/buildings/psychological_sciences.blend`
**Pass status:** Focused exterior research saved with substantial face, opening, connection, roof, and height gaps; no modeling or model-readiness claim. **Second pass (2026-12-07, Rossen, exterior-only):** new registered sources, LiDAR heights and an opening schedule are at the end of this file; they supersede the V2-based facade notes.

## Identity, levels, and Peirce Hall connection

Purdue identifies this as Psychological Sciences (PSYC), 703 3rd Street. The Purdue Archives subject record says the building was constructed from 1978 to 1983 and connected to the north end of Peirce Hall. A Purdue timeline places completion in 1980. The records overlap on the construction period but differ on the completion milestone; the specific opening/occupancy date remains unconfirmed.

The current Purdue Office of Emergency Preparedness plan (revision 2026-04-06) calls PSYC **four stories plus a basement**. It says the first floor has two wings, floors two and three are one wing, and the fourth floor is a locked animal-research facility. There are two stairwells, one east and one central; the eastern one has a fire chimney at its top. Fire doors connect to Peirce Hall on floors two and three. This is the strongest current level/connection description found in this pass.

Cached and newly queried Purdue GIS FID 239 both list `NUM_LEVELS=5` and `CountOfFLO=5`. Those counts are consistent with the OEP description if the basement is counted as a level. The existing detailed asset instead contains five modeled above-grade levels; that extra above-grade floor is not supported by the current OEP plan and should be resolved before a later modeling revision. The GIS floorplan attribute points to an inaccessible campus `G:\GIS\web_pages\html_pages\PSYC.html` file. No publicly viewable as-built floor/elevation plan was found.

## Current footprint and dimensional conflicts

The live Purdue GIS query retrieved 2026-10-30 returns FID 239, `BLDG_ABBR=PSYC`, occupied primary layer, and the address above. Its closed WGS84 polygon has 37 entries including the closing coordinate. Under the project’s documented local campus transform it spans approximately **77.72 m east–west by 48.69 m north–south**, with a ring area of **2,161.16 m²** and perimeter **265.13 m**. These are computations from the cached/live coordinate ring, not surveyed wall dimensions.

The same record reports `Shape__Area=3,735.78` and `Shape__Length=348.44`, labelled esri metres in the service metadata. Those stored summary fields differ materially from measurements of the coordinate ring under the project transform (about 73% larger area and 31% longer perimeter); the summary measurement basis is unresolved. Retain both raw and calculated values. The complete live feature is retained at `sources/live_feature_239_2026-10-30.geojson`; the earlier asset-audit copy is `audit/new_psyc/raw_feature_239.geojson`.

The source-massing bounds in `modular/manifest.json` match the transformed GIS polygon bounds. The active detailed asset’s manifest bounds extend about **2.6 m south** and about **0.3 m beyond the ring at the other three outer bounds**. Those differences may include modeled projections, but the audit did not register the detailed walls to the footprint or establish which projections exist on the real building. Preserve this as a discrepancy; the source model is not exterior evidence.

The GIS row has `Extrution=26` and level-elevation fields including `F02=9.3`, `F03=26.2`, and `R=36.7`, while `F01`, `F04`, and `F05` are zero. The snapshot does not establish units, vertical datum, or the meaning of incomplete fields. The previous asset used an inherited 15 m shell estimate and reaches 16.09 m with roof equipment. Neither height is independently surveyed. Do not infer floor-to-floor or roof elevations from these values without resolving the field semantics.

## Inspected exterior evidence

The following source IDs are stable in [`sources/second_pass_source_register.json`](sources/second_pass_source_register.json). Original photos are retained at full supplied resolution with EXIF and SHA-256 records.

| View ID / source | Observations supported | Limits |
| --- | --- | --- |
| **PSYC-V1** — Mickrine, Wikimedia Commons, “Psychological Sciences Building Door,” captured 2014-04-01 16:25:52 (iPhone 4S) | Close exterior glazing with large white applied building lettering; dark/reddish brick appears beside it. | Tight reflection-heavy image; it does not clearly resolve the leaf/frame, recess depth, threshold, canopy, or wall-to-door joint. Camera position/bearing and GPS are absent. The “Door” filename alone is not evidence of the complete entrance assembly. |
| **PSYC-V2** — Mickrine, Wikimedia Commons, “Purdue Psychological Sciences Sign,” captured 2014-04-01 16:31:42 (iPhone 4S) | Building name is confirmed. An oblique corner view shows red/brown brick, pale projecting vertical frame/piers and horizontal bands, and repeated rectangular multi-light window groups across visible upper and lower wall zones. The building has multiple adjoining wall runs rather than one uninterrupted flat front. | Freestanding sign blocks part of the facade; trees and perspective hide lower/window runs. Photo bearing is unregistered and no GPS is present; do not label these as north/east/south/west. Counts, frame depth, material identity and dimensions cannot be read reliably. EXIF orientation rotates the original portrait file for display. |
| **PSYC-ORT-1** — Esri World Imagery, north-up extract, `sources/current_world_imagery.jpg` | Confirms the stepped/winged plan, several low-slope-looking roof areas, a raised central roof zone and visible rooftop equipment. It helps distinguish the PSYC ring from adjoining campus roofs and contextualizes the Peirce Hall interface. | Service imagery capture date is not exposed. Aerial resolution, trees and shadows prevent current facade counts, exact roof equipment identification, roof-edge profile, heights or connector ownership. It is not a vertical survey. Extent and attribution are retained in the source register. |
| **PSYC-GIS-1** — live Purdue campus GIS FID 239, retrieved 2026-10-30 | Current official name/code, address, occupied-primary classification, polygon and five-level count. | Stored area/perimeter disagree with direct ring calculations; level units/vertical datum and the undocumented `PSYC.html` plan remain unresolved. |
| **PSYC-ARCH-1** — Purdue Archives and Special Collections records | The corporate history record supports 1978–1983 construction and north-end connection to Peirce. UA 62 photo finding aid lists a Psychology Building contact sheet (Box 90, folder 10, Aug 1980), another “view from new Psych building” set (folder 15, Mar 1981), and a Psychology Building set (folder 27, Sep 1982). A Purdue News Service photo index separately lists “New psychology Building” (MSP 19.004.084, June 1981, one photo). | These 1980–1982 contact sheets/negative records were not available as image files in this pass; they remain high-value archive retrieval leads, not inspected photos. The series PDF was search-indexed but returned 403 on direct open. |

### Partial facade schedule and construction brief

- **(Superseded 2026-12-07: the wall behind the sign is Peirce Hall, not PSYC. See "Second pass, 2026-12-07" below and D1.)** **Facade family visible in PSYC-V2, compass side unknown:** red/brown brick wall fields separated by pale projecting vertical piers/frames, with pale horizontal bands/sills and repeated rectangular multi-light window groups. The photograph establishes the vocabulary and layered relief, but the visible crop cannot support a full bay sequence or count. Do not apply a single count to all faces.
- **Window treatment:** visible openings are rectangular, vertically proportioned and divided into multiple lights; their exact sash/mullion pattern, reveal depth, floor-specific alignment and infilled/service exceptions are unresolved. The upper and lower runs are partly visible, but the image does not identify the story level because the full building is not shown in a registered elevation.
- **Entrance:** PSYC-V1 records lettering on exterior glazing, not a measured entrance. The prior audit’s recessed entrance/canopy wording is model-side interpretation until a view shows the whole opening and its relationship to steps, landings and facade bays.
- **Massing/connection:** GIS and PSYC-ORT-1 show a stepped, multi-wing footprint. The OEP page independently distinguishes two first-floor wings from one upper wing on floors two and three, and identifies two connection doors into Peirce on those levels. Determine the real connecting wall/bridge form, floor 4 interface, and ownership of shared walls before extending facade runs between assets.
- **Roof and stair heads:** overhead imagery shows several roof zones and equipment, but no measured roof plan or equipment schedule. OEP’s east stairwell/fire-chimney note is a source-backed feature to locate; the chimney’s shape, height, materials and visibility are not documented by the inspected images. East and central exterior stair doors/terminations are also unverified.
- **Materials:** brick and pale projecting trim are visible in PSYC-V2; “concrete” or stone identity and exact color remain unverified. The spring photo has hard daylight and bare-branch shadows; the doorway image is highly reflective. No calibrated color target or current finish specification was found.

## Gaps and conflicts to preserve

1. **All face/floor runs:** north, east, south and west are not registered to the 2014 photos; complete opening schedules, corner returns, louvers, basement openings and upper-floor exceptions remain unknown. Obtain a current orientation-registered walkaround with close, medium and distant views, including long-facade starts/ends.
2. **Peirce interface:** official records establish connection but not the bridge/door exterior geometry, floor-by-floor width, roof/facade ownership, or whether other connector segments exist. Obtain current corner/connector views and dimensioned records for both assets.
3. **Current vs historic condition:** all direct facade photos inspected date from 2014. Retrieve UA 62 box 90 folders 10, 15 and 27 and MSP 19.004.084, then compare to current views for construction completion and later changes.
4. **Roof/stairs:** no current roof plan or elevated oblique was inspected. Identify roof zones, eaves/parapets, raised mechanical screening, equipment, drainage, east stair fire chimney and central stair head. Determine heights from a surveyed elevation/point cloud with CRS, vertical datum and point-selection method.
5. **Level/height:** use the OEP’s four stories plus basement as current floor-count evidence. Reconcile it with GIS `NUM_LEVELS=5`, partial level fields and the asset’s five above-grade floors; obtain an as-built section/elevation before changing elevations.
6. **Footprint/detail bounds:** resolve stored GIS shape summaries versus its ring and overlay the detailed asset against the ring. Separate verified attached projections from modeled assumptions; preserve the approximately 2.6 m southward active-asset bound difference until sourced.
7. **Materials/detail:** verify brick bond/color, precast/stone trim identity, window/frame construction, entry glazing/lettering, sill/band profiles, roof membrane and service screens from current close-ups or project specifications.

## Sources consulted

- [Purdue Office of Emergency Preparedness — PSYC](https://www.purdue.edu/operations/emergency-preparedness/psyc/), revision 2026-04-06, retrieved 2026-10-30: four stories plus basement, wing-by-floor use, east and central stairwells, fire chimney, and Peirce connections on floors 2 and 3. Saved raw HTML: `sources/purdue_oep_psyc_2026.html`.
- [Purdue Archives — Psychological Sciences Building corporate record](https://archives.lib.purdue.edu/agents/corporate_entities/707), retrieved 2026-10-30: construction 1978–1983 and connection to the north end of Peirce Hall.
- [Purdue Historical Timeline](https://collections.lib.purdue.edu/timelines/puhistorical), Psychological Sciences Building listed as completed in 1980; milestone wording differs from the Archives construction span.
- [Purdue Archives — UA 62, Series 3 photo finding aid](https://archives.lib.purdue.edu/fa/UA62_Series3.pdf), search-indexed entries for Box 90 folders 10 (Aug 1980), 15 (Mar 1981), and 27 (Sep 1982); direct PDF open returned 403.
- [Purdue Archives — MSP19 News Service finding aid](https://archives.lib.purdue.edu/fa/MSP19_News_Service.pdf), search-indexed record `19.004.084`, “New psychology Building,” June 1981, one photo; image not inspected.
- [Mickrine — Psychological Sciences Building Door](https://commons.wikimedia.org/wiki/File:Psychological_Sciences_Building_Door.JPG), captured 2014-04-01 16:25:52; CC BY-SA 3.0. Original retained as `sources/psych_sciences_door_2014_original.jpg`.
- [Mickrine — Purdue Psychological Sciences Sign](https://commons.wikimedia.org/wiki/File:Purdue_Psychological_Sciences_Sign.JPG), captured 2014-04-01 16:31:42; CC BY-SA 3.0. Original retained as `sources/psych_sciences_sign_2014_original.jpg`.
- [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), retrieved 2026-10-30; imagery capture date unknown. Attribution and exact extent are retained in `sources/current_world_imagery_provenance.json`.
- [Purdue BuildingShapes feature service](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0), live FID 239 query and earlier project snapshot; raw feature and measurement metadata retained as described above.
- Existing project context only: `audit/new_psyc/RESEARCH.md`, `QA_REPORT.md`, `evidence.json`, and `modular/manifest.json`. They identify past interpretations and asset bounds, not independent proof of real facade geometry.

## Research-only disposition

Focused exterior pass complete with major face, connector, opening, roof, and height gaps retained. No building geometry, master Blender file, placement, owner assignment, or grade was changed. The existing five-above-grade-level asset interpretation is specifically unverified against Purdue’s current four-stories-plus-basement record.


## Second pass, 2026-12-07 (Rossen next30, exterior-only): findings that supersede parts above

Exterior-only mode (batch brief section 1.6). Source ids are in `audit/psychological_sciences/second_pass/reference_index.json`; reasoning on every conflict is in `research/second_pass/buildings/psychological_sciences/discrepancy_checklist.md` (D1-D13; synced to `audit/psychological_sciences/second_pass/discrepancy_checklist.md`), viewpoint cameras in `viewpoint_log.json`, and source coverage per face in `coverage_matrix.md`.

### Superseded statements

- **PSYC-V2 "facade family" (Partial facade schedule, first bullet, and the V2 table row):** superseded. The red-brick wall with white multi-light punched windows behind the 2014 sign belongs to **Peirce Hall** (west facade), not PSYC. The same 9-bay Peirce west facade appears in the Purdue Events place photo of Peirce (`PEIRCE-P1`) and in the department's `building1.jpg` (`k7_001` / `w006` / `w027`). V2 is kept only as identity evidence. However, the **far-left background (`px 0..176`) of full-size `PEIRCE-P1` (`750x499`)** directly shows PSYC's Stem West face, Main-block West brick face, and 4th-floor West & South-over-Stem brick walls (see D1).
- **"No registered facade photos" / "all direct facade photos date from 2014":** superseded by 2022 Purdue Events high-clarity daylight photos (`EVENTS-PSYC-2022` East face `750x563`; `PEIRCE-P1` background Stem-West/F4 `750x499`) and five 1995-2003 Wayback department/SLA images (`w004`, `w001`, `s7_001`, `k7_005`, `k7_006`).
- **r01 "wide + narrow glass panes" and "4.06 m F1 brick height":** superseded by `EVENTS-PSYC-2022` and `PEIRCE-P1` (D2, D4). Across all 3-storey precast faces (E, Stem-W, N, S), F1 brick rises only to **`z ~ 2.65 m`** (overhung ~0.15 m by the precast spandrel), and the two upper rows consist of **narrow dark-bronze-framed windows (`~0.68 m` outer sloped-sill recess, `~0.54 m` glass) alternating on a `3.26 m` (`10 ft 8 in`) center-to-center module with wide (`~2.10 m`) BLANK RECESSED PRECAST COFFERS** (not wide glass panes).
- **Heights "not independently surveyed":** superseded by Indiana 3DEP LiDAR 2018 (below).

### New exterior evidence (all public; 2001-2025 aerials/orthos + 2022 Localist + 2014 Commons + 1995-2003 Wayback + 2018 LiDAR + OSM)

| Id | Source | What it shows | Face assignment |
| --- | --- | --- | --- |
| EVENTS-PSYC-2022 | `events.purdue.edu/psychological_sciences_building` (photo 40481264198442, 2022-07-12, `750x563`) | Full Main-block E face from east service drive: F1 brick to `z~2.65 m` (1 narrow window + utility box), proud precast overhang, two-tone vertical precast strips on `3.26 m` module with 6 narrow bronze-framed windows + 5 wide (`2.10 m`) + 2 end (`1.35 m` S, `0.65 m` N) blank recessed precast coffers per row, brick NE strip S corner with 3-course dark band + gooseneck roof ladder, and top ~0.8 m of buff-precast F4 E wall + silver metal coping cap. | Main-block E face, NE strip S corner, F4 E cap (verified, 2-D fit RMS `0.42 px`, D2/D4) |
| PEIRCE-P1 (750px) | `events.purdue.edu/peirce_hall` (photo 40102458412925, 2022-05-30, `750x499`, left bg `px 0..176`) | Looking due east (`~88 deg`) past Peirce Hall W face (locked by Bell Tower spire at `px 165`): PSYC Stem W face (`x~-13.0`) has `~2.65 m` brick F1 + buff precast F2/F3 with the same 2-row narrow-window + wide-blank-coffer system (3 windows + 3 coffers visible/row); Main-block W (`y>-6.5`) is full-height brick; F4 W (`x~-13.3`) and S-over-stem (`y~-8.0`) are red-brown brick to metal coping with a roof-door hood/louver. | Stem W, Main-block W (south), F4 W & S-over-stem (verified, D1/D2/D3) |
| EARCH-2617 (+ 2618) | Purdue e-Archives `pbuildings/2617` & `2618` (Dave Umberger, 2007-10-30, `2400x1503`, SSW oblique) | Full South courtyard face (`x=-2.0..35.36`): **11 narrow dark windows + 10 wide (`2.10 m`) + 2 end blank recessed precast coffers/row** at exact `19.1 px = 3.26 m` spacing, over `2.65 m` brick F1 with aligned F1 slots; **F4 two-material split** (smooth buff-precast East wing `x~-3.5..28.5` with dark S double-door/louver at `x~+6.5 m` vs red-brick West/over-Stem bar `x~-13.3..-3.5` with orange S roof door at `x~-11 m`); red-brick Penthouse (`z~20.4 m`); brick NE strip S face. | Main-block S courtyard, F4 S & W, Penthouse S/W, NE strip S, Stem (verified, D2/D3) |
| EARCH-2621 (+ 2622, 2613) | Purdue e-Archives `pbuildings/2621` (2007-10-30 ENE), `2622` (2001-10-17 `3594x5544` NE), `2613` (2007-10-30 NNW) | Main-block E (6 windows/row), NE brick strip (windowless E, **2 recessed N stair windows**, sloped roof hood, W bulkhead door + 2 gooseneck vents), Main-block N precast rows, **F4 E & N buff-precast walls (`x=-3.5..28.5, y~19.2`) stepping `~1.5 m` north into F4 W red-brick bar (`x=-13.3..-3.5, y~20.8`)**, brick Penthouse, and buff-precast Stem E upper row. | E, NE strip E/N/roof, N, F4 N/E, Penthouse N/E, Stem E (verified, D2/D3/D9/D12) |
| IND-ORT-2023 | IndianaMap Current Imagery (`0.0762 m/px` 3-in leaf-off orthophoto, 2022-2025) | West wing `2x4` roof-drain crickets, symmetric 1-storey W/E Stem vestibules, Stem S parapet at Peirce roof, F4 `1.5 m` north step, courtyard canopy (`x~-2..7`), and 3rd-St parking/median island reflected in `PSYC-V1`. | Roof, vestibules, site context (verified) |
| PSYC-V1 | Commons `Psychological_Sciences_Building_Door.JPG` (2014-04-01 16:25:52) | **Registered to North Main Entrance (`x~-8.0, y~24.1`), west glass panel**: reflects Hovde Hall's two stepped 4-storey red-tile-roofed wings (`+57,+126`, NNE `~25 deg`) across 3rd-St angled parking & sign island; shows `"Psychological / Sciences / Building"` + gold slash, dark bronze frame, and recessed W brick jamb. | North main entrance (verified, D8) |
| w004, w001, k7_006, k7_005, s7_001 | Wayback `psych.purdue.edu` & `sla.purdue.edu` (1995-2003) | North face east oblique (`w004`: F1 slots, proud precast overhang, 2 lanterns, NE banded brick pier), North west end (`w001`, `k7_006`: precast coffer/window rows + F4 W brick bar flush at NW corner + main entrance glimpse), N schematic (`k7_005`: 12 narrow black windows + 13 grey coffers/row), WSW view (`s7_001`: 1-storey W wing + `0.7 m` precast fascia + brick main W). | N and W elevations (verified) |
| LIDAR-2018, OSM, BOT-1980 | Indiana 3DEP LiDAR 2018; OSM entrance nodes; Purdue BOT Minutes 1980-11-21 (`bot/4268`) | Surveyed deck/coping heights & edges; 4 entrance coordinates; 1980 renaming from "Classroom-Office-Laboratory Building" to PSYC. | Roofs, entrances, chronology |

Rejected as PSYC geometry: PSYC-V2 background, PEIRCE-P1 center foreground (`px 176..595`), `k7_001` / `w006` / `w027` and `w036` (all Peirce Hall, D1).

### Heights & plan extents (LiDAR 2018 + 2001/2007/2023 aerials, ground `z0 = 189.80 m`; measured, +-0.2 m)

| Part | Plan extent (local m) | Cladding | Deck | Parapet / coping |
| --- | --- | --- | ---: | ---: |
| West wing (1 storey) | `x -38.86..-12.2, y -6.67..20.93` | Red-brown brick + `0.70 m` buff precast fascia | 4.4 m | ~4.95 m (metal cap; `2x4` roof drain crickets) |
| SW bump | `x -38.86..-31.8, y -3.2..0.97` | Red-brown brick + `0.70 m` buff precast fascia | ~4.8 m | 5.3-5.4 m |
| Main block (3 storeys) | `x -13.0..35.4, y -3.32..24.12` | Brick F1 (`0..2.65 m`) + buff precast (`2.65..13.2 m`); W face full brick | 12.6 m | 13.15-13.25 m (silver metal cap) |
| Stem to Peirce (3 storeys) | `x -13.0..-2.0` (LiDAR) / `-3.9` (GIS), `y -24.3..-3.3` | Brick F1 (`0..2.65 m`) + buff precast F2/F3 | 12.6 m | 13.1-13.3 m |
| NE strip (east stair/mech) | `x 32.38..38.86, y 16.53..20.75` | Full red-brown brick + metal cap | ~16.0 m | ~16.4 m (sloped roof hood + W bulkhead door) |
| **4th floor — West Brick Bar** | `x -13.3..-3.5, y -8.0..20.8` (flush at NW corner) | **Full red-brown brick** + metal cap | 17.0 m | 17.6-17.9 m (S door `x~-11` + hood `x~-7`) |
| **4th floor — East Precast Wing** | `x -3.5..28.5, y 0.0..19.2` (`~1.5 m` S of W brick bar on N) | **Smooth light buff precast** + metal cap | 17.0 m | 17.5 m (dark S double-door/louver `x~+6.5 m`) |
| Penthouse | `x -8.0..-2.0, y -2.0..7.0` | **Full red-brown brick** + metal cap | ~20.0 m | ~20.4 m |
| Stem vestibules (W & E) | W `x -16..-13`, E `x -2..+0.5` (LiDAR) / `-3.9..-1.1` (GIS), `y -22..-16` | Dark-bronze storefronts + dark membrane roof + metal cap | 3.3-3.5 m | ~3.6 m |

### Verified facade module & opening schedule per face and floor (`M` = measured/counted on photo/LiDAR, `E` = system estimate)

**Unified 3-storey precast module (`EVENTS-PSYC-2022` 2-D fit + `EARCH-2617` sub-pixel profile):**
- **F1 brick height:** `z = 0..2.65 m` (~37 modular brick courses); precast spandrel overhangs brick by `~0.12-0.18 m` (casting a crisp dark shadow line).
- **Horizontal bay module:** **`3.26 m` (`10 ft 8 in`) center-to-center**, alternating `~0.91 m` (`3'-0"`) slightly warmer tan window-panel strips (`~0.68 m` outer sloped-sill recess, `~0.54 m` glass in dark bronze frame, `~0.35 m` reveal depth) and `~2.35 m` (`7'-8"`) cooler light buff-grey spandrel strips housing **blank recessed precast coffers** (`~2.10 m` wide, `~0.30-0.35 m` deep).
- **Upper row vertical bands (rel. `z0`):** **F2** sloped-sill outer recess `4.83-6.56 m` (glass sill `~5.06 m`); **F3** outer recess `8.99-10.72 m` (glass sill `~9.24 m`, frame head `~10.70 m`); silver metal coping cap `13.15-13.25 m`.

| Face | F1 (`z 0..2.65 m` brick) | F2 & F3 (`z 2.65..13.2 m` precast) | Above (`z > 13.2 m`) | Status |
| --- | --- | --- | --- | --- |
| **Main block E (`19.86 m`)** | 1 narrow window `0.48 x 1.28 m` (`s=18.5 m`) + utility box (`s=19.45 m`); ~4-5 slots behind shrubs (E) | **6 narrow windows/row** (`s = 2.22, 5.36, 8.64, 12.00, 15.30, 18.53 m` from SE) + **5 wide (`2.10 m`) blank coffers** + S partial (`1.35 m`) + N narrow (`0.65 m`) coffer | Buff-precast F4 E (`x~28.5`) + gooseneck ladder at NE strip | **M (`EVENTS-PSYC-2022`, `EARCH-2621`)** |
| **Main block S (`37.4 m` E of Stem)** | Narrow brick slots (`~0.5 x 1.3 m`) aligned on `3.26 m` centers (4 visible at `W3-W6`; E half behind Coulter roof) | **11 narrow windows/row** (`x ~ +0.2, 3.4, 6.7, 10.0, 13.2, 16.5, 19.8, 23.0, 26.3, 29.5, 32.8 m`) + **10 wide (`2.10 m`) blank coffers** + W partial + E narrow (`0.85 m`) coffer | Buff-precast F4 S (`y~0`, dark door/louver at `x~+6.5 m`) | **M (`EARCH-2617`, `EARCH-2618`)** |
| **Main block N (`43.0 m`)** | ~11-12 narrow brick slots + recessed dark-bronze **Main Entrance at `x=-8.0`** with `"Psychological Sciences Building"` + gold slash (`PSYC-V1`) | **12 narrow windows + 13 blank recessed coffers/row** (`3.26 m` module; `k7_005`, `w001`, `k7_006`, `EARCH-2621`); 2 bronze lanterns wholly on precast (`z ~ 3.1-3.9 m`) | West brick bar (`x -13.3..-3.5, y~20.8`) + East precast wing (`x -3.5..28.5, y~19.2`) | **M (`w001`, `w004`, `k7_006`, `PSYC-V1`, `EARCH-2621`)** |
| **NE corner + NE strip** | Banded brick + NE door (`x=32.38`, E); 3-course dark band at `2.65 m` on S corner | **2 recessed stair windows on N face** (`EARCH-2621`, `k7_005`); windowless brick E & S faces | Brick to `16.4 m` + sloped roof hood + W bulkhead door + 2 gooseneck vents | **M (`EARCH-2621`, `EARCH-2622`, `EVENTS-PSYC-2022`)** |
| **Stem W (`~17.8 m`)** | Brick base to `2.65 m` (1 slot visible N of shrub) + 1-storey W vestibule (`z~3.4 m`) | **Buff precast 2-row narrow windows + wide blank coffers** (`3` windows + `3` coffers visible N of `y~-18`; `5` windows/row total) | Brick F4 S-over-Stem (`y~-8.0`, orange door `x~-11` + hood `x~-7`) | **M (`PEIRCE-P1`, `EARCH-2617`)** |
| **Stem E (`~21.0 m`)** | Brick base + 1-storey E vestibule (`z~3.4 m`) + slots (E) | **Buff precast 2-row narrow windows + wide blank coffers** (upper precast row verified in `EARCH-2621`; ~5-6 windows/row) | Brick F4 E-over-Stem (`x~-2.0, y -8..0`) | **M (material/upper), E (lower count)** |
| **Stem S (`y -21.5..-24.3`)** | Interior party wall to Peirce Hall | F2-F3 fire-door link to Peirce; windowless buff-precast parapet above Peirce's `~11.5 m` roof | n/a | **M (`EARCH-2617`, `IND-ORT-2023`, `OEP-2026`)** |
| **Main block W (`y > -6.5`)** | Behind 1-storey W wing | **Windowless red-brown brick** | Brick F4 W flush (`x~-13.3`) | **M (`PEIRCE-P1`, `EARCH-2617`, `s7_001`)** |
| **West wing + SW bump (1 storey)** | Red-brown brick + `0.70 m` buff precast fascia (`s7_001`); `2x4` roof drain crickets (`IND-ORT-2023`); F1 slots E | n/a | n/a | **M (massing/fascia/roof), E (slots)** |

### Materials and colours (2022/2014/2007 daylight photos, D10)

- **Two-tone architectural precast (`EVENTS-PSYC-2022`, `EARCH-2617/2621`):** wide coffer strips & F4 East wing cool light buff-grey (`overcast sRGB 185-190`, recommended linear `~0.48, 0.45, 0.40`); narrow `0.91 m` window strips ~3-5% warmer/darker tan (`linear ~0.44, 0.40, 0.35`).
- **Brick (`EVENTS-PSYC-2022`, `PSYC-V1`, `EARCH-2622`):** subdued dark umber/brown-red modular brick (`linear ~0.15, 0.062, 0.054`, less pink/saturated than `r01`) with light grey-buff mortar.
- **Window frames & storefronts (`EVENTS-PSYC-2022`, `PSYC-V1`):** always dark bronze / charcoal anodized aluminium (`linear ~0.04, 0.035, 0.03`; 1999 GIF white pixels were sunlit precast sills/nibs, never white mullions). **Glass:** dark neutral-grey reflective insulated glass (`roughness ~0.04`, opaque/dark-backed so interior slabs never show through).

### Remaining minor uncertainties (exterior)

1. Ground-level F1 slot counts where occluded by shrubs, trees, or neighboring roofs (West wing N/W/S, East half of South courtyard F1, lower Stem East) and exact mullion/leaf subdivisions of the recessed North and Vestibule doors remain bounded architectural estimates (street-level public photography on 3rd St / courtyard yielded 0 hits in Commons, Flickr, KartaView; Mapillary requires an API token).
2. Original 1978-1983 architect/contractor name and physical 1980-1982 negative/contact-sheet folders (`UA 62 Box 90`; `MSP 19.004.084`) are not digitised online.

