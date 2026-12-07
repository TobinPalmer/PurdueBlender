# Stewart Center — second-pass research dossier

**Queue rank:** 16 · **Stable building ID:** stewart_center · **Owner:** Rossen · **Asset:** `modular/buildings/stewart_center.blend` (collection `Asset_stewart_center`)

**Second-pass research (Rossen next30 batch, 2026-12-07).** This section supersedes the 2026-10-30 pass (kept below as "Earlier research pass") wherever they conflict. The earlier pass had no oriented south, north or east views, no roof data and an unregistered portico photo. This pass adds:

- **Archival photographs (1955–1958, Purdue e-Archives).** A near-orthographic south elevation (ea_1332), an aerial of the south and SE faces (ea_1348), and close views of the south face (ea_1328, ea_1321, ea_1339).
- **West-face photographs.** Eleven archival views of the west face and entrance (ea_1323–1338).
- **A recent drone photograph** of the west face (pced_stew_clean).
- **1958 drawings.** Attic plan, second-floor plan and a longitudinal section (ea_1945–1947).
- **The 1913 University Library.** Eight photos (ea_lib_*); it survives as the NE block.
- **Measured roof and heights.** 2017 Indiana statewide LiDAR (USGS 3DEP EPT).
- **Floor plans.** The five posted Purdue Memorial Union floor plans (basement to third floor).
- **Interior photographs** of the Loeb Playhouse, Fowler Hall, the West Foyer mural, the corridors and lounges, the Welcome Center, Admissions and the renovated Theatre.

Every source is listed in `audit/stewart_center/second_pass/reference_index.json` (70 entries), with snapshots in `audit/stewart_center/second_pass/sources/`. The interior is covered in `interior_layout.md` in this folder. Coverage is in `coverage_matrix.md`, viewpoints in `viewpoint_log.json`, and conflicts with the first-pass asset in `discrepancy_checklist.md`.

Values marked **(M)** are measured: LiDAR, footprint, or a plan registered to the footprint. Values marked **(P)** are read from photographs by proportion against measured spans (about ±0.3 m on the south face, ±0.5–1 m elsewhere). Values marked **(E)** are estimates.

## 1. Frame, footprint, identity

- **Local frame:** metres, +X east, +Y north. The origin is the manifest placement origin, campus XY (91.04999828338623, −253.375). Local z = 0 is the 2017 LiDAR ground median around the building, 188.52 m NAVD88 **(M)**.
- **Footprint:** Purdue campus GIS OBJECTID 615 (54 vertices; same complex as FID 262, IoU 0.985 from the earlier pass). In local coordinates, anticlockwise from the NE block's NW corner:

  (12.33,20.5) (12.75,31.66) (26.9,31.68) (26.9,30.25) (30.14,30.23) (30.14,34.37) (34.27,34.36) (34.27,36.35) (41.83,36.33) (41.83,33.86) (35.01,33.87) (34.95,30.23) (36.8,30.34) (36.8,31.78) (51.0,31.76) (50.96,9.44) (49.63,9.45) (49.6,−2.64) (51.28,−2.64) (51.27,−5.82) (51.66,−5.79) (51.65,−14.58) (51.1,−14.69) (51.3,−19.04) (60.11,−19.06) (60.12,−24.27) (64.01,−24.27) (64.27,−34.18) (60.37,−34.18) (60.39,−46.24) (40.15,−46.37) (40.16,−49.53) (25.12,−49.62) (25.11,−46.46) (−28.51,−46.71) (−28.49,−49.9) (−43.4,−49.96) (−43.41,−48.27) (−70.54,−48.36) (−70.66,−12.27) (−73.11,−12.42) (−73.09,−7.73) (−72.09,−7.74) (−72.11,2.7) (−73.08,2.7) (−74.07,6.79) (−74.15,37.24) (−38.82,37.33) (−38.83,42.03) (−24.46,42.06) (−24.45,37.18) (−14.1,37.2) (−14.07,20.59)

- **Orientation:** the ring's long walls run within 0.3° of the local axes. The ring is the wall line at grade **(M, ±0.5 m GIS digitising)**.
- **Identity:** Stewart Center was built 1954–58 as the Memorial Center. It wrapped the 1913 University Library (the NE block) and rebuilt Fowler Hall, and was renamed in 1972.
- **There is no columned portico on any face.** The six-column pedimented portico photo ("P1" in the earlier pass) does not match any face. The evidence against it:
  - the orthographic south elevation ea_1332
  - the 1958 aerial ea_1348
  - all eleven west views
  - the LiDAR roof plan
  - the GIS ring, which has no projection that could hold a portico

  The first-pass "south portico" is therefore removed (see `discrepancy_checklist.md`).

## 2. Massing zones and heights (2017 LiDAR, first-return 0.5 m DSM, 85th percentile, ±0.3 m) (M)

