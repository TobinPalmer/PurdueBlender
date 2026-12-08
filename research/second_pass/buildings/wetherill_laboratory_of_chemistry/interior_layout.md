# Wetherill Laboratory of Chemistry: interior layout (second pass, Rossen batch, 2026-12-07)

Asset-local metres (+X east, +Y north, origin at the manifest placement origin). **Evidence** = read from a public source; **Estimate** = inferred for the building's type and era and kept consistent with the exterior. Sources are ids in `audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json`.

## 1. Floors and levels

| Level | FFL (m) | Ceiling / slab underside | Status | Basis |
| --- | --- | --- | --- | --- |
| Basement | -4.2 | -0.95 | Estimate, **not modelled** | `oep_wthr_page` lists floor B; GIS gives B 11 ft below G. Nothing of it is visible from outside, so the asset stops at the 1st-floor slab (bottom -0.62, the asset's ground line). |
| 1st | -0.6 | 2.25 | Measured window rows + estimate | North row D sills -0.24 / heads 1.62; east entrance and loading dock at grade (-0.5); OEP calls WTHR 104/160/172/200 "1st floor lecture rooms". |
| 2nd | 2.6 | 6.25 | Measured + plan | Row C sill 3.31 / head 5.70; BCCE 2006 2nd-floor plan; main entrance landing +0.80 is 1.8 m below (split-level). |
| 3rd | 6.6 | 10.25 | Measured | Row B sill 7.34 / head 9.72; plan notes "WTHR 311 / 317, 3rd floor above". |
| 4th | 10.6 | 14.15 | Measured | Row A sill 11.37 / head 13.37. |
| 5th (attic) | 14.5 | sloped under the tile band, 17.15 under the flat roof | Estimate | `oep_wthr_page` lists a 5th floor; the outer walls stop at the cornice (14.2-14.9) and the tile band rises to ~18.0, so the 5th floor sits inside the roof, with knee walls ~2.5 m in from the outer wall and windows only on the court walls. |
| Flat roof | 17.5 | - | Measured (LiDAR) | |

Floor-to-floor 3.2 m (1st), 4.0 m (2nd-4th), 3.0 m (5th). The slab edges fall in the spandrels between window rows; no slab crosses a window.

GIS level attributes (G 0, F01 3.98, F02 7.96, F03 11.95, R 15.6 m) are flagged "unverified" and contradict the measured window rows and the 17.5 m roof; they are recorded in `discrepancy_checklist.md` and not used.

## 2. Massing seen from inside

Above the 1st floor the building is one block with three open wells:

- **West light court** x -26.5..-14.0, y -17.0..-3.3 (plan; LiDAR -26..-15, -17..-4). Its floor is the roof of 1st-floor rooms at 3.3. Evidence.
- **WTHR 200 lecture hall** x -9.5..9.5, y -16.6..5.3 (plan; LiDAR central block, roof 11.3). Above 11.3 it is open to the sky, with the surrounding range walls rising to 17.5. Evidence.
- **East light court** x 14.0..26.6, y -17.0..-3.3 (`purdue_chem_floorplan_1..5`; LiDAR 15..26, -15..-3). **Correction from official 1st-floor CAD plan (`wthr_floorplan_1.jpg`):** the room directly under the East light court is **WTHR 104** (`x 13.5..26.6, y -17.0..-8.5`, 138-station tiered lecture room, roofed at 3.5 m with an opaque raised acoustic-plenum curb rising to 5.2 m at `x 18.5..22.5, y -11.0..-7.5`; `jwmcq_wthr104_wthr320_2015`), while **WTHR 121** (Demo Prep, `x 9.5..18.5, y -8.5..+5.3`) and **WTHR 120** (Outreach, `x 18.5..23.5, y -3.3..+5.3`) sit immediately north of WTHR 104. Evidence.

The court walls rise from the court roofs to 17.5 and carry CAD-verified windows (`purdue_chem_floorplan_2..5`):
- **West court:** 4 windows/floor on N, W, and S walls (Floors 2–5); 1 window/floor at Stair `S2` (`y ~ -14.5`) on E wall (Floors 2–5).
- **East court:** 6 windows/floor on N wall (Floors 2–4, `WTHR 221/320/420`; 0 on Floor 5), 4 windows/floor on E wall (Floors 2–4; 2 on Floor 5), 4 windows/floor on S wall (Floors 2–5), 0 on W wall.
- **WTHR 200 well (above 11.3 m roof):** Floor 4 has 5 N, 5 S, 2 W (`y ~ -1..+4`), and 2 E (`y ~ -1..+4`) windows; Floor 5 has 3 N and 5 S (`TA offices 501–505`) windows, 0 W/E.

## 3. 2nd floor (BCCE 2006 plan, evidence)

Georeferenced from `bcce_2006_wthr_2nd_floor_northup.jpg` with x = -38.5 + (px-85)/13.28, y = 30.7 - (py-148)/13.25 (accuracy about +-0.6 m).

- **Corridor ring 2H03 / 2H02:**
  - south corridor y -20.0..-17.0 (x -29.5..29.6);
  - west corridor x -29.5..-26.8 (y -20.0..19.6);
  - north upper corridor y 17.7..19.6 (x -29.5..29.6);
  - north lower corridor y 5.3..8.7 along the hall's north wall (x -26.8..26.6);
  - east corridor x 26.6..29.6 (y -20.0..19.6).
- **Ranges:**
  - north range y 19.6..30.7: rooms 250 A-C, 248 A/B, 248, 236 A/B, 234, 232, 231, 230 A/B, 225 B;
  - inner north band y 8.7..17.7: 245, 242 (large lab), central stair 238, 229, 228, 227, 225;
  - west range x -38.5..-29.5: 255, 258, 265 A-E, 268, restroom M (SW);
  - south range y -28.3..-20.0: 273 A-C, 277, 279 A (SW); 285, 281 A-C (pavilion W); main lobby (pavilion centre); 201 (pavilion E); 206, 208, 210 A/B (SE);
  - east range x 29.6..38.5: WTHR 214, 212, 211;
  - NE block: WTHR 217 (x 18.4..27.8, y 9.0..20.7), rooms C/E/F/G (x 28.5..38.3, y 10.2..29.8);
  - central strip: 261 A-D and 262 (x -26.5..-9.5, y -3.3..5.3), shaft 262 B (x -14..-9.5, y -11..-3.3), 221 A-E (x 9.5..26.6, y -3.3..5.3), 299 R (x 9.5..12, y -16.6..-11).
- **Vertical circulation:**
  - central north stair x -5.0..-2.4, y 9.0..16.3;
  - stair SW of WTHR 200 x -13.6..-9.9, y -16.6..-11.0;
  - west stairs at the west wall (x -37.4..-34.7, y 6.0..8.7) and SW (x -37.7..-35.1, y -20.0..-17.8);
  - SE stair x 32.7..36.0, y -19.7..-17.8;
  - north stair near 230 A (x 7.1..9.3, y 19.2..23.0);
  - elevator at the south corridor just SE of WTHR 200 (about x 9.3..12.3, y -16.6..-18.5). The accessibility route from the east entrance ("first left, end of the hallway turn right, elevator on the right") agrees.
- **Main lobby** in the pavilion x -4.2..4.4, y -31.0..-20.0, with stair arrows: split-level entry (see section 6). The model puts the lobby side walls on the portico pilaster centres, x +-4.95 (within the +-0.6 m plan accuracy and in line with the facade bays).
- **Links to Brown** from the east range at y ~17-21 and y ~3.4-6.4 (connector outside the asset ring; wall openings only).

## 4. Floors 1, 3, 4, 5 and Basement (`purdue_chem_floorplan_b..5`, CAD evidence)

Georeferenced from Purdue Chemistry's official CAD sheets (`wthr_floorplan_b.jpg` .. `wthr_floorplan_5.jpg`, north up; outer wall bounds `x = -38.47..+38.55 m, y = -28.38..+30.67 m`):

- **1st floor (`FFL -0.6 m`, `wthr_floorplan_1.jpg`, calibrated local-metre grid in `sources/wthr_200_and_court_rooms_grid.jpg`):**
  - **Under & north of West light court (`x -26.5..-14.0`):**
    - **`WTHR 172`** (`x -26.5..-14.0, y -16.0..-1.7 m`, directly under the West light court; 151 stations, **12 tiered rows `A–L`**): **chalkboard/front is on the NORTH wall (`y = -1.7 m`, rows face NORTH `+Y` and rise southward toward `y = -16.0 m`)**; doors: West wall into `1H03` (`y ~ -2.8 m` single front-west, `y ~ -13.0 m` double rear-west), South wall into `1H03` (`x ~ -25.5 m` and `x ~ -15.0 m` rear corner single doors flanking shortened rows `K–L`), and front-east prep door at `x = -14.0, y ~ -2.3 m` into `162B`.
    - **`WTHR 160`** (`x -26.5..-14.0, y -1.7..+5.3 m`, immediately north of `172` under `261/360`; 61 stations, **8 tiered rows `A–H`** split by a central aisle): **chalkboard/front is on the EAST wall (`x = -14.0 m`, backed against prep `162/162A`; rows face EAST `+X` and rise westward toward `x = -26.5 m`)**; doors: rear NW corridor single door on West wall at `x = -26.5, y ~ +4.3 m` (into `1H03`, matching the rear-left corner cutout above `F1–F4` on `registrar_seating_wthr_sheet.jpg`), front-north prep door on East wall at `x = -14.0, y ~ +2.8 m` (into `162A`), and front-south prep door at `x ~ -14.8, y = -1.7 m` (into `162`).
  - **Under & north of East light court (`x +14.0..+26.6`):**
    - **`WTHR 104`** (`x +14.0..+26.6, y -16.0..-2.5 m`, directly under the East light court; 138 stations, **9 tiered rows `A–I`**, raised solid acoustic ceiling cloud; `jwmcq_wthr104_wthr320_2015`): **chalkboard/front is on the NORTH wall (`y = -2.5 m`, backed against `121` Demo Prep; rows face NORTH `+Y` and rise southward toward `y = -16.0 m`)**; doors: front-east single door on East wall at `x = +26.6, y ~ -3.2 m` (`1H02`), front-west prep single door on North wall at `x ~ +14.8, y = -2.5 m` (`121`), mid-east double door on East wall at `x = +26.6, y ~ -10.4 m` (`1H02`), and two rear single doors on South wall at `x ~ +25.8 m` and `x ~ +14.6 m, y = -16.0 m` (`1H01/1H02`).
    - **`WTHR 121`** Demo Prep (`x +9.5..+18.5, y -2.5..+5.3` + south leg `x +9.5..+14.0, y -8.5..-2.5`) & **`WTHR 120`** Outreach (`x +18.5..+24.5, y -2.5..+5.3`).
  - **Under WTHR 200 (`x -9.5..+9.5`):** flat front stage/pit `200` (`y +0.1..+5.3 m`), under-rake `199T` (`y -5.6..+0.1`), `182A` (`y -8.7..-5.6`), and `182 / 183` (`y -16.0..-8.7`, behind the **1st-floor Nobel Laureate bust display** facing `1S01/1H01`; `leighty_commons_2.jpg`).
  - **Perimeter ranges:** SW teaching lab `WTHR 175` (`x -33..-15, y -28.3..-20`) & `173A/B` (SW corner); `101` X-Ray (`x +4.4..+13, y -31..-20`); `107A-E` & `110A/B` (SE); `114` ITaP (`x 29.6..38.5, y -14..+3.7`); east wheelchair double entrance into `1H02` (`y ~ +4.8`); `116/117` Chemistry Resource Room (`NE block`); north shops/stores `141A / 127` & loading dock; west Mass Spec `165 / 168 / 144 / 152` & west double-door exit at Stair `1S05` (`y ~ +7.3`).
- **3rd floor (`FFL +6.6 m`, `wthr_floorplan_3.jpg`, calibrated grid in `sources/wthr_281_and_mellon_library_grid.jpg`):**
  - **WTHR 200 Balcony (`300`):** 4 curved tiered rows (`Rows S–V`) overhanging the south end of WTHR 200 (`y = -16.6 m` rear wall to curved front parapet at **`y ~ -10.8 m` at `x = +-9.5 m` and `y ~ -12.4 m` at `x = 0 m`, mean chord `y ~ -11.6 m`**), entered via two doors (`x ~ +-4.5, y = -16.6`) from south corridor `3H01` (`registrar_seating_wthr200.jpg`).
  - **M. G. Mellon Library of Chemistry (`301 / 301D`, single-height `FFL +6.6..+10.6 m`, archival interior photo `pbuildings:2368` in `sources/earchives_wthr_interiors_sheet.jpg`):**
    - **`301` Main Reading Room (`x -4.8..+14.1, y -31.0..-20.2`):** single-height (`401A-C` & `402` sit on a solid 4th-floor slab directly above); recessed north double entrance door from `3H01` at `x ~ -0.8..+1.0, y = -22.8`; two free-standing rectangular piers/bookcase islands at `(x ~ +5.8, y ~ -23.2)` and `(x ~ +11.8, y ~ -23.2)`. `pbuildings:2368` shows full-height dark-stained wood glazed bookcases with rolling library ladder along the walls, shallow coffered plaster ceiling with stem globe pendants, and long dark-wood reading tables with chairs.
    - **`301D` West Stack Room (`x -20.2..-4.8, y -31.0..-28.3..-20.2`, labeled `"(301F ABOVE)"` for an internal mid-height stack tier inside the 4.0 m story):** separated from `301` by a N–S partition at `x = -4.8 m` (interconnecting door at `y ~ -29.2`) with a **straight N–S internal stair at `x = -6.0..-4.8, y = -28.5..-23.8`** rising to 4th-floor `482 / 401A`; small north offices `301A` (`x -8.2..-1.8`) and `301B/C` (`x -14.1..-8.2`) along `y -22.8..-20.2`.
  - **NMR Facility (`365, 367B, 369`):** along the **West range** (`x -38.5..-29.5, y -16.0..+5.3`).
  - **Other major suites:** `WTHR 320` classroom (`x 14.0..26.6, y -3.3..+5.3`, 6 south windows into East court; `jwmcq_wthr104_wthr320_2015`), Biology `316/317` (NE block) & `312/313` (east range), labs `345 / 327 / 333 / 354 / 358` (north/NW), `373 / 377` (SW), `305–310B` (SE).
- **4th floor (`FFL +10.6 m`, `wthr_floorplan_4.jpg`):** full corridor ring (`499A/B/C/F/K/L`); Mellon Library upper level **`482` (`x -19.5..-5.2, y -31.0..-28.3..-20.2`)** + three N–S rooms **`401A / 401B / 401C` (`x -5.2..+7.5, y -31.0..-20.2`)** & `402` (`x +7.5..+14.1`); open WTHR 200 roof well (`x -9.5..+9.5, y -16.6..+5.3`) and W/E courts; research labs `413, 415/417/419/423 (NE), 427/430/440/450 (N), 454/465 (W), 475 (SW), 405/410 (SE)`.
- **5th floor attic (`FFL +14.5 m`, `wthr_floorplan_5.jpg`):** inset knee walls ~2.5–3.0 m inside the outer wall line under the sloped tile band; structural column grid; **TA offices `501–505`** (`x -9.5..+3.5, y -19.5..-16.6`, 5 windows into WTHR 200 well); **Library Storage `506 / 596A`** (SE); **Swihart/Safety `560` & `562`** (`x -26.5..-9.5, y -3.3..+5.3`); rooms `537, 535, 527` (N), `516, 513` (E), `565` (W). Reached by Stairs `S1` (central N), `S2` (`599S`), `S3` (`599J`), `S6`, and Elevator; **SW stair and SE stair terminate at the 4th floor** (absent on `wthr_floorplan_5.jpg`).
- **SW stair (`1S06 / 2S06 / 3S06 / 499P`) and SE stair (`1S02 / 2S02 / 3S02 / 499Q`):**
  - **SW stair:** `x -38.3..-33.0, y -20.0..-17.5` (8.3 m north of south facade, against West wall at pilastered bay `y ~ -19.0`), running Basement -> 4th floor. Floor landings are at the east (corridor) end; west mid-landings face the West wall (Row D is a solid grey infill panel in modern `oep_wthr_png`; Rows C, B, A are clear 6/6 windows, so keep mid-landings >=0.5–0.7 m back from the glass or aligned with sash meeting rails).
  - **SE stair:** `x +31.8..+38.3, y -20.0..-17.3` (8.1 m north of south facade), switchback running Basement -> 4th floor, discharging on **Floor 1 directly through the at-grade double-leaf limestone/lantern East doorway at `Col E-3` (`y ~ -19.0 m`)** (`sources/east_door_1s02_and_east_facade_1411.jpg`).

## 5. WTHR 200 lecture hall and 3rd-floor Balcony 300 (signature space)

- **Evidence (`purdue_chem_floorplan_1..3`, `registrar_seating_charts_wthr`, `sources/wthr_200_and_court_rooms_grid.jpg`):**
  - Outline `x -9.5..+9.5, y -16.6..+5.3`; **486 stations total** (41 left-handed; exam capacity 264), **35 ft (`10.67 m`) chalkboard** + 1 large AV projection screen on the **north** wall (`y ~ +5.3`), with front corner prep doors (`x ~ +-8.8, y ~ +5.0`) to `162A` and `121`.
  - **Main floor (`FFL -0.6 m` front pit rising evenly to `+2.6 m` south entry):** **18 curved rows (`Rows A–R`)** with **smooth, unbroken riser spacing (~0.90 m horizontal pitch, ~0.18 m vertical rise per row, no mid-hall cross-aisle break)** starting at **`y ~ +1.6 m` (`x=0`, curving to `+2.8 m` at `x=+-9.5`, `FFL -0.6 m`)** through `Row Q` (`y ~ -13.8 m` at `x=0`) plus short side-only **`Row R`** (`R1–R4` W, `R5–R8` E at `y ~ -14.8 m`) flanking central projection booth **`200A` (`x -1.6..+1.6, y -16.6..-14.2`)** and the `+2.6 m` rear aisle inside the two south double doors (`x ~ -4.5` and `+4.5, y = -16.6`). Divided into **3 seating sections** by **2 radial aisles**.
  - **3rd-floor Balcony (`Balcony 300`, `wthr_floorplan_3.jpg` & `registrar_seating_wthr200.jpg`):** **4 curved tiered rows (`Rows S–V`)** in 3 sections overhanging `y = -16.6 m` to a **curved front parapet at `y ~ -10.8 m` (`x = +-9.5 m`) bowing south to `y ~ -12.4 m` (`x = 0 m`, mean `y ~ -11.6 m`)**, entered from two `3H01` doors at `FFL +6.6 m`.
- **Vertical section & ceiling constraint:** Clearing the 4-tier balcony (`top tier z ~ +7.3–7.5 m`) places the ceiling at **`z ~ 10.0–10.4 m`** under the `11.3 m` LiDAR roof deck (and below `11.9 m` 4th-floor well window sills). No interior photo or ceiling profile drawing of WTHR 200 survives in public sources (ceiling form — flat vs stepped — is an unverified estimate).

## 6. Main entrance, stair hall `1S01 / 2S01`, and Leighty Commons (signature space)

- **Evidence (`purdue_chem_floorplan_1..2`, `leighty_commons_gallery_1_6`, `earchives_pbuildings_interiors_lobby_and_library` [`1404, 1405, 1406, 1410`], `audit/wetherill_lab/reference_commons.jpg`):**
  - **Split-level stair geometry (`wthr_floorplan_1..2.jpg` + archival photos `pbuildings:1405, 1406, 1410`):**
    - South portico doors enter **Vestibule `185A`** (`x -4.4..+4.4, y -31.0..-27.2`, landing `+0.80 m`; archival photos `1405/1410` show cream terrazzo diagonal panels with a central dark-marble 8-pointed interlocking star medallion).
    - **Central flight (`x ~ -1.8..+1.8, y -27.2..-24.8`) goes DOWN** northwards between solid polished dark-veined marble cheek balustrades (with central handrail) from `+0.80 m` to **1st-floor lobby `1S01` (`FFL -0.60 m`)**, facing the **Brown & Negishi Nobel Laureate bronze busts** (`leighty_commons_2.jpg`) at `y ~ -16.6`.
    - **Two flanking side flights (`x -4.4..-2.8` and `+2.8..+4.4, y -27.2..-23.0`) go UP** northwards along dark-veined marble wainscoting to **2nd-floor corridor `2H01` (`FFL +2.60 m`)**, where three square marble piers frame three upper rectangular openings (`1404, 1405, 1410`).
  - **Camera pose & spatial reading of `commons1.jpg` (`reference_commons.jpg`, Request 8):**
    - Camera stands at **`FFL +2.6 m` inside west `201` (`approx. x = +5.8 m, y = -26.5 m, z = +3.8 m`), looking DUE WEST (`heading 270 deg`, `-X`)** across `201`'s study bar and east overlook parapet (`x = +4.4 m`) across the `2S01` void into **West Study Lounge `281`** (`leighty_commons_3.jpg`).
    - **Proof:** (1) South portico transom daylight enters from the left (`-Y`, matching `leighty_commons_molecule_south_thumb.jpg`); (2) Through the `x = -4.4 m` west portal sits `281`'s grey re-entrant column (`x ~ -14.1, y ~ -28.3`) carrying the **`3x3` Periodic Table `"CHEMISTRY"` framed print** (`C H Es / Mg I S / Ti Ra Y`) seen close-up in `leighty_commons_3.jpg`.
  - **Finishes & fixtures by zone:**
    - **`2S01` Entrance Stair Hall (`x -4.4..+4.4, y -30.6..-20.0`, ceiling `z ~ +6.25 m`):** Polished dark veined marble piers/wainscot; 2-step white plaster coffered ceiling with warm cove light and frosted-glass cylinder pendants (`commons1.jpg`; historic `1405` had opal globes); **20 ft (`6.096 m`) caffeine-molecule LED sculpture** suspended in `2S01` with its **long axis oriented NORTH–SOUTH (`along Y`)**.
    - **West Study Lounge `281` & Brown Archive `277` (`wthr_floorplan_2.jpg` 3x pixel calibration anchored on `SW-1..SW-7`, `sources/rr12_rr13_west19_belts_281_proof.jpg`, `RR12a-f`):**
      - **`277 | 281` partition & `277` (`Brown Archive`) extent (`RR12a, c, e`):** Window-anchored calibration (`15.405 px/m`) places the `277 | 281` N–S partition at **`x = -21.1 m`** (`-21.09 m`, cleanly on the `SW-5 | SW-6` pier, correcting the earlier `-22.2 m` left-margin offset), with the `281 -> 277` single door at **`y ~ -22.1..-22.6 m`** (swinging west into `277`, matching the doorway right of the 2 framed prints & fire strobe in `commons1.jpg`). **`277` (`Herbert C. Brown Archive`, archive/office)** spans **`x = -26.0..-21.1 m`** (`SW-4` & `SW-5` windows), plus narrow closets `277A/B` (`x = -27.5..-26.0 m`) on the `SW-3 | SW-4` pier (putting the `273C | 277` suite boundary on the `SW-3 | SW-4` pier at `x ~ -26.6..-27.5 m`).
      - **South-west 2nd-floor corridor (`2H03`, `y = -20.0 m`) doors (`RR12b`):** Reading directly off `wthr_floorplan_2.jpg` (`sources/rr12_rr13_west19_belts_281_proof.jpg`): `273` door at `x ~ -28.3..-29.4 m`, `277` door at **`x ~ -22.3 m`**, `281` west door at **`x ~ -15.4 m`**, and `281` north-alcove door at **`x ~ -12.0 m`** (zero doors at `-18.5 m` or `-9.4 m`).
      - **North alcove & enclosed utility/office room (`RR12f`):** Comparing `bcce_2006` (`pre-2014 Room 285`) with `wthr_floorplan_2.jpg`: `x = -13.3..-8.0, y = -20.0..-22.3` is coloured blue (`281` entry alcove from the `-12.0` door), bounded on the west by a short partition at **`x ~ -13.3 m` (`y = -20.0..-22.5`, ending at a square column)** and screened on the south by a `~0.55 m` white partition/built-in bar at **`x = -11.3..-8.0, y = -22.3..-22.9`** (leaving an open pass-through at `x = -12.9..-11.3`), while **`x = -8.0..-4.4, y = -20.0..-22.6` is coloured WHITE (enclosed room outside `281`, remnant of `285`, with a south door at `x ~ -6.0 m`)**. No photo shows inside `y > -23 m`.
      - **Lighting (`RR12d` — projective & occlusion correction):** **`commons1.jpg` (`reference_commons.jpg`) shows 3 chartreuse/yellow cylindrical drum pendants hanging just inside the `x = -4.4 m` west portal at `x ~ -5.6 m` (`y ~ -28.0, -27.1, -26.2 m, z ~ +4.58 m`)** — proven both by the modeler's 60 mm camera projection (`px 200/272/355`) and by direct visual occlusion in `reference_commons.jpg` where Drum #3 (`px 355`) hangs in front of the mid-room linear white LED bar (`x ~ -8..-13 m`) and its stem attaches to the foreground portal bulkhead (the curved yellow rim at top-right of `commons3.jpg` is one of these same `x ~ -5.6` drums behind/above the camera; **zero drums hang over the N–S high counter or in the rear-west zone**).
    - **South Corridor `2H01` (`y -20.0..-17.0`, `leighty_commons_5.jpg` & `6.jpg`):** Curved backlit blue-disc **Multimedia Display** (`"Shaping the Future Through Chemistry"`) centered at `x -3.1..+3.3, y -16.8` between WTHR 200's two south double doors; **4 high-back grey/teal charging booths** along `x +5.6..+9.8, y -16.8`.
    - **Catalyst Café `201` (`x +4.4..+14.1, y -31.0..-20.0`, `leighty_commons_4.jpg` & `6.jpg`):** West strip (`x +4.4..+6.8`) holds the east study bar overlooking `2S01`; east/north portion holds Catalyst Café with bright teal walls, curved wood-slat ceiling canopy projecting into `2H01`, curved corrugated-metal/white counter, and chalkboard menu.

## 7. Labs, classrooms, materials and lighting

- **Classrooms (`jwmcq_wthr104_wthr320_2015`):** `WTHR 104` has dark grey carpet steps with aisle handrails, tan upholstered fixed seats, wood/acoustic upper wall panels, wood/orange front demo bench with black phenolic top, wide chalkboard, and 2x2 suspended acoustic ceiling with linear LEDs.
- **Research rooms/labs (`sergeev_1999_jan_chem_lab.jpg` + department pages):** Cream/off-white painted walls (`~(0.75, 0.73, 0.67)`), dark bronze/charcoal window frames, oak casework/shelving, black phenolic lab tops, corridor-side fume hoods. Everything stays >=0.5 m clear of exterior glazing.

## 8. Remaining minor interior uncertainties

No public interior photograph of **WTHR 200** itself (only its official 18-row + 4-row balcony Registrar seating chart and Floor 1–3 CAD plans) or of a wet synthetic lab bench aisle inside WTHR was located on public pages (course portals are login-gated). Section rake heights and lab bench spacing remain evidence-constrained estimates.

## Below grade (not modelled: sp_render ground constraint)

- **Level:** Basement (`FFL ~ -4.2 m`, ceiling `~ -0.95 m`), documented on official Purdue CAD sheet **`wthr_floorplan_b.jpg`** (`purdue_chem_floorplan_b`).
- **Evidence (`wthr_floorplan_b.jpg`):** Houses **Machine Shop `73, 75, 77`** (SW), **Kenttamaa labs `54, 55A-E`** (W/NW, with **west Service Tunnel** exit), **Maintenance Shop `40` & Vacuum Pump** (N central), **Cooks labs `61, 62, 63A-E`** (under WTHR 200), **Stores/Storage `27D-F` & `16C-E`** (NE), **Cooks/Inproteo tunnel `B102 / B103 / B199C` to Brown Chemistry** (E), and **three unexcavated earth zones** (`UNEXCAVATED` under the East light court, north of it, and under the SE wing). Served by central N stair, S2, west stair, SW stair, SE stair, and elevators.
- **Exterior:** No basement windows, areaways, or light wells appear on any exterior face; lowest exterior window row D (`sill -0.24 m`) serves the 1st floor (`FFL -0.6 m`).
- **Model:** Omitted from geometry per `AGENT_BRIEF.md` section 1.5 (`sp_render` ground-plane constraint); lowest asset Z stays at grade (`-0.62 m`).

## 9. Model notes (second-pass r01 / r02 alignment)

- **Modeler update note (2026-12-07 18:25Z):** For `r01`, the modeler has already re-finished the main lobby with dark burgundy veined marble cladding/piers, a white 2-step coffered ceiling with warm cove light, and 8 glass-cylinder pendants (replacing the earlier oak wainscot draft), and added the **SE stair as `S7`** (switchback running E–W, Floors 1–4).
- **Recommended updates for current/next build from newly retrieved CAD & photo evidence:**
  1. **South-West wing exterior/interior window alignment (`RR10` / `RR11a` reconciled):** Keep **7 window columns (`~3.17 m` pitch, `x ~ -35.0..-16.0`)** on the South-West wing matching the 7 columns on the South-East wing (`sources/south_west_wing_7_cols_proof.jpg`), with `WILLSTATTER, VAN'T HOFF, LEWIS, LAVOISIER, GOMBERG` on `SW-1..SW-5` (W->E), **plain/blank recessed limestone panels on `SW-6` & `SW-7`** (occluded in `purdue_front.jpg`, illegible at 21–28 px in `oep_wthr_png`/`pbuildings:1170`), and `BUNSEN, CURIE, DALTON, FARADAY, GIBBS, PASTEUR, RAMSAY` on `SE-1..SE-7` (W->E).
  2. **Main entrance stairs & Commons (`185A / 1S01 / 2S01 / 281 / 201`):** Center flight **DOWN** to `1S01` Nobel busts and two side flights **UP** to `2H01` (`pbuildings:1405, 1406, 1410`); open portals in `x = +-4.4 m` walls into **West Study Lounge `281`** (`x = -21.1..-4.4 m`, `3x3` `"CHEMISTRY"` Periodic Table print on `x ~ -14.1` pier, **3 yellow drum pendants just inside west portal at `x ~ -5.6 m`**) and **East overlook bar / Catalyst Café `201`**; N–S 6.096 m caffeine sculpture; blue-disc `"Shaping the Future Through Chemistry"` wall between WTHR 200's two south doors.
  3. **WTHR 200 + Balcony 300, 1st-floor lecture halls & Mellon Library:** Smoothly rising 18-row rake (`Rows A–R`, `-0.6 -> +2.6 m`, `y ~ +1.6 -> -14.8 m`) + 4-row 3rd-floor **`Balcony 300`** (`front edge y ~ -10.8..-12.4 m, mean -11.6 m`) + ceiling **`z ~ 10.0–10.4 m`**; **`WTHR 104`** (`y -16.0..-2.5`, 9 rows facing **North**) under East court; **`WTHR 172`** (`y -16.0..-1.7`, 12 rows facing **North**) under West court; **`WTHR 160`** (`y -1.7..+5.3`, 8 rows facing **East**) north of `172`; single-height **Mellon Library `301/301D`** (Floor 3, internal stair at `x = -6.0..-4.8` up to `482/401A`, glazed wood bookcases & reading tables per `pbuildings:2368`); **SW stair** (`Floors 1–4`).
