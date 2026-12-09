# Rank 129: Frances M. Shealy Residence Hall (`SHLY`) — Second-Pass `revision_r01` Changelog

- **Asset ID:** `massing_shealy_frances_m_residence_hall_a210e50`
- **Building:** Frances M. Shealy Residence Hall (Windsor Halls Unit B / North Hall, 207 N. Russell St., built 1937, Walter Scholer architect, English Collegiate Tudor Revival)
- **Blend File:** `modular/buildings/massing_shealy_frances_m_residence_hall_a210e50.blend`
- **SHA-256:** `2beb0b64a1d0f7b3062120aa4c81e1b422c21b602fc2ba4d408c417072b7edb0`
- **Builder Script:** `modular/buildings/build_massing_shealy_frances_m_residence_hall_a210e50_second_pass.py`
- **Audit & Render Script:** `audit/massing_shealy_frances_m_residence_hall_a210e50/second_pass/render_shealy_review.py`
- **Baseline Backup:** `audit/massing_shealy_frances_m_residence_hall_a210e50/second_pass/baseline/massing_shealy_frances_m_residence_hall_a210e50.baseline.blend`

---

## 1. Strict Reopened Verification Metrics (`renders/inspection.json`)

| Metric | Value | Status |
|---|---|---|
| Scene / Collection / Root | `Building_massing_shealy_frances_m_residence_hall_a210e50` / `Asset_...` / `AssetRoot_...` (identity at world `(0,0,0)`) | PASS |
| Objects / Meshes | `71` objects (`9` PBR meshes, `61` native Cycles AREA lights, `1` root empty) | PASS |
| Geometry | `214,164` vertices, `54,537` polygons | PASS |
| World Bounds (m) | `[-629.0945, -171.2023, -2.5700]` to `[-561.4673, -128.1758, 19.5500]` | PASS |
| 2D-Clipped Polygon SAT — Diff-Mat (`<= 6.5 mm`, `>= 0.005 m²`, incl. intra-object) | **`0`** | PASS |
| 2D-Clipped Polygon SAT — Same-Mat (`<= 6.5 mm`, `>= 0.005 m²`, incl. intra-object) | **`0`** | PASS |
| Blocked Exterior Glazing (BVH raycast across all 440 panes) | **`0 / 440`** | PASS |
| Bad Visible Lights (`camera` / `glossy` / `transmission`) | **`0 / 61`** | PASS |
| Packed RGBA Textures (`0` external / `0` unpacked) | `6` (`SHLY_Art_Tex`, `SHLY_LionShield_Tex`, `SHLY_Mosaic_Tex`, `SHLY_Plaque_Tex`, `SHLY_Rug_Tex`, `SHLY_TunnelSign_Tex`) | PASS |
| Stray Cameras / Fonts / External Libraries | `0` / `0` / `0` | PASS |

---

## 2. Primary Source Fidelity & Measured Architecture

Built from `14` primary sources (`research/second_pass/buildings/massing_shealy_frances_m_residence_hall_a210e50/README.md` & `audit/.../second_pass/sources/`), including direct Google Street View of Shealy Hall (`sv_01..sv_04`), 16K Duhme Hall Walter Scholer mirror-twin close-ups (`sv_05..sv_09`), Esri z19/z20 aerial orthophotos, official Purdue GIS `FID 277` 56-vertex chevron footprint (`1,815.01 m²`), and 2018 Indiana 3DEP LiDAR NDHM elevations:

- **Exact 56-Vertex Chevron Massing:** Central North 3rd St. front (`U = -6.50..+6.50, V = 0.00`) and aligned South Courtyard entrance (`U = -2.883..+2.883, V = -13.322`) flanked by symmetric ±45° West and East residential wings (`s = 0..34.25 m`, `13.02 m` main width stepping to `11.274 m` end parapet gables).
- **Measured Elevations:** Basement `-2.41 m`, Grade `0.00 m`, Indiana limestone water table `1.18 m`, `F01 = 1.22 m` (`3.63 m` tall public floor), `F02 = 4.85 m`, `F03 = 7.92 m`, `F04 = 11.00 m` (dormer attic), eave `10.22 m`, continuous steep `46.2°` charcoal slate ridge `17.00 m`, central North crow-stepped gable apex `18.37 m`, South courtyard gable `16.30 m`, brick chimneys `17.40 / 17.42 / 17.94 m`, and oxidized verdigris copper roof cupola on the SW wing ridge (`sW = 27.2`).
- **Signature Collegiate Tudor Facade Details:**
  - Central North crow-stepped brick gable with limestone coping & apex finial, cantilevered 2-story 3-sided Indiana limestone oriel bay on stepped corbels with crenellated parapet, Tudor limestone entry portal with packed carved **Lion-and-Shield** overdoor relief, bronze `FRANCES M. SHEALY HALL / WINDSOR 1937` plaque, wrought-iron entry rails, and hanging copper lantern.
  - Asymmetric 1F 3-sided Indiana limestone polygonal bay windows with standing-seam copper hipped roofs (NW bay at `sW = 0.02`, NE bay at `sE = 16.07`), symmetric 2-story crenellated upper wing oriels (`s = 15.35..18.35`), 3 bold outer F03 wall-gables per wing (including the wide 4-light mullioned ribbon window), projecting 8.08 m full-height cross-gables, courtyard roof dormers, copper box gutters & downspouts, and organic ruffled boxwood foundation plantings.
  - True horizontal running-bond Purdue russet brickwork & horizontal variegated charcoal slate shingles across all cardinal and ±45° angled walls/roofs, paired with thin-sheet non-TIR transparent glazing (`0 / 440` blocked) so furnished interiors read clearly from outside.