| Zone | Plan extent (local m) | Walls / roof |
| --- | --- | --- |
| A Loeb house block | X −74.15..−38.8, Y 7.2..37.3 | Brick walls to the eave at 13.0, limestone cornice. Red clay-tile hip band rising to a flat deck at 16.0. Hips on the W, N and S sides; on the S side the deck merges with the main block for X −53..−38.8. |
| B Fly tower (Loeb stage house) | X −38.8..−24.5, Y 7.5..42.06 | Plain brick box, flat roof at 23.3–23.6. Roof hatches, a mast and a vent pipe. |
| C Scene shop | X −24.5..−14.1, Y 7.5..37.2 | Flat roof at 9.5 with limestone coping. |
| D North strip and dock | X −14.1..12.3, Y 15.3..20.5 | Flat roof at 5.0. Loading yard at grade to the north. |
| E Main block and south wing | Main block X −57.5..12.3, Y −28..15. South wing X −43.4..60.4, Y −49.96..−19.1. | Brick to the eave at 13.0 with a limestone cornice band (12.6–13.0). Tile hip band about 4 m wide rising to a flat membrane deck at 16.0 (slope about 37°). Two south pavilions with their own hips meeting the deck. Domed roof ventilators on the deck (ea_1348). Penthouse at X −24..8, Y −29..−19, top 20–21. The east edge of the main block (X ≈ 12.5) rises sheer to 16 beside a 1.5–2 m light slot at X 13–14.5. |
| F West wing (Fowler block), West Foyer | X −70.6..−57.5, Y −48.4..7.0; widens to X −44 for Y −48.4..−28 (Fowler Hall) | Flat roofs at 9.5 with a deep limestone coping. The main entrance projection is at X −73.1/−72.1, Y −12.4..6.8. |
| G NE block (1913 University Library, 1933 stacks) | X 12.3..51.0, Y −19.0..31.8 | South range (Y −19..−4.6): eave about 11.5–12, hip band to a deck at 14–15. Two N–S wings (centres X ≈ 19.6 and 43.5, about 9 m wide): eaves 12.5–13, ridges at 16.5–17, hipped north ends with small dormers. Stacks between the wings with a flat roof at 11. Low porch/steps at X 30–42, Y 31.7–36.4 (below 3 m in LiDAR). |
| East vestibule (ring bump) | X 60.1..64.3, Y −34.2..−24.3 | Nothing above 1.5 m in LiDAR. Read as an at-grade entrance landing with steps and rails in front of an east door (E). |

The fly tower top (23.3–23.6 m) exceeds the manifest Z max of 22.5 m. The manifest bound was a first-pass estimate; see the handoff for the manifest update. Plan bounds stay inside the manifest's XY bounds.

## 3. Levels (section ea_1946, PMU plans, photos, LiDAR)

| Level | Local z (m) | Basis |
| --- | --- | --- |
| Basement (PMU "basement") | −7.0 | E; 1958 section shows two levels below the main floor |
| Ground (PMU "ground") | −3.0 | E; fully below grade on all faces (LiDAR ground is flat ±0.5 m; south street side +0.9) |
| First / main (PMU "first") | +1.1 | P; about 6–7 risers up from the west plaza at the entrance (pced_stew_clean, ea_1324, ea_1326); first-floor sills 1.7 on the south face |
| Second | +5.2 | P; hidden behind the dark spandrel band (4.1–6.0) of the tall south bays |
| Third | +9.0 | P; behind the limestone belt course (9.3–9.8); third-floor windows 9.8–11.6 |
| Attic / roof space | +12.6 | P; behind the cornice band; ea_1946 shows the attic under the roof |
| Eave / deck | 13.0 / 16.0 | M |
| West wing, Fowler and scene-shop roofs | 9.5 | M |
| Fly tower roof | 23.3–23.6 | M |

All main-block floors are 3.8–4.1 m apart (section ea_1946 shows roughly equal storeys). The Loeb house and Fowler Hall are full-height rooms. The Loeb house floor rakes from about +1.1 at the rear to about −1.9 at the orchestra pit rail (E; the PMU ground plan marks the house "open to below"). Fowler Hall rakes about 1.2 m towards its west stage (E).

## 4. Opening schedules by face (P unless marked)

### 4.1 South face (ea_1332 near-orthographic, ea_1348 aerial, ea_1328, ea_1321, ea_1339), west to east

1. **Fowler block**, X −70.54..−43.4, wall at Y −48.36. 9.5 m high.
   - Plain brick in three panels between four flat limestone pilasters, about 0.9 m wide, at X ≈ −70.1, −63.4, −49.7 and −43.9.
   - Limestone coping 8.9–9.5, limestone base course 0–0.6.
   - One single service door (about 1.2 × 2.4 m) near the west end at X ≈ −67.
   - **No windows.**
