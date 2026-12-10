# Independent Second-Pass Visual Review (`review_r01`): R134 Martin C. Jischke Hall of Biomedical Engineering (`MJIS`)

- **Building ID:** `massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a` (206 S. Martin Jischke Dr, Purdue GIS `FID 407` / ArcGIS `FID 10`, BSA LifeStructures 2006 + 2019 Innovation Wing)
- **Revision Reviewed:** `revision_r01`
- **Asset Path:** `modular/buildings/massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a.blend` (`8,244,157` bytes)
- **Verified Asset SHA-256:** `ad6021efdecbc6d5fb1a2972e560d7fd3a4b9917d1a0504de8342fc0fee8bb7b`
- **Blender Version:** `5.3.1` (fresh-open independent audit + 6 independent Cycles Metal GPU verification probes)
- **Reviewer:** `verifier-3` (Independent Gemini Reviewer)
- **Verdict:** **NOT ACCEPTED (`accepted: false`) — Exterior `7.8 / 10.0`, Interior `6.7 / 10.0`, Overall `7.25 / 10.0`**

---

## 1. Executive Assessment

The `revision_r01` build captures MJIS's iconic dual-grid (`0.0°` + `+7.39°` + concave West arc) architectural silhouette and signature BSA LifeStructures interiors (SE cantilevered glass corner box exposing twin 7-tube glowing pendants, F1 SE Lobby airlock vestibule, Active-Learning Classroom, Graduate Write-Up Bullpens, NE L-courtyard, and 3D brushed-aluminum SW blade signage) with remarkable ambition and visual recognition.

However, our independent fresh-open Blender 5.3.1 audit and 6 independent Cycles verification probes uncovered **5 failing technical gates** (`4,682`/`5,103` strict BVH SAT coplanar overlaps at `4 mm`/`6 mm`, `26` floating monitor parts `> 18 mm` [`2 > 25 mm`], and `26` linear LED light bars piercing straight through columns & ceiling-dropped lab utility drops) plus concrete exterior envelope gaps and interior circulation/finish defects (`R01-F01`–`R01-F06`) that must be resolved in `revision_r02` before reaching the 10.0/10.0 standard.

---

## 2. Independent Technical Audit Summary (`inspection_report.json`)

| Technical Gate | Measured Value | Status |
|---|---|---|
| Asset SHA-256 Match | `ad6021efdecbc6d5fb1a2972e560d7fd3a4b9917d1a0504de8342fc0fee8bb7b` | **PASS** |
| Scene / Sole Collection / Root Contract | `Building_...` / `Asset_...` / `AssetRoot` (world-space identity, `87.42 × 60.44 × 19.95 m`) | **PASS** |
| Stray / Unparented / Cameras / Fonts / Curves / Libs | `0 / 0 / 0 / 0 / 0 / 0` | **PASS** |
| Camera-Visible AREA Lights | `0 / 30` | **PASS** |
| Portable Packed RGBA Images | `14 / 14` packed, `0` unpacked, `0` `/tmp/` paths | **PASS** |
| Material Node Graphs | `46` materials, `0` flat 2-node, `0` Object-coord `TexBrick`, `0` `TEX_WAVE` wood | **PASS** |
| Centroid-Referenced Inverted Closed Shells | `0 / 10,007` | **PASS** |
| Mirrored Image-Textured UVs | `0 / 3,361` faces | **PASS** |
| **Strict 3-Category BVH SAT (`4 mm`, `>= 0.1 cm²`)** | **`928` diff-mat / `25` cross-obj / `3,729` same-obj (`4,682` total)** | **FAIL** |
| **Strict 3-Category BVH SAT (`6 mm`, `>= 0.1 cm²`)** | **`1,316` diff-mat / `25` cross-obj / `3,762` same-obj (`5,103` total)** | **FAIL** |
| **Symmetric Surface-to-Surface BFS Floating (`18 mm` / `25 mm`)** | **`26 / 10,007` (`18 mm`), `2 / 10,007` (`25 mm`)** | **FAIL** |
| **Forensic Linear LED vs Column / Utility-Drop Collisions** | **`26` intersections across F1, F2 & F3** | **FAIL** |

---

## 3. Actionable Findings for `revision_r02`

