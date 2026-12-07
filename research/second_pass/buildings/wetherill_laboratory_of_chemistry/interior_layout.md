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

- **1st floor (`FFL -0.6 m`, `wthr_floorplan_1.jpg`):**
  - **Under West light court (`x -26.5..-14.0, y -17.0..-3.3`):** **WTHR 160** in the north half (`y -9.5..-3.3`, 61 stations, **8 tiered rows** split by a central aisle, 20 ft chalkboard; `registrar_seating_charts_wthr`) and **WTHR 172** in the south half (`y -17.0..-9.5`, 151 stations, **12 tiered rows**, 30 ft chalkboard, dual screens).
  - **Under East light court & north strip:** **WTHR 104** (`x 13.5..26.6, y -17.0..-8.5`, 138 stations, **9 tiered rows**, 24 ft chalkboard, raised solid acoustic ceiling cloud; `jwmcq_wthr104_wthr320_2015`); **WTHR 121** Demo Prep (`x 9.5..18.5, y -8.5..+5.3`, connecting directly to WTHR 200's north bench); **WTHR 120** Outreach (`x 18.5..23.5, y -3.3..+5.3`).
  - **Under WTHR 200 (`x -9.5..+9.5`):** front pit `200` (`y 0..+5.3`), under-rake `199T / 182A` (`y -11..0`), and `182 / 183` (`y -16.6..-11`, storage behind the **1st-floor Nobel Laureate bust display** facing `1S01/1H01`; `leighty_commons_2.jpg`).
  - **Perimeter ranges:** SW teaching lab `WTHR 175` (`x -33..-15, y -28.3..-20`) & `173A/B` (SW corner); `101` X-Ray (`x +4.4..+13, y -31..-20`); `107A-E` & `110A/B` (SE); `114` ITaP (`x 29.6..38.5, y -14..+3.7`); east wheelchair double entrance into `1H02` (`y ~ +4.2..+6.2`); `116/117` Chemistry Resource Room (`NE block`); north shops/stores `141A / 127` & loading dock; west Mass Spec `165 / 168 / 144 / 152` & west exit at Stair `1S05` (`y ~ +6..+8.7`).
- **3rd floor (`FFL +6.6 m`, `wthr_floorplan_3.jpg`):**
  - **WTHR 200 Balcony (`300`):** 4 curved tiered rows (`x -9.5..+9.5, y -16.6..-11.5`) overhanging the rear of WTHR 200, entered via two doors from south corridor `3H01` (`marked "Balcony 200"`; `registrar_seating_charts_wthr`).
  - **M. G. Mellon Library of Chemistry (`301 / 301D`):** occupies the entire South Pavilion & inner SW bay (`x -20.5..+14.5, y -31.0..-20.0`), with an internal stair at `x ~ -4.8` rising to 4th-floor `482 / 401`.
  - **NMR Facility (`365, 367B, 369`):** along the **West range** (`x -38.5..-29.5, y -16.0..+5.3`).
  - **Other major suites:** `WTHR 320` classroom (`x 14.0..26.6, y -3.3..+5.3`, 6 south windows into East court; `jwmcq_wthr104_wthr320_2015`), Biology `316/317` (NE block) & `312/313` (east range), labs `345 / 327 / 333 / 354 / 358` (north/NW), `373 / 377` (SW), `305–310B` (SE).
- **4th floor (`FFL +10.6 m`, `wthr_floorplan_4.jpg`):** full corridor ring (`499A/B/C/F/K/L`); Mellon Library upper level `482 / 401` in South Pavilion; open WTHR 200 roof well (`x -9.5..+9.5, y -16.6..+5.3`) and W/E courts; research labs `413, 415/417/419/423 (NE), 427/430/440/450 (N), 454/465 (W), 475 (SW), 402/405/410 (SE)`.
- **5th floor attic (`FFL +14.5 m`, `wthr_floorplan_5.jpg`):** inset knee walls ~2.5–3.0 m inside the outer wall line under the sloped tile band; structural column grid; **TA offices `501–505`** (`x -9.5..+3.5, y -19.5..-16.6`, 5 windows into WTHR 200 well); **Library Storage `506 / 596A`** (SE); **Swihart/Safety `560` & `562`** (`x -26.5..-9.5, y -3.3..+5.3`); rooms `537, 535, 527` (N), `516, 513` (E), `565` (W). Reached by Stairs `S1` (central N), `S2` (`599S`), `S3` (`599J`), `S6`, and Elevator; **SW stair and SE stair terminate at the 4th floor** (absent on `wthr_floorplan_5.jpg`).
- **SW stair (`1S06 / 2S06 / 3S06 / 499P`) and SE stair (`1S02 / 2S02 / 3S02 / 499Q`):**
  - **SW stair:** `x -38.3..-33.0, y -20.0..-17.5` (8.3 m north of south facade, against West wall at pilastered bay `y ~ -19.5`), running Basement -> 4th floor. Floor landings are at the east (corridor) end; west mid-landings face the West wall (Row D is a solid grey panel on Floor 1; Rows C, B, A are clear 6/6 windows in `oep_west_facade_zoom.jpg`, so any mid-landing must stay >=0.5–0.7 m back from the glass as an open stairwell edge or align behind the heavy sash meeting rail).
  - **SE stair:** `x +31.8..+38.3, y -20.0..-17.3` (8.1 m north of south facade), switchback running Basement -> 4th floor, discharging on **Floor 1 directly through the lantern-flanked East exterior doorway at `y ~ -18.5`** (`zoom_se_east_3x.jpg` + `wthr_floorplan_1.jpg`).

## 5. WTHR 200 lecture hall and 3rd-floor Balcony 300 (signature space)

- **Evidence (`purdue_chem_floorplan_1..3`, `registrar_seating_charts_wthr`):**
  - Outline `x -9.5..+9.5, y -16.6..+5.3`; **486 stations total** (41 left-handed; exam capacity 264), **35 ft (`10.67 m`) chalkboard** + 1 large AV projection screen on the **north** wall (`y ~ +5.3`).
  - **Main floor (`FFL -0.6 m` front pit rising to `+2.6 m` south entry):** **18 curved rows (`Rows A–R`)** divided into **3 seating sections** (4–10 seats side sections, 8–10 center) by **2 radial aisles** aligned with the two south double doors (`x -5.4..-3.1` and `+3.3..+5.6`), wrapping around rear projection booth `200A` (`x -1.2..+1.2, y -16.6..-14.4`). Accessible wheelchair spaces at Row A ends and Row P center.
  - **3rd-floor Balcony (`Balcony 300` / `Balcony 200`, `wthr_floorplan_3.jpg` & `registrar_seating_wthr200.jpg`):** **4 curved tiered rows (`Rows S–V`)** in 3 sections overhanging `y ~ -16.6..-11.5`, entered from two 3rd-floor south corridor (`3H01`) doors at `FFL +6.6 m` flanking `399R` / Stair `3S07`.
- **Vertical section constraint (revises earlier `8.8 m` ceiling estimate):** Because `Balcony 300` enters at `FFL +6.6 m` and rises 4 tiers (`to z ~ +7.3–7.5 m`), the hall ceiling must clear the back balcony row by ~2.5–2.8 m, placing the **plaster ceiling at `z ~ 10.0–10.4 m`** (leaving ~0.9–1.3 m structure below the measured `11.3 m` LiDAR roof deck, and still clearing the `11.9 m` 4th-floor well window sills).

## 6. Main entrance, stair hall `1S01 / 2S01`, and Leighty Commons (signature space)

- **Evidence (`purdue_chem_floorplan_1..2`, `leighty_commons_gallery_1_6`, `audit/wetherill_lab/reference_commons.jpg`, `z_ludomir_thumbs.jpg`):**
  - **Split-level stair geometry (`wthr_floorplan_1.jpg` & `wthr_floorplan_2.jpg` — REVERSES earlier r01 estimate):**
    - South portico doors enter **Vestibule `185A`** (`x -4.4..+4.4, y -31.0..-27.2`, landing `+0.80 m`).
    - **Central flight (`x ~ -1.8..+1.8, y -27.2..-24.8`) goes DOWN** northwards from `+0.80 m` to the **1st-floor lobby `1S01` (`FFL -0.60 m`)**, directly facing the **Herbert C. Brown & Ei-ichi Negishi Nobel Laureate bronze busts** (`leighty_commons_2.jpg`) installed against the wall underneath WTHR 200 (`y ~ -16.6`).
    - **Two flanking side flights (`x -4.4..-2.8` and `+2.8..+4.4, y -27.2..-23.0`) go UP** northwards along the outer marble walls to the **2nd-floor lobby/corridor `2H01` (`FFL +2.60 m`)**, framing central double-height void **`2S01 OPEN TO BELOW`** (closed on its north edge at `y ~ -23.0, x -2.8..+2.8` by a balustrade between two square piers).
  - **Camera pose & spatial reading of `commons1.jpg` (`reference_commons.jpg`, answering Request 8):**
    - **Where `commons1.jpg` stands & looks:** Camera is at **`FFL +2.6 m` inside the west bay of `201` (`approx. x = +5.8 m, y = -26.5 m, z = +3.8 m`), looking DUE WEST (`heading 270 deg`, `-X`)** across a double-sided study bar (lime-green chairs, corrugated frosted tabletop divider) and the east overlook parapet (`x = +4.4 m`, maroon brick/stone base + frosted glass guardrail) across the `2S01` stair void (`x = -4.4..+4.4 m`) into **West Study Lounge `281`** (`WTHR Commons`, `leighty_commons_3.jpg`).
    - **Proof:** (1) Natural daylight enters from the **left (`-Y`, south portico transoms)**, confirmed by `leighty_commons_molecule_south_thumb.jpg` which looks south at those exact transoms behind the molecule; (2) Through the wide west portal at `x = -4.4 m` sits `281`'s grey structural column carrying the **exact same 4x4 colored Periodic Table framed print** seen close-up in `leighty_commons_3.jpg`, plus yellow-green rear walls, 4 yellow drum pendants, and a narrow wood-slat threshold soffit.
  - **Finishes & fixtures by zone:**
    - **`2S01` Entrance Stair Hall (`x -4.4..+4.4, y -30.6..-20.0`, ceiling at `z ~ +6.25 m`):** Full-height **dark burgundy/brown white-veined marble** (`Rosso Levanto / dark Emperador`) cladding on the corner/portal piers (`x = +-4.4`) and lower stair-hall walls (confirmed in `commons1.jpg`, `molecule_south_thumb`, and `z_ludomir_thumbs.jpg`); **2-step white plaster coffered ceiling with warm perimeter cove light** and **cylindrical frosted-glass pendant lights** (`commons1.jpg`); **20 ft (`6.096 m`) caffeine-molecule LED sculpture** (14 heavy-atom graph: matte black hubs/rods with glowing cyan, green, and coral-pink spheres) suspended on thin vertical cables in `2S01` (`center x ~ 0, y ~ -26.6, z ~ 4.8–5.5 m`) with its **6.096 m long axis oriented NORTH–SOUTH (`along Y`, spanning ~80% of the `7.6 m` portal width seen in `commons1.jpg`)**.
    - **West Study Lounge `281` (`x -20..-4.4, y -31.0..-20.0`, `leighty_commons_3.jpg`):** South 6/6 windows in deep splayed reveals, pale warm grey columns, chartreuse/yellow-green accent walls, dry-erase walls, suspended linear LED light bars, round café/study tables with lime-green chairs, and yellow drum pendants at the west end.
    - **South Corridor `2H01` (`y -20.0..-17.0`, `leighty_commons_5.jpg` & `6.jpg`):** Curved backlit blue-disc **Multimedia Display** (`"Shaping the Future Through Chemistry"` in glowing cyan/green channel letters + central screen) centered at `x -3.1..+3.3, y -16.8` **between WTHR 200's two wood double doors**; **4 high-back grey/teal charging booths** recessed along `x +5.6..+9.3, y -16.8` between WTHR 200's east door (`sign "LECTURE ROOM 200"`) and the Elevator (`x +9.3..+12.3`).
    - **Catalyst Café `201` (`x +4.4..+14.1, y -31.0..-20.0`, `leighty_commons_4.jpg` & `6.jpg`):** West strip (`x +4.4..+6.8`) holds the east study bar overlooking `2S01`; east/north portion holds Catalyst Café with **bright teal walls**, colorful `Catalyst café` wall logo + hanging Starbucks sign, **curved wood-slat ceiling canopy** projecting into `2H01`, curved corrugated-metal/white service counter with pastry case, mosaic backsplash, and chalkboard menu.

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
  1. **South-West wing exterior/interior window alignment:** Change South-West wing from 7 columns to **5 columns** (`~4.6 m` pitch) with names `WILLSTATTER, VAN'T HOFF, LEWIS, LAVOISIER, GOMBERG` (W->E), and place `BUNSEN, CURIE, DALTON, FARADAY, GIBBS, PASTEUR, RAMSAY` on the **7 South-East wing columns** (W->E).
  2. **Main entrance stairs & Commons (`185A / 1S01 / 2S01 / 281 / 201`):** Reverse entrance half-flights (**center flight DOWN** to `1S01` Nobel busts; **two side flights UP** to `2H01`), open portals in the `x = +-4.4 m` walls above marble/frosted-glass parapets into **West Study Lounge `281`** and **East overlook bar / Catalyst Café `201`**, orient the 6.096 m caffeine sculpture's long axis **N–S (`along Y`)** in `2S01`, and place the blue-disc `"Shaping the Future Through Chemistry"` wall between WTHR 200's two south doors.
  3. **WTHR 200 + Balcony 300 & 1st-floor lecture halls:** Add 4-row 3rd-floor **`Balcony 300`** (`FFL +6.6 m`) in WTHR 200 and raise WTHR 200's ceiling to **`z ~ 10.0–10.4 m`**; put **tiered `WTHR 104` (9 rows)** under the East court (with an **opaque** roof monitor curb above, not a laylight) and **tiered `WTHR 160` (8 rows) + `WTHR 172` (12 rows)** under the West court; add **SW stair** (`Floors 1–4`, keeping west mid-landing >=0.6 m clear behind the `y ~ -19.5` 6/6 glass).