2. **SW pavilion**, X −43.4..−28.5, projecting to Y −49.96. Eave 13.0, own hip roof.
   - Limestone cornice band 12.6–13.0; third-floor group of three 3-light windows (each about 2.2 m wide, 9.8–11.6 m) at X ≈ −39.0, −36.0, −33.0.
   - Belt course 9.3–9.8.
   - **Three tall limestone-framed entrance bays** in a shared surround, X −40.5..−31.4.
     - Each bay is about 2.6 m wide with a 0.45 m stone frame.
     - Upper glazing 4.6–8.1.
     - Light stone spandrel 4.0–4.6.
     - Doors and transom 1.1–4.0.
     - Limestone steps up to the +1.1 landing.
3. **Main section**, X −28.5..25.1, wall at Y −46.6. **Eight bays at 6.65 m centres:** X −24.8, −18.15, −11.5, −4.85, 1.8, 8.45, 15.1, 21.75. The westmost bay is in the pavilion's shadow in ea_1332; it is clear in ea_1348, which shows eight.
   - **Tall window per bay:** 4.4 m wide, four lights, limestone surround 0.35 m. Overall 1.7–8.1.
     - First-floor glazing 1.7–4.1 (two-light vertical division).
     - Dark ribbed metal spandrel 4.1–6.0.
     - Second-floor glazing 6.0–8.1.
     - Limestone sill.
   - **Third-floor window per bay:** 3.2 m wide, **three lights**, 9.8–11.6, limestone surround, aligned over each bay.
   - Belt course 9.3–9.8, cornice band 12.6–13.0, limestone base course 0–0.7.
   - Brick between the bays.
4. **SE pavilion**, X 25.1..40.15, projecting to Y −49.6. Eave 13.0, own hip.
   - Three tall bays in a shared surround, X ≈ 28.5..37.1, with doors, like the SW pavilion. The central door is the south entrance; steps to the walk.
   - Three third-floor 3-light windows above.
5. **East section**, X 40.15..60.4, wall at Y −46.3.
   - Three tall 4-light bays at X ≈ 43.4, 50.0, 56.6. The westmost sits close to the pavilion (ea_1348); it is in the pavilion's shadow in ea_1332, where only two show.
   - Three third-floor 3-light windows above (ea_1348 crop).

### 4.2 East face

1. **South wing east face**, X 60.4, Y −46.24..−34.18.
   - Three tall bays (3 lights, about 2.8 m wide, 1.7–8.1, same spandrel band) at Y ≈ −43.6, −39.9, −36.2.
   - Three third-floor 3-light windows above (ea_1348 crop).
   - Belt course and cornice continue around the corner.
2. **East entrance**, Y −34.2..−24.3, in the X 60.4 wall: a double door in a limestone frame at Y ≈ −29.2 with a transom (E). At-grade landing, three steps and rails in the vestibule bump (E).
3. **South wing north-east end**, X 60.4, Y −24.3..−19.1: one tall window at Y ≈ −21.7 with a third-floor window above (E, continuing the rhythm).
4. **NE block east face** (1913 library), X ≈ 51.0–51.6, Y −19..31.8.
   - 1913 style (ea_lib_777, 774, 776, 1932): red brick, limestone base, belt and sills.
   - Grouped tall windows on two main storeys. Estimated from the photos and the roof divisions: seven window groups on the east wing at about 4.5 m centres (E).
   - Hipped tile roof with small dormers.
   - Trees screen most of this face in all recent imagery.

### 4.3 West face (pced_stew_clean drone photo; ea_1323, 1324, 1326, 1327, 1329, 1330, 1331, 1335, 1336, 1338)

1. **Loeb block west face**, X −74.15, Y 6.8..37.24. Brick to 13.0.
   - Limestone string course at about 8.0.
   - **A row of six small square windows (about 0.9 m) at 10.6–11.5**, centred on the face, at about 3.0 m centres (spacing P/E).
   - Cornice band 12.6–13.0, tile hip band above.
   - At grade: a wide glazed lobby entrance in a limestone frame. About 7 lights, about 10 m wide, 1.1–4.0, centred at Y ≈ 22, with a canopy line (ea_1336, ea_1323).
   - Limestone base course.
2. **Main entrance projection (West Foyer)**, Y −12.42..6.79. End piers at X −73.1; the central part is recessed to X −72.1 (Y −7.74..2.7). Flat roof at 9.5 with a deep limestone coping.
   - **Three very tall limestone-framed bays** in the recessed centre, each 3.0 m outer width with 0.7 m gaps. Bay centres Y −6.1, −2.5, 1.1. Frames are 0.4 m wide and about 0.3 m deep, from 1.1 to 7.7.
   - Each bay holds a mullioned grid of four columns by three rows (4.4–7.3), a decorative metal grille band (3.7–4.4) and double doors with sidelights (1.1–3.7).
   - Limestone stair of six risers across the recess, landing at +1.1, with metal handrails and limestone cheek walls carrying lamp pylons (ea_1331).
   - **A group of three small windows** (about 0.8 × 1.1 m at 2.0–3.1) in the south end pier, and two in the north end pier (ea_1327, 1338, drone photo).
