# Peirce Hall (`peirce_hall` / `PRCE`): second-pass consolidated findings (exterior-only)

Mode: **exterior-only** (brief 1.6, user instruction 2026-12-07 01:15 EST). Interior out of scope (`partial` interpretive interior preserved).
Local frame: asset frame of `modular/buildings/peirce_hall.blend` (`+X` east, `+Y` north, `+Z` up, metres; origin = campus XY `(-115.170644, -85.321301)`). Ground datum `189.87 m` NAVD88 (`LiDAR` class-2 median outside footprint).

Labels: **M** = measured from source (with method), **O** = directly observed in photo / 3-inch ortho, **E** = estimated/inferred from partial evidence, **A** = assumption by module analogy (no direct image).

---

## 1. Sources in hand (`audit/peirce_hall/second_pass/reference_index.json`)

| ID | File / Service | Resolution & Date | What it Proves |
|---|---|---|---|
| `P1-ORIG` | `audit/peirce_hall/second_pass/sources/purdue_events_peirce_west_original_1200x799.jpg` (Localist `/original/`, upgrading `478×310` `P1`) | `1200×799 px` (`36.5 px/m`), uploaded 2022-05-30 | Full west elevation (`3×3×3`), muntin counts, `~0.10 m` blind-panel reveals, `~55 mm` brick course pitch, calibrated brick/mortar/limestone/louvre sRGB |
| `PS-SIGN` | `../psychological_sciences/sources/psych_sciences_sign_2014_original.jpg` (Wikimedia Commons CC BY-SA 3.0) | `2448×3264 px`, 2014-04-01 | NW corner (`~3.0 m` blank), NW door (`~1.15 × 2.05 m` white surround + white upper louvre to `~0.92 m`), NW blind middle panels, sunlit brick |
| `WB-BANNER-2010` | `audit/peirce_hall/second_pass/sources/wayback_2010_psych_banner_north_face.jpg` (`psych.purdue.edu` banner via Wayback) | `707×300 px`, pre-2010-04-03 | **Unobscured North west segment:** proves NW group (`door + 2 ground windows`) **AND** previously unphotographed centre-west 3-bay group (`3 white double-hung ground windows` at `x ≈ -11.04, -9.50, -7.96` behind low hedge) |
| `WB-BLDG1-2002` | `audit/peirce_hall/second_pass/sources/wayback_2002_psych_building1_north_nw.jpg` (`psych.purdue.edu/gfx/building1.jpg` via Wayback) | `372×371 px`, pre-2001-02-02 | Sunlit North NW 3-bay group across all 3 rows + partial centre-west ground bays; sunlit brick colour cross-check |
| `SC-SV` & `SC-N-FAR` | `../stanley_coulter_hall/sources/streetview_northwest_context_2017.png` + `streetview_north_{close,middle,service}_2017.png` | `1280×720 px`, Sep 2017 | **Proves North-East segment (`x 7.2..17.3`) has 6 real tall glazed middle windows (`3+3`), NOT blind panels**; confirms East north & partial middle groups |
| `ORTHO-2013` | `audit/peirce_hall/second_pass/sources/indiana_gio_2013_ortho_3in_east_lean.jpg` + `evidence_2013_east_face_and_winge_annotated.jpg` | `0.0762 m/px` (3-in) IGIO leaf-off, 2013 (`dx = -1.46 m`, `dy = -0.08 m`) | **Proves East face (`x +19.65`) has all `3+3+3 = 9` top windows AND `3+3+3 = 9` tall glazed middle windows**; **proves `WingE` (`x +3.74`) has a 3-bay glazed group (`y = -7.75, -9.30, -10.85`, top + glazed middle rows)**; shows east areaway iron railing & sunlit `0.88 m` concrete pad |
| `ORTHO-2023` | `audit/peirce_hall/second_pass/sources/indiana_gio_2023_ortho_3in_south_lean.jpg` + `evidence_ortho_4way_projection_south.jpg` | `0.0762 m/px` (3-in) IGIO leaf-off, 2023-02-11 (`~16°` N lean) | Proves `MainS` 3 top windows (`-15.97, -14.37, -12.77`, `1.60 m` pitch) + 3 middle sill marks; `ProjS` solid off-white windowless cladding; `NotchN` 4 blind-middle bays (`5.39..10.01`) + 3 glazed-middle bays (`13.93..17.01`); `WingS`/`CL50` abutment |
| `ORTHO-2018` | `audit/peirce_hall/second_pass/sources/indiana_gio_2018_ortho_6in_nadir.jpg` + `evidence_roof_units_2018_2013_registered.jpg` | `0.1524 m/px` (6-in) IGIO true-nadir, 2018 | GIS-roof-edge-registered rooftop equipment coordinates (cross-checked with `ORTHO-2013` 3-in & `-0.5 m` X-registered `LIDAR`) & membrane colour `(108, 109, 98)` |
| `ORTHO-2005` | `audit/peirce_hall/second_pass/sources/indiana_gio_2005_ortho_6in_west_lean.jpg` | `0.1524 m/px` (6-in) IGIO W-lean, 2005 | Proves `ProjW` (`x = -10.0`) is solid off-white windowless cladding matching `ProjS` |
| `EARCH-2770` | `audit/peirce_hall/second_pass/sources/earchives_2770_2005_se_aerial_oblique_crop.jpg` | `2000×1362 px` full IIIF, c. 2005 | SE aerial oblique confirming Peirce upper orange-red brick, continuous coping, and tight `CL50` northern roof abutment |
| `SANBORN-1951` | `audit/peirce_hall/second_pass/sources/loc_sanborn_1951_sheet63_peirce_82b.jpg` (LoC Sanborn Sheet 63) | `100 ft = 1 in`, 1951 | Labels `82B` (Peirce): built 1934, `1B`, `20'` (`6.1 m`), fireproof concrete floor/roof, `16"` brick walls, central south neck (`WingS`) joining 1905 `2B` (`32'`) wing |
| `GIS-LIVE` | `audit/peirce_hall/second_pass/sources/purdue_gis_prce_neighbors_2026.geojson` + `purdue_gis_ada_entries_2026.geojson` | Official Purdue ArcGIS (`FID 506`) | Exact 13-decimal shared party-wall edge with `CL50` (`FID 534`) along `y = -12.71` (`x -18.80..+3.74`); elevations in feet: `F01=9.5 ft` (`2.90 m`), `F02=26.1 ft` (`7.96 m`), `F03=36.6 ft` (`11.16 m`), `R=37.0 ft` (`11.28 m`); zero `PRCE` ADA entrances |
| `LIDAR` | `data/lidar/in2018_29951885_12.peirce_hall_clip.laz` (`26,506` pts, 2018-04-20 QL2) | `±0.10 m` vertical | Zone heights, edge profiles (`+0.5 m` E shift vs GIS; GIS outline kept) |