---

## 3. Complete 5-Level Furnished Interiors (15 Cycles Interior Views Verified)

- **1st Floor (`Z = 1.22 m`):**
  - **Central Historic Tudor Lobby (`int_01..03`):** Checkered mosaic tile floor, coffered quarter-sawn oak ceiling beams, 3 hanging brass chandeliers, carved Indiana limestone fireplace with sculpted charred logs + glowing embers + framed `SHEALY HALL 1937` portrait, Chesterfield oxblood sofas & grounded coffee table on Persian rug, oak reception desk with emerald brass banker lamp & guest ledger, molded wainscot, built-in oak bookcases, and aligned N↔S vision-lite oak entry doors.
  - **West Wing Colonnaded Study Hall (`int_04..05`):** Slate-tile floor, 5 quarter-sawn oak colonnade piers on limestone plinths supporting Tudor tie-beams, 4 oak library study tables with forest-green chairs & emerald banker lamps, filled oak bookcases, far-wall framed architectural print, and sunlit NW polygonal bay reading nook with twin oxblood wingback chairs.
  - **East Wing Historic Tudor Parlor & Music Lounge (`int_06..07`):** Warm oak flooring, coffered beams, second carved limestone fireplace with sculpted logs & embers, Persian rugs, emerald & oxblood Chesterfield sofas, grounded coffee table, built-in bookcase, and articulated upright dark-oak piano (white & black sharp keys, 3 brass pedals, 4-legged bench).
- **2nd & 3rd Floors (`Z = 4.85 m, 7.92 m`):**
  - **Central Oriel Study Lounges (`int_08`):** Opening into the cantilevered 3-sided North limestone oriel bay with cushioned window seat, study table, lamps, armchairs & bookcases.
  - **Enclosed Windsor Double & Single Student Rooms (`int_09..10`):** Twin XL oak beds with cream sheets, navy/burgundy duvets & pillows, oak study desks with lamps & chairs, dressers, and courtyard/street views.
  - **2F & 3F Community Restroom & Shower Suites (`int_11`):** Tiled floor, oak/limestone 3-sink vanity with recessed porcelain/chrome basins, curved gooseneck faucets, brass soap dispensers, bronze-framed full-width mirror, paper-towel dispenser, and limestone toilet/shower stalls.
  - **Open Multi-Story Quarter-Sawn Oak East Stairwell (`int_12`):** True stairwell floor/ceiling cutouts across F01–F04, solid oak forward and return flights with balusters, grounded continuous stacked structural oak columns, and corridor safety guardrails.
- **4th Floor Dormer Attic (`Z = 11.00 m`, `int_13`):** Sloped dormer ceiling, open South-facing oak bookcases filled with colorful hardcover books, oak study table & emerald banker lamps, attic study desks/beds, and grounded exposed-brick Tudor chimney breast.
- **Basement (`Z = -2.41 m`, `int_14..15`):** 100% enclosed perimeter walls with oak chair-rail joint trim, brick-framed **Windsor Underground Tunnel Hub** with readable `WINDSOR TUNNELS / < WOOD  WARREN > / DINING COURT  DUHME` sign and dark-oak double tunnel doors, student rec lounge with billiard table & balls, sofas, kitchenette, and **Resident Laundry Room** with 6 front-load stainless washers (control panels & portholes), folding table with stacked towels, stainless utility table, and stocked detergent shelf.

---

## 4. Verification Render Set (`revision_r01/renders/`)

- **14 Exterior Views:** `ext_01_north_front_3rd_st.png` through `ext_14_cupola_roof_close.png`
- **15 Interior Views:** `int_01_f1_lobby_south_view.png` through `int_15_basement_laundry.png`
- **Audit JSON:** `renders/inspection.json`