3. **West wing**, X −70.6, Y −48.36..−12.27.
   - **Long blank brick wall**, 9.5 m high, with a deep limestone coping (8.9–9.5) and base course.
   - **One carved limestone relief panel** about 3.0 m wide × 4.2 m tall, centred at Y ≈ −38 (±4 m), z 2.7–6.9 (ea_1327, ea_1338, ea_1335).
   - No windows.
4. **Main block west wall** above the foyer and west wing, set back at X −57.5. Third-floor groups of three small windows (9.8–11.4) at Y ≈ −20, −5 and 2 (ea_1335; counts E). Cornice and tile hip band.
5. **Fly tower west face** above the Loeb deck. Plain brick, a vent pipe, parapet coping (ea_1327 background, ea_1335).

### 4.4 North face (E unless marked: LiDAR heights (M), aerial imagery, 1913 library photos)

- **Loeb block north wall**, Y 37.25. Brick to 13.0 with cornice and hip band (M heights); service doors and a few small windows (E).
- **Fly tower north wall**, Y 42.06. Plain brick, 23.3 m (M); a large loading door at grade (E).
- **Scene shop north wall**, Y 37.2. 9.5 m; a large scenery door (E).
- **Scene shop east wall** (X −14.1, Y 20.6..37.2) and the **north strip** (Y 20.5, 5 m): loading dock doors and a canopy (E). The loading yard is at grade (M).
- **Main block north part** above the strip, Y 15.3: third-floor windows in groups (E).
- **NE block north end**, Y 31.7..36.4:
  - two hipped wing ends, each with paired tall windows on two storeys
  - the stacks' north wall between them, with a grid of small windows (ea_lib_1904 and ea_lib_1908 show the 1933 stacks with many small windows)
  - the low porch and steps at the ring bump X 30–42

## 5. Roof (M: LiDAR and Esri imagery; P: ea_1348)

- **Main block, south wing and Loeb block:** red clay-tile hip bands from the eave at 13.0 to the deck at 16.0, about 4 m wide (slope about 37°).
  - Light grey membrane decks with domed ventilators (ea_1348 shows about 8).
  - Valleys where the pavilion hips meet the main hip band.
  - The Loeb deck and the main deck merge across X −53..−38.8.
- **Fly tower:** flat white membrane, parapet coping, two smoke hatches, a mast near the NW corner, a vent pipe.
- **Penthouse:** brick box X −24..8, Y −29..−19, top about 20.5, with a flat roof and louvres (E).
- **Flat roofs:** the west wing, Fowler block and scene shop (9.5) and the north strip (5.0) are flat with limestone coping.
- **NE block:** hip roofs of red tile; small dormers on the wing ends; flat roof at 11 over the stacks.

## 6. Materials and colours (P from photos; colour from modern photos and the colourised ea_lib_774)

- **Walls:** red-brown face brick in running bond, mid red-brown. The 1958 brick matches the 1913 library brick closely.
- **Trim:** Bedford limestone, warm pale grey. Used for the base course, belt course, cornice band, coping, pilasters, window and door surrounds, the relief panel, steps and cheek walls.
- **Roofs:** red-orange clay tile on the hip bands; light grey membrane on the decks and flat roofs.
- **Windows:** dark bronze or anodised metal frames (they read dark in recent photos; light-painted steel in 1958). Clear glazing. **Dark ribbed metal spandrels** in the tall bays.
- **Entrance:** aluminium/bronze doors with a decorative grille band.
- **Plaza:** concrete paving panels and limestone steps (site, not building).

## 7. Measured vs estimated summary

- **Measured:**
  - footprint, all roof and eave heights, ground levels
  - the south-face bay rhythm (8 + 3 + 3 + 3 bays), read on a near-orthographic elevation scaled to the measured footprint
  - the first-floor plan registration (±1 m)
- **Photo proportion (P):**
  - window and door heights and widths on the south and west faces
  - the west entrance details
  - the Loeb window row and the relief panel
- **Estimated (E):**
  - the north-face and NE-block east-face opening counts
  - the east entrance and landing
  - the below-grade level heights
  - the penthouse detail
  - interior finishes beyond what the photos show

## 8. Remaining uncertainties