### `R01-F01` [CRITICAL — Exterior + Interior Geometry]: `4,682` (`4 mm`) / `5,103` (`6 mm`) Strict BVH SAT Coplanar Overlaps + `26` Floating Monitor Parts
- **Evidence (`inspection_report.json`):**
  - Massive `0.0 mm` coplanar same-facing overlaps across `206,582` evaluated triangles: `MJIS_Red_Brick <-> MJIS_Concrete_Walk` (`143x`, up to **`1.65 m²`**), `MJIS_Metal_Panel <-> MJIS_Concrete_Walk` (`202x`, up to `0.37 m²`), `MJIS_Metal_Panel` self-overlaps (`56x`, up to `0.36 m²`), `MJIS_Lab_Bench_Ivory` self-overlaps (`264x`, up to `0.26 m²`), `MJIS_Metal_Panel <-> MJIS_Int_Drywall_OffWhite` (`84x`, `0.19 m²`), `MJIS_Dark_Steel <-> MJIS_Int_Drywall_OffWhite` in stairs (`82x`, `0.17 m²`), `MJIS_Dark_Baseboard <-> MJIS_Int_Drywall_OffWhite` (`330x`, `0.13 m²`), `MJIS_Anodized_Aluminum` curtainwall mullions (`372x`), `MJIS_Vision_Glass` (`124x`), and `MJIS_Brushed_Stainless` chair hubs (`2,760x`).
  - `26` monitor bezels & screens float `> 18 mm` above desk stands (`2 > 25 mm` above the F1 West Atrium reception desk at `local (17.9, 17.9, 1.42)` plus F1/F2 South office monitors at `local x=30.5..46.6`).
- **Required Fix:** Eliminate every coplanar overlap across all 12 meshes so strict 3-category BVH SAT hits literal `0 / 0 / 0` at both `4 mm` and `6 mm`, and anchor all 26 floating monitor bezels & screens cleanly to their stands (`0` floating at `18 mm` & `25 mm`).

### `R01-F02` [CRITICAL — Exterior Envelope Holes]: Open West Main Entry Porch Hole, Open NW Blade Slot + 4 Protruding Slab Tabs, South Expansion Slot Holes & East Lab Sky Slit
- **Evidence (`r01_probe_ext_01_west_open_wall_hole.png`, `r01_probe_ext_02_nw_blade_tabs_shrubs.png`, `r01_probe_ext_03_se_wing_closeup.png`, `r01_probe_int_01_wetlab_led_pierce.png` vs `purdue_events_west_oblique.jpg`, `commons_2012_nw_service_court.jpg`):**
  - Right of the West Main Entry glass doors (`local x=10..15, y=15..18`), a wide-open exterior wall hole exposes the brown walnut interior wall and blue-carpeted MJIS 1001 Auditorium seating directly to outdoors (plus a black soffit gap above the West entry canopy).
  - Between the NW cantilevered glass box and NW red-brick blade fin (`local x=6..8, y=46..48`), a full-height vertical slot opens into the unenclosed floor slabs and **4 horizontal white floor-slab tabs poke straight through the exterior brick blade fin**.
  - Black horizontal slab gaps appear in the South expansion-joint slot (`local x=59..61`), and a vertical slit opens straight to the outdoor sky/horizon at the East back corner of F2/F3 Innovation Wet Labs (`r01_probe_int_01`).
- **Required Fix:** Enclose the West Main Entry porch with the real pale-grey metal-panel back wall & glazed entry doors (and seal the soffit gap), close the NW vertical slot and trim the 4 protruding floor-slab tabs cleanly behind the brick blade fin, and seal the South expansion-joint & East Wet Lab sky gaps.

### `R01-F03` [HIGH — Exterior Fidelity & Landscaping]: Faceted Low-Poly Shrubs/Spruces, Narrow South Windows & Flat NW Roll-Up Doors
- **Evidence (`ext_01`, `ext_03`, `ext_05`, `ext_08`, `r01_probe_ext_02/03` vs `commons_2019_sw_south_full.jpg`, `edusnap_05_se_innovation_wing.jpg`):**
  - All exterior shrubs and NW spruces are crude unsmoothed faceted icospheres / low-poly green cones.
  - The 2006 & 2019 South white-panel punched windows read as narrow `1`-col vertical slits instead of the real building's wide paired `2×2` window bays (`1.83 m` wide).
  - Twin NW loading dock roll-up doors (`ext_05`) are flat dark-grey slabs with a black parapet gap above the loading bay.
- **Required Fix:** Replace faceted icosphere bushes/spruces with organic multi-cluster/branched foliage; widen the South punched window bays to match the real paired `2×2` proportions; articulate the NW roll-up doors with horizontal sectional slats/frames and close the dark parapet gap.