---

## 2. Historic Phases & Structural Logic (`SANBORN-1951`, `GIS-LIVE`, `PSYC OEP-2026`)

1. **1934–1935 Base (`SANBORN-1951` `82B`):** Built as a fireproof (`Conc. Fl. & Rf., 16" Br. Walls`) north addition to the 1905 Physics Building (`82A`), originally `1B` (`20'` = `6.10 m` high-bay laboratory/lecture volume + basement) with a central south neck (`x -3.5..+3.74`, today's south wing). That explains why the western/central bays have **tall recessed brick blind panels (`3.7–6.6 m`)** where high-bay walls or later subdivided lecture spaces had no 2nd-floor vision windows, whereas the eastern bays (`NE` segment, `East` face, `WingE`, and `NotchN` east 3-bay group) have **full tall 2nd-floor windows**!
2. **1980 Addition & Vertical Expansion:** Added the 3rd floor (`F02 = 26.1 ft = 7.96 m` to `F03 = 36.6 ft = 11.16 m`, `R = 37.0 ft = 11.28 m` in `GIS-LIVE`) and the windowless pale-clad south elevator/mechanical shaft projection (`ProjS`/`ProjW`, `x -10.0..-3.5, y -9.0..-7.0`, roof `10.90 m`).
3. **1983 North Connector (`PSYC`):** `PSYC` south stem (`roof 12.6 m`) abuts `PRCE` north wall at `x -4.67..+4.67`; `PSYC OEP-2026` confirms fire doors connect to Peirce on floors 2 and 3 (`PSYC F02=9.3 ft / F03=26.2 ft` matching `PRCE F01=9.5 ft / F02=26.1 ft`).
4. **1989–1990 South Razing & `CL50` Party Wall:** The 1905 `2B` south wing was razed and replaced by `Class of 1950 Lecture Hall` (`CL50`, Scholer Corp.), built flush against `WingS` (`x -3.50..+3.74, y = -12.71`, `CL50` north block at `11.02–11.03 m`) and abutting the SW 1-storey louvred enclosure (`x -18.80..-3.50, y = -12.71`).

---

## 3. Massing, Roof & Dimensional Constraints (`M` = `LIDAR` / `GIS` / `ORTHO-2018`)

- **Footprint (`GIS`):** `x -19.65..+19.63 m`, `y -12.71..+12.71 m` (`LiDAR` points sit `~+0.5 m` east of GIS; GIS outline preserved).
- **Main block & wing roofs (`M`):** Membrane `10.81–10.85 m` (`p50`); mitred limestone coping `11.15–11.40 m` (`step_max_median` `11.28–11.38 m`; `GIS-LIVE` `R = 37.0 ft = 11.28 m`). High coping ring runs continuously along `N`, `E`, `NotchN`, `WingE`, `WingW` (`x = -3.50`), `MainS` (`y = -7.00` behind the south projection!), and `W`.
- **South projection (`x -10.00..-3.50, y -9.00..-7.00`) (`M` + `O`):** Inner roof `10.90 m` (`p50`), low perimeter edge trim `10.98–11.00 m` (`LIDAR`), dark membrane roof; **both `ProjS` (`ORTHO-2023`) and `ProjW` (`ORTHO-2005`) are uniform off-white/pale-buff windowless cladding** (`E`: smooth precast/stucco/metal panel).
- **SW 1-storey enclosure (`x -19.65..-10.0` for `y -12.71..-7.0`, plus `x -10.0..-3.5` for `y -12.71..-9.0`) (`M` + `O`):** Flat top `3.11 m`, south party curb `3.50 m` (`LIDAR`); west face (`P1-ORIG`) has overlapping light-grey horizontal louvres up to `~2.77 m` fascia, brick SW pier, pale inner pier, black steel fence & braced gate.
- **SE notch low pad (`x 5.8..11.8, y -9.5..-6.5`) (`M` + `O`):** `0.88 m` high (`LIDAR`), crisp off-white/light-grey flat concrete pad with transverse joint at `x ≈ 8.8 m` (`ORTHO-2013`).
- **Rooftop equipment (`M` = `ORTHO-2018` & `ORTHO-2013` registered directly to GIS roof coping edges `x -19.65..+19.63, y -12.71..+12.71` — removing the `~+0.5 m` EPSG/LiDAR datum offset and separating `2018` NNE vs `2013` NW shadows — see `evidence_roof_units_2018_2013_registered.jpg`):**
  1. **NW N–S HVAC/curb chain:** `x = -14.45..-12.95 m` (centre `-13.70 m`, width `~1.5 m`), `y = +3.5..+9.9 m` (`~6.4 m` curb/unit run: south box `y ≈ +3.5..+5.7`, middle curb `y ≈ +6.1..+7.8`, north mushroom exhaust hood `y ≈ +8.4..+9.9`; `y = +9.9..+10.7` in `2018` is NNE shadow; heights `11.9–12.84 m` in `-0.5 m` X-shifted `LIDAR`).
  2. **SW exhaust fan/hood + south pipe/flue:** `~1.4 × 1.4 m` upblast fan/curb centred at `(-10.9, -2.8)` (`x = -11.6..-10.2, y = -3.5..-2.1`; `2018` sunlit body extends slightly to `y ≈ -3.8..-2.4` with NNE shadow `-2.4..-0.7`; top `12.65 m`), with horizontal silver exhaust pipe/flue running south on stands along **`x ≈ -10.9 m`** (`~0.7–0.9 m` west of `ProjW`), crossing over the `MainS` coping (`y = -7.0 m`), and dropping down `MainS` to the `3.11 m` SW low-zone roof (`E` for stand details).
  3. **NE rooftop unit:** raised frame/curb at `x = +3.4..+4.6 m, y = +8.4..+10.0 m` (`11.55 m` `LIDAR`, thin NW corner vent/mast visible in `ORTHO-2013`), plus an adjacent lower white south hood/box at `y ≈ +7.4..+8.4 m` (`total footprint y ≈ +7.4..+10.0 m`).
  4. **SE-central small white vent:** centred at `(+5.8, +0.1)` (`x ≈ +5.5..+6.1, y ≈ -0.2..+0.4`, `~0.6 × 0.6 m` mushroom vent cap, height `~11.6 m`).

---

## 4. Per-Elevation Opening Schedule

| Face | Extent | Ground Row (`z ~ 0.25–2.05 m`) | Middle Row (`z ~ 3.70–6.60 m`) | Top Row (`z ~ 8.40–10.00 m`) | Basis |
|---|---|---|---|---|---|
| **West** (`x = -19.65`) | `y -7.0..+12.71` | **9** (`3×3` at `y = 8.70, 3.20, -2.35`, pitch `1.54 m`): white `3×2`-over-`1` double-hung; bay `y = 7.16` has white louvred upper sash | **9** recessed brick blind panels (`~0.10 m` reveal) + pale stone sills; south group shorter (`bottom ~4.6 m`) | **9** (`3×3`) white `6-over-6` sash | **M/O** (`P1-ORIG` `36.5 px/m`) |
| **North — West seg.** (`y = +12.71`) | `x -19.65..-4.67` | Blank `~3.0 m` from NW corner; **NW group** (`centre -15.15`, pitch `1.50 m`): **1 service door** (`~1.15×2.05 m` white surround, white upper louvre to `~0.92 m`) + **2** double-hung windows; **Centre-West group** (`-11.04, -9.50, -7.96`): **3** white double-hung windows | **NW group:** **3** blind panels + sills (`O`); **Centre-West group:** **3** blind panels + sills (`E`, hidden by canopy) | **NW group:** **3** `6-over-6` (`O`); **Centre-West:** **3** `6-over-6` (`E`) | **O** (`PS-SIGN`, `WB-BANNER-2010`, `WB-BLDG1-2002`) |
| **North — Connector** (`y = +12.71`) | `x -4.67..+4.67` | **0** (party wall to `PSYC`) | **0** (internal fire doors on F2) | **0** (internal fire doors on F3) | **M** (`GIS-LIVE`, `LIDAR`, `OEP`) |
| **North — East seg.** (`y = +12.71`) | `x +4.67..+19.63` | **6** (`3+3` at `7.96, 9.50, 11.04` & `13.76, 15.30, 16.84`) (`E`, behind hedge) | **6 REAL TALL GLAZED WINDOWS** (`3+3`, white double-hung matching East middle row — **NOT blind**) | **6** (`3+3`) white `6-over-6` | **O** (`SC-SV`) |
| **East** (`x = +19.63`) | `y -6.50..+12.71` | Blank `~1.9 m` from NE corner (red fire Siamese + black areaway railing `y +10.5..+11.8`); **9** (`3+3+3`) ground windows (`E`, in SC shadow) | **9 REAL TALL GLAZED WINDOWS** (`3+3+3` at group centres `8.70, 3.20, -2.35`, pitch `1.54 m`) | **9** (`3+3+3`) white `6-over-6` | **M/O** (`ORTHO-2013` `3-in`, `SC-SV`, `SC-N-FAR`) |
| **SE Notch North (`NotchN`)** (`y = -6.50`) | `x +3.74..+19.63` | **7** (`4+3`) (`E`, in shadow behind `0.88 m` pad) | **West 4 bays** (`5.39, 6.93, 8.47, 10.01`): **4 blind panels**; **East 3 bays** (`13.93, 15.47, 17.01`): **3 REAL TALL GLAZED WINDOWS** | **7** (`4` at `5.39..10.01` + `3` at `13.93..17.01`, pitch `1.54 m`) | **M/O** (`ORTHO-2023` `3-in`) |
| **SE Notch West (`WingE`)** (`x = +3.74`) | `y -12.71..-6.50` | **3** (`E`, in deep shadow) or blank | **3 REAL TALL GLAZED WINDOWS** at **`y = -7.75, -9.30, -10.85 m`** (`1.55 m` pitch)! | **3** white `6-over-6` at **`y = -7.75, -9.30, -10.85 m`**! | **M/O** (`ORTHO-2013` `3-in`, `dy = -0.08 m`) |
| **Wing South (`WingS`)** (`y = -12.71`) | `x -3.50..+3.74` | **0** (party wall into `CL50`) | **0** (party wall into `CL50`) | **0** (party wall into `CL50` `11.03 m` roof) | **M/O** (`GIS-LIVE`, `LIDAR`, `ORTHO-2018/2023`) |
| **Wing West (`WingW`)** (`x = -3.50`) | `y -12.71..-9.00` | Covered by `3.11 m` low zone | Unseen `3.7 m` pocket wall (`A`: 0 or 1 bay) | Unseen (`A`: 0 or 1 bay) | **A** (shadowed in all orthos) |
| **Projection (`ProjS`/`ProjW`)** | `x -10..-3.5, y -9..-7` | Covered by `3.11 m` low zone | **0** (solid off-white cladding) | **0** (solid off-white cladding to `11.00 m`) | **O/M** (`ORTHO-2023`, `ORTHO-2005`, `LIDAR`) |
| **Main South (`MainS`)** (`y = -7.00`) | `x -19.65..-10.00` | Covered by `3.11 m` low zone | **3** blind panels + pale sills at `x = -15.97, -14.37, -12.77` | **3** white `6-over-6` at `x = -15.97, -14.37, -12.77` (`1.60 m` pitch) | **M/O** (`ORTHO-2023` `3-in`) |

---

## 5. Calibrated Material & Colour Reference (`P1-ORIG` `1200×799` + Multi-Photo Cross-Check)

- **Brick (`P1-ORIG` sunlit West wall):**
  - Wall-average sRGB (brick + mortar at viewing distance): **`(161, 97, 82)` to `(173, 103, 87)`** mean (`(167, 106, 89)` to `(176, 111, 92)` median; **`R/G = 1.60–1.67`**, `R - G = 62–70`).
  - Individual warm brick core (`p70` warm pixels): **`(152–159, 57–69, 46–57)`** (saturated warm terracotta/orange-red).
  - Mortar joints: warm sandy tan/buff **`(188–195, 149–169, 131–158)`** (never stark white/grey), course pitch **`~55–57 mm`**, mortar fraction **`~15–17%`** of wall area.
  - Multi-photo cross-check: `WB-BLDG1-2002` sunlit `(139, 104, 91)` median; `WB-BANNER-2010` diffuse/shaded `(127, 88, 98)`; `PS-SIGN` sunlit orange-red; `ORTHO-2013` sunlit East wall `(195, 135, 105)`.
- **Limestone coping (`P1-ORIG` `y = 111..115`):** warm buff limestone **`(205, 185, 175)`** sunlit face (`(205, 199, 188)` top highlight).
- **Middle-panel limestone sills (`P1-ORIG` `y = 415..418`):** warm buff limestone **`(191–204, 156–170, 137–151)`**.
- **Base course (`0–0.62 m`, `P1-ORIG` & `WB-BANNER-2010`):** pale weathered limestone/concrete **`(206, 202, 190)` mean / `(237, 232, 228)` sunlit highlight** (cooler light grey-buff in shade on `WB-BANNER-2010`).
- **Window frames, muntins & NW door surround/louvre:** crisp painted off-white **`(225, 220, 216)`**.
- **Roof membrane (`ORTHO-2018` & `ORTHO-2023`):** mid-dark warm/olive grey **`(99–108, 97–109, 96–98)`** sRGB.