- **North and east faces:** no modern photographs found. Trees screen the east side in all aerial imagery, and the north side is the service yard. Openings there are labelled estimates.
- **Present-day windows:** the south-face windows may have been replaced since 1958. The reference photos are 1955–58 except the west drone photo, which matches the 1958 configuration.
- **West-wing relief panel:** its Y position is ±4 m.
- **Light slot:** the slot between the main block and the 1913 library (X 13–14.5) is read from missing or low LiDAR returns and may be a glazed skylight.
- **Loeb rake and Fowler stage depth:** estimated from the plans and seating maps.

## Earlier research pass (2026-10-30; superseded where it conflicts with the sections above)

**Queue rank:** 16

**Stable building ID:** stewart_center

**Queue GIS reference:** Purdue campus BuildingShapesZip4 layer 0, FID 262 (STEW, Stewart Center)

**Modeling owner:** Rossen (preserved)

**Research pass:** 2026-10-30; prepared with major gaps

**Scope:** Exterior evidence and building brief only. No geometry, asset, placement, grade or master changes.

### Identity, date and footprint

The subject is the named Stewart Center complex at 128 Memorial Mall. Use the current Purdue campus map's FID 262 as the ranking and location reference. The historic Purdue campus buildings service's OBJECTID 615 also identifies STEW, Stewart Center, and has the same general footprint. These are separate GIS layers and are not surveys.

I projected both saved EPSG:4326 rings to EPSG:26916 (UTM zone 16N; metres) using pyproj, built planar polygons, then compared intersection, union and Hausdorff distance. FID 262 has 49 ring vertices, a 138.52 × 92.01 m bounding envelope and 10,150.20 m² polygon area. OBJECTID 615 has 54 vertices, almost the same envelope, and 10,195.76 m² area. Their intersection is 10,098.42 m²; intersection-over-union is 0.98545; symmetric difference is 149.12 m²; maximum boundary separation is 3.11 m. This strongly supports that both records describe the same mapped complex outline with small digitizing/version differences. Use the current FID 262 ring for this research identity; the existing R4 asset audit traces its shell to historic OBJECTID 615. Neither outline establishes surveyed wall offsets, facade heights, wings, roof shape or entrance position.

The GIS inventory fields NUM_LEVELS=8, CountOfFLO=8, and Extrution=84 are not validated against a vertical datum or units. Purdue Archives' building history calls out three floors in the central part, rather than giving a whole-complex floor schedule. Do not turn those GIS fields into an eight-storey elevation or 84-unit height. The old service also has a 484,279-square-foot inventory value; its scope and measurement method are not stated in the record inspected here. No building-wide measured height, eave, parapet, ridge, roof plan or dimensioned elevation was found in this pass.

Reference condition is the documented occupied complex around 2024–2026. The exterior photos are contemporary but undated at capture; the Purdue Agriculture page was published in November 2024. Street View provides a dated August 2019 west-side record. Construction history and the mural's 1961 dedication are historical context, not proof that every original finish is unchanged today.

### Current massing and connections

Treat the footprint as a large, irregular complex containing the historic central three-floor zone and adjoining wings, rather than as one simple rectangular hall. Purdue Archives says the 1954–1958 Memorial Center addition incorporated the existing University Library and reconstructed Fowler Hall; the building was renamed Stewart Center in 1972. The 2024 Road School maps identify Fowler Hall, Loeb Theater, HSSE Library, Ringel Gallery, Welcome Center, main entrance and a loading dock in the complex, with a route toward Purdue Memorial Union. Those maps are schematic and unscaled, so they confirm uses and connections but do not locate those rooms or doorways precisely on the GIS ring. The evidence does not establish which visible courtyard walls, stairs, ramps, terraces, loading structures or possible shared edges belong to independent adjacent assets.

The mural, The Spirit of the Land Grant College, is documented above the HSSE Library entrance and dedicated in 1961. Purdue's 2025 tour calls it a feature of the West Foyer Lobby. Place it as an interior feature unless an exterior view specifically demonstrates its outside face; available records do not geolocate an exterior mural panel.

### Exterior walkaround and face schedules

Directions below are geographic, north-up. The camera-to-wall location is calculated from the published panorama coordinates, not guessed from the model. Observed counts are minimums in the visible frame and never whole-facade totals.