### `R01-F04` [CRITICAL — Interior Equipment Collisions]: `26` Suspended Linear LED Bars Pierce Structural Columns & Ceiling Utility Drops
- **Evidence (`r01_probe_int_01_wetlab_led_pierce.png`, `int_01`, `int_02`, `int_05`, `int_08`, `inspection_report.json`):**
  - `26` intersections where glowing suspended linear LED bars literally skewer right through round white structural columns (F1 SE Lobby, F1 Active-Learning Classroom) and ceiling-dropped grey lab utility columns (F1 Teaching Wet Labs, F2/F3 Main & Innovation Wet Labs).
- **Required Fix:** Offset or split linear LED fixtures cleanly clear of every column and ceiling utility drop across F1–F3 (`0` collisions, matching `edusnap_00` & `edusnap_03`).

### `R01-F05` [CRITICAL — Interior Circulation & Incomplete Zones]: SW Feature Stair F2 Guardrail Blocks Entry + Missing Mid-Landing Guardrails; Unwalled MJIS 3001 Boardroom & Empty Dark North/Courtyard Cores
- **Evidence (`int_09_f2_sw_stair_gallery.png`, `r01_probe_int_02_sw_stair_guardrail.png`, `int_12`, `int_01`, `int_cut_01..03`):**
  - On F2 at the SW Feature Stairwell (`int_09`), the stainless-and-glass guardrail runs straight across the top of the stair landing, completely blocking access onto/off the staircase, while the mid-height switchback landing and upper flight have zero guardrails/handrails.
  - F3 MJIS 3001 Executive Boardroom (`int_12`) has zero walls or glass partitions (sitting open in a vast barren hallway).
  - Across all 3 floor cutaways (`int_cut_01..03`), the North service/prototyping rooms and 2006 South Brick Fire Stairwell are pitch-black and empty, the Courtyard Connector is bare across F1–F3, and the F1 SE Lobby slate stairwell doorway (`int_01`) lacks the glazed aluminum door + snake plant seen in `edusnap_04`.
- **Required Fix:** Open the F2 guardrail cleanly at the SW stair entry and add mid-landing & upper-flight guardrails/handrails; enclose MJIS 2001 & 3001 conference rooms with glazed/drywall partitions & doors; light and furnish/equip the North service/prototyping rooms, South Brick Fire Stairwell, and Courtyard Connector; and add the glazed aluminum stairwell door + snake plant in F1 SE Lobby.

### `R01-F06` [MODERATE — Interior Finish & Fixture Polish]: Barren Restrooms, Exposed Exterior Panel/Brick Jambs Inside Rooms, Flat L-Slab Chairs & Cylinder Planter Pegs
- **Evidence (`int_10`, `r01_probe_int_03_f2_restroom.png`, `int_01`, `int_05`, `int_06`, `int_09`, `int_11`):**
  - F1–F3 Restrooms have blown-out textureless white floors, blank drywall walls, flat peach-brown stall slabs with no doors/latches/handles, stick faucets, and no soap/towel dispensers or ceiling troffers.
  - Raw exterior white metal-panel seam grids (`int_01`, `int_09`) and raw exterior red brick window sills/jambs (`int_05`) appear inside finished rooms (note: keep the real exposed red-brick east pier in F2/F3 SE Lounges per `edusnap_02`).
  - Seating across lounges, classrooms, and boardrooms uses flat 90° L-slab caster chairs (vs sleek curved white-shell 4-leg chairs in `edusnap_02`/`edusnap_04`), and table succulent planters use 4 stiff green vertical cylinders.
- **Required Fix:** Tile & detail F1–F3 Restrooms (gridded tile, articulated stall doors/hinges/latches, contoured toilets, gooseneck faucets, soap/towel dispensers, ceiling troffers); line interior window jambs & lobby/stair walls with warm drywall; contour seating and replace stiff cylinder planter pegs with clustered rosette succulents.

---

## 4. Scoring Breakdown

- **Exterior:** `7.8 / 10.0` (Massing `1.6`, Fenestration `1.7`, Materials `1.8`, Detail/Site `1.6`, Geometry/Contract `1.1`)
- **Interior:** `6.7 / 10.0` (Layout/Circulation `1.2`, Furnishings/Equipment `1.4`, Materials/Lighting/Trim `1.5`, Zero Clipping/Floating `0.9`, Cutaway/Room Polish `1.7`)
- **Overall:** **`7.25 / 10.0` — `accepted: false`** (needs `revision_r02` resolving `R01-F01`–`R01-F06` to reach `10.0 / 10.0`).