| Face / view ID | Evidence-backed observation | Coverage limit |
| --- | --- | --- |
| **West — W1** | Google Street View, panorama 1oCxnoDPRMA9xs5nUJzouw, captured Aug 2019, camera 40.4248712, -86.9136961, heading 81.53° (east-northeast). Camera is 19.9 m west of FID 262 in EPSG:26916. A west-facing run shows at least three tall, deeply recessed pale-stone frames with large multi-level glazing; lower glazed door sections and horizontal transoms/mullions; red-brown brick fields between frames; a continuous light stone coping/parapet band; smaller low-level windows farther along; a raised landing, broad stairs and metal handrails at one bay. A tree and panorama crop obscure the rightward continuation; perspective prevents reliable widths or floor heights. | One low, oblique position only. Does not show the full north/south run, corners, roof, or service side. Capture predates current condition by seven years. No precise opening total is established. |
| **West — W2** | Purdue Archives COVID Stories, “Protect Purdue signage on Stewart Center,” July 2, 2021; caption explicitly says “View from Memorial Mall.” This independently dates and orients a west-side entrance/campus-facing view and records movable COVID banners as a temporary condition. | Archive image endpoint currently returns 410 Gone; page text was accessible but pixels were not. It is not counted as a newly inspected view. Do not model the banners. |
| **West-side framed entrance — W3** | Purdue Agriculture's November 2024 article photo (local 1200×800 snapshot) shows the same distinctive family of three tall limestone surrounds, divided multi-level glazing and lower glazed doors as W1. Because of that distinctive match and its article context, assign it to the west elevation as a strong visual match to W1. It shows reddish brick, deep stone reveals, vertical banner fixtures, entry doors, steps and metal rails. | Photo itself carries no compass label, capture timestamp, scale or calibrated lens; face assignment is visual inference, not georeferencing. People and banner fixtures are not permanent architecture. |
| **Other entrance / portico — orientation unregistered (P1)** | Purdue University Events' Stewart Center photo shows a second entrance composition: six pale round columns, capitals, entablature and pediment, recessed multi-bay glazing, broad stone stairs and flanking low stone/landscape walls. This is a separate documented entrance composition from the three deep frames seen in W1. | Single oblique with no compass, scale, date or camera coordinates. It cannot yet be assigned to a face or registered to a ring segment. Existing R4 audit calls its modeled portico the south entrance, but that label is not independently cross-checked against a georeferenced photo. |
| **North** | No inspected exterior photograph or dimensioned elevation in this pass establishes its opening run, corners, materials or roof edge. 2024 room map has no north arrow/orientation. | Unknown; do not mirror the west openings. |
| **East / Grant Street side** | No inspected current exterior view establishes this face. Road School plan labels a loading dock on a right-hand side of a schematic plan, but the drawing has no north arrow or registration points, so that label cannot be assigned to the geographic east wall. | Unknown, including exact loading-bay count, doors, ramps, service screens and PMU connection/hinge ownership. |
| **South** | No inspected, oriented exterior photo establishes the whole south elevation or its transitions to west and east. | Unknown; the model's local “south” designation is not external orientation evidence. |
| **Roof / overhead** | GIS gives a plan envelope only. No readable measured roof plan, close elevated oblique or inspected point cloud is registered to the complex in this dossier. | Roof divisions, slopes, internal lightwells, rooftop plant, parapet heights and transitions remain unknown. |

### Opening and detail brief for the observed west elevation

Start at the visible southern end only after a future registered image establishes that end; W1 does not show a trustworthy endpoint, so its reproducible schedule is frame-local rather than a full north-to-south count. In the W1 crop, record three visible tall portal/window groups as a minimum. Each has a strong limestone outer surround/reveal and tall rectangular divided glazing; lower zones transition to door-height glazing at the seen entry bay. Brick spans between surrounds. Smaller low-level window openings occur to the right of a tall group in the cropped scene, but foliage and image edge hide their total and exact sequence. Visible stairs meet a raised landing; straight metal rails follow the stair edges. There is not enough resolution to count every mullion consistently or characterize sash operation, fasteners, coping joints or masonry bond at construction-detail scale.

Across the inspected photos, the reliable material palette is red-brown brick, pale warm gray limestone or cast-stone surrounds/coping, clear reflective glazing with light-colored mullions, stone or concrete stairs, and painted metal rails. W1 is sunlit and W3 is overcast; their differing exposures confirm contrast between brick and pale trim, but neither is color-calibrated. Stone identity, brick bond, mortar color, glazing coatings, frame alloy and surface weathering are not analytically verified. No reliable roof color or roof covering is visible.

The portico in P1 has six round shafts in one frontal row, capitals and a broad horizontal entablature beneath a triangular pediment. Entry glazing is behind/between the columns; steps lead to its landing. These are silhouette-critical depth features. Dimensions, shaft fluting, exact spacing, capital profile, pediment pitch, handrail arrangement and relationship to the irregular shell are not measurable from this unscaled photo. Landscape hedges, retaining walls and paving are site elements and must be separated from the building envelope.

### Interior plan source and archive findings

The 2024 Purdue Road School PDF contains first-, second- and third-floor diagrams. The first-floor map places named destinations and adjacencies but has no scale, north arrow, CRS, survey points or dimension strings. It supports room-program/connection context only. Do not derive a georeferenced facade opening schedule or exact interior offsets from the diagram.

Purdue Archives identifies Stewart Center records UA 110 (1955–1980) as containing construction materials and floor plans. This is the strongest unresolved primary-source lead for dimensioned plans/elevations, but individual sheets were not inspected in this pass. Archives corporate-entity record and 2017 Libraries history support construction/addition, Fowler Hall/library and mural chronology. A saved archive image previously named source_archives_entrance_bw.jpg was inspected and is an interior room, so it is excluded from exterior evidence.

### Existing asset discrepancy checklist

The R4 remediation record says the shell was built from historic OBJECTID 615 and has a 16.5 m wall-top estimate and 22.5 m maximum assembly estimate; it also says the central three-floor history is known but no dimensioned elevation/roof plan was found. Current FID 262 almost matches that legacy footprint, as quantified above, so registered complex identity is consistent. However, R4's six-column portico is named as a south entrance while P1 has no geolocation and W1 independently confirms a distinct three-frame west face. This is an entrance-orientation/registration question, not proof the portico is on the wrong wall. Asset wall/roof heights, window cadence, roof equipment, trim sizes, stairs and interior-module offsets remain estimates or schematic placements according to the existing audit. No asset was opened or edited in this pass.

### Source register and provenance

1. **Current queue footprint:** Purdue University, [BuildingShapesZip4 FeatureServer layer 0](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0), saved feature FID 262 in [official_purdue_buildings_wgs84_snapshot.json](../../shared/official_purdue_buildings_wgs84_snapshot.json). Repository provenance says the snapshot was carried from an earlier audit and retrieved into this project on 2026-10-28; it is not a live 2026 survey. CRS EPSG:4326. Snapshot SHA-256 845eb4a349a2f5626e42a907fe6b00cf0b1c0ca328abb385dd387b9ea0f69f08.
2. **Historic footprint and attributes:** Purdue campus GIS, [MapServer layer 0](https://mapsweb.lib.purdue.edu/arcgis/rest/services/Purdue/campus/MapServer/0), OBJECTID 615, retrieved 2026-10-25 and saved as [purdue_gis_feature_615.json](../../../../audit/stewart_center_independent_grade/purdue_gis_feature_615.json). It records STEW, construction 1954–1958, dedication in 1958 and archive-history text. SHA-256 564cca80e3642434ddb7df4ff1a7f116c71b3b3057f2fea8279981d9458d0748.
3. **W1 dated street panorama:** [Google Street View at 128 Memorial Mall Dr](https://www.google.com/maps/@40.4248712,-86.9136961,190a,75y,81.5305717089517h,90t/data=!3m7!1e1!3m5!1s1oCxnoDPRMA9xs5nUJzouw!2e0!6shttps:%2F%2Fstreetviewpixels-pa.clients6.google.com%2Fv1%2Fthumbnail%3Fcb_client%3Dmaps_sv.tactile%26w%3D900%26h%3D600%26pitch%3D0%26panoid%3D1oCxnoDPRMA9xs5nUJzouw%26yaw%3D81.5305717089517!7i16384!8i8192). Google identifies capture as Aug 2019. Panorama image dimensions reported as 16,384×8,192; observed yaw 81.53°, pitch 0°, camera position is shown in URL. Panorama remains remote; no copyrighted copy is added to this repository.
4. **W2 archive photo record:** Purdue University Archives and Special Collections, [“Protect Purdue signage on Stewart Center”](https://webapps.lib.purdue.edu/covid-stories/submissions/23), July 2, 2021, submitted by Libraries staff Katey Watson; caption says “View from Memorial Mall.” Page accessed 2026-10-30. Image link currently returns HTTP 410; only caption/date/orientation are retained, not visual detail.
5. **W3 contemporary photo:** Purdue Agriculture, [“Moving at the speed of technology: Purdue to host the 2025 Pest Management Conference”](https://ag.purdue.edu/news/2024/11/moving-at-the-speed-of-technology-purdue-to-host-the-2025-pest-management-conference.html), published Nov 2024; local saved photo in [source_purdue_ag_entrance_2024.jpeg](../../../../audit/stewart_center_independent_grade/source_purdue_ag_entrance_2024.jpeg), 1200×800, SHA-256 d5c996cace436ec89365642dd1577201a3f81ca048a4c4ed448495172f175e35. Face registration to west is a visual match with W1 and remains inferred.
6. **P1 unregistered portico photo:** Purdue University Events, [Stewart Center](https://events.purdue.edu/stewart_center), retrieved 2026-10-25; local saved photo [source_purdue_entrance.jpg](../../../../audit/stewart_center_independent_grade/source_purdue_entrance.jpg), 956×620, SHA-256 65836b119a9c8e04a756b3761d1d4713ecabb5ee34d9870371cd3756bef31e87. Capture date, compass and scale are not given by the inspected record.
7. **Floor maps:** Purdue Road School, [2024 Stewart Center maps](https://www.roadschool.purdue.edu/maps/2024%20Stewart%20Center%20Maps.pdf), local snapshot [roadschool_maps_2024.pdf](../../../../audit/stewart_center_independent_grade/roadschool_maps_2024.pdf), 285,913 bytes, SHA-256 db30a1554938ac5cb9cda45fc0b8ccdc4e3a978be10224d83cc0afa1c6d1e972. Diagrams are schematic, not dimensioned or north-registered.
8. **History and archive leads:** Purdue Archives, [Stewart Center corporate-entity record](https://archives.lib.purdue.edu/agents/corporate_entities/548); Purdue Libraries, [“From the Archives: A Beginning”](https://blogs.lib.purdue.edu/news/2017/08/27/from-the-archives-a-beginning/); Purdue Archives, [UA 110 Stewart Center records description](https://archives.lib.purdue.edu/agents/corporate_entities/177?filter_fields%5B%5D=subjects&filter_values%5B%5D=Photographs) (collection listing includes floor plans and construction records). These support historical/program claims but are not exterior measurements.
9. **Mural location context:** Purdue Admissions, 2025 self-guided walking tour PDF, search-indexed copy accessed 2026-10-30; it locates the mural at the West Foyer Lobby. PDF URL currently returned 404 on direct open, so use Archives/Libraries records as primary historical source and treat this tour as supporting context only.

### Explicit gap and conflict register

| Gap | Why unresolved / work done | Evidence needed | Modeling impact |
| --- | --- | --- | --- |
| North, east, south and inner/courtyard elevations | Current-source searches, GIS review, floor-map inspection and one west-side Street View pass did not produce registered opposing elevations. Archive descriptions are leads, not inspected pictures. | Inspect UA 110 plans/construction records; obtain permissioned high-resolution archive photos; register dated Purdue facilities, aerial or street views to GIS corners. | Major: wing lengths, blank/open runs, entrances and corners cannot be completed from a mirrored west face. |
| Entrance identity and cardinal placement | West-side three-frame entry family is geolocated by W1; six-column pediment in P1 has no camera position. Existing R4 calls its portico south-facing, unverified. | Dated panorama at P1, site plan with north arrow, or georeferenced aerial/architectural plan matching portico to footprint. | Major: signature entrance could be placed on the wrong facade or modeled twice. |
| Whole-building floor/wing levels and dimensions | GIS footprint bounds constrain only plan; inventory count/extrusion fields lack validated units; archive says central three floors only. | Dimensioned as-built floor plans and elevations/sections; surveyed level data or documented vertical control. | Major: total height, floor changes and relative massing remain estimates. |
| Roof, parapets and rooftop equipment | No registered roof plan, high oblique or verified point data was inspected. | UA 110 roof/as-built plan, current aerial at adequate resolution, or source-classified point cloud with CRS, date and vertical datum. | Major silhouette, setbacks and plant are unknown; no fabricated equipment/layout. |
| East/service/loading face and connections | Schematic Road School map labels loading dock but lacks north arrow; cannot assign it to geographic east or separate Stewart/PMU ownership. | Georeferenced service photo plus facilities/site plan or dimensioned loading plan. | Major openings, doors, ramps and shared-edge treatment unresolved. |
| West opening totals and detail profiles | W1 is a single 2019 low panorama; crop/trees obscure run; W3 is uncalibrated; archive W2 pixels unavailable (410 Gone). | Full-length elevated oblique and close perpendicular photos, preferably recent; calibrated survey/dimensioned elevation for mullions/reveals. | Brief provides minimum visible opening counts only; do not extrapolate unseen run. |
| Portico dimensions/material specification | P1 shows form only, without scale, surface close-ups, orientation or construction documentation. | Registered approach and side oblique, dimensional drawing, project/specification record. | Column/entablature/pediment proportions and rail/stair geometry remain estimated. |
| Historic versus present condition | Main reliable dated exterior view is 2019; article publication is 2024, but local photo capture date is unknown. | Recent full walkaround photographs and accessible facilities renovation/as-built documentation. | Current substitutions, repairs, infills or entrance changes may be missed. |

### Builder-facing brief and pass status

Preserve the two verified entrance/facade families as separate pieces of evidence: a west-facing brick wall with repeated deep stone-framed glazed groups and lower door zones; and an unregistered six-column pedimented portal. Build the current GIS ring as a complex envelope constraint only. Keep the central-three-floor historical statement separate from unverified whole-building GIS level counts. Distinguish exterior walls, entrance stairs/rails and attached stone frames from trees, hedges, banners, paving and plaza furniture. Do not infer unseen openings by symmetry, assign the portico to a compass face from the current file, or treat the roof/wall estimates in R4 as real-building measurements.

**Pass status: prepared with substantial gaps; not ready for an evidence-complete exterior build.** This closes the bounded rank-16 research iteration only. Research remains active on the later queue; rank 17 is Armory. No model or grade was changed.
