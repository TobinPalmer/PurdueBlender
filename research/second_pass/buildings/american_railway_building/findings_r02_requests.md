# American Railway Building — Second-Pass Research Answers & Gap Evidence (2026-12-07)

Source IDs (`S01`–`S16`) refer to `audit/american_railway_building/second_pass/reference_index.json`. Committed reference snapshots sit in `audit/american_railway_building/second_pass/sources/`; full-resolution downloads and intermediate scripts sit in `cache/american_railway_building/refs/`.

---

## RESEARCH REQUEST 1 (Gap G01): NW Alley Face (`u_NW` from corner A -> corner D, 15.855 m)

- **New sources:**
  - `S11` (`sources/photo_flickr_2018_sw_nw_alley.jpg`, captured **2018-05-28** post-renovation, 853x1024): crisp sunlit view of NW bays 5 and 6 near corner D (`u_NW = 11.68` and `13.81 m`).
  - `S05` (`spoint_00` and `spoint_04` in `cache/american_railway_building/sources/`, **2017** post-renovation): interior wide views looking outward through all **six** NW upper arched windows.
  - `S12` (`sources/photo_flickr_2005_sw_nw_full.jpg`, **2005-11-19**): raking view along the entire 6-bay NW wall.
  - `S15` (`sources/ortho_indiana_2025_6in_leafon.jpg`, **summer 2025** CC0 6-inch ortho): unshadowed high-noon overhead of the entire NW alley floor right against the NW wall.
- **Measured / verified facts:**
  1. **Window treatments (both floors, post-2017):** Identical to SE (`S11`, `spoint_00`/`04`): matte-black / very dark bronze aluminium frames (~6 cm sightline, recessed ~4–6 cm); upper arches have dark semicircular fanlights, horizontal springing transom bars (`z = 5.37 m`), tall lightly tinted/clear vision panes (interior white roller shades partially drawn), lower horizontal bars (`z = 4.12 m`), short bottom panes, narrow rectangular limestone keystones (`~0.22 m` wide rising to `z = 6.675 m`), small limestone impost blocks, brick rowlock arch rings, and limestone sills; ground windows are single-pane rectangular units with frosted/pale-green glass, 3-course brick soldier lintels, and limestone sills.
  2. **Continuous frieze & base course:** Both frieze brick belts (lower vertical-soldier band `z = 6.68–7.035 m` and upper proud stretcher + rowlock belt `z = 7.615–7.83 m`), limestone corner blocks, cornice, parapet coping, and the 3-course (`~0.21 m`) vertical-soldier water-table base course near grade wrap continuously onto the NW face (`S11`).
  3. **Zero doors, zero window AC units, zero wall signage:** Confirmed across all 6 bays (`S02` plans, `S11`, `S12`, `S15`). All pre-2017 window AC units visible in `S12` (2005) and `S02` p.104 (pre-2015) were removed in the 2017 renovation.
  4. **NEW DISCOVERY — Active NW Frieze Louver Vent (`S11`, `sources/proof_sw_tablet_blocks_louver.jpg`):** While the pre-2015 SW frieze louver left of the tablet was **bricked in** during 2017 (brick patch visible in `S10` and `S11`), the **NW frieze retains an active dark bronze/black rectangular 8-blade louver vent** centred over the **6th NW arch (`u_NW = 13.81 m` from corner A, i.e., `2.05 m` from corner D)**:
     - Measured width: **~0.41 m** (`2 stretcher bricks` / ~6 vertical soldier columns; 1D homography `u_NW ≈ 13.44–14.08 m` includes dark brick reveal shadow; net louver frame is ~2 bricks = `0.41–0.43 m` centred on `u_NW = 13.81 m`).
     - Measured vertical span: **`z ≈ 7.10–7.60 m`** (`0.50 m` tall = 7 brick courses, starting 1 stretcher course above the `7.035 m` frieze band and rising to the `7.615 m` upper belt — same vertical zone as the SW tablet).
- **Remaining minor uncertainty:** Exterior masonry of NW bays 1–4 (`u_NW = 0–10 m`) post-2017 is seen from inside (`spoint_00`/`04`) and overhead (`S15`), not in a post-2017 ground oblique; `S02` p.104 shows no second frieze louver near corner A.

---

## RESEARCH REQUEST 2 (Gap G02): NE Short Face (`u_NE` from corner B -> corner A, 8.282 m) & FID 110 Equipment Yard

- **New / newly cross-checked sources:**
  - `S05` (`spoint_00` in cache, 1440x815): interior second-floor photo facing **NE** (`B->A`, verified by Mechanical Engineering's 1932 herringbone-brick spandrels seen directly outside the central arch!).
  - `S10` (`sources/photo_purdue_reenvisioning_2018_sw_se.jpg`): leaf-off 2017–2018 view showing the SE-side gate and adjacent fence beyond corner B.
  - `S14` (2023 3-inch CC0 ortho), `S15` (2025 6-inch leaf-on CC0 ortho), and `S16` (Purdue Historic Campus DB `OBJECTID=52`).
- **Measured / verified facts:**
  1. **NE upper windows (`rect - arch - rect` at `u_NE = 1.91, 4.14, 6.37 m`):** Directly photographed from inside in `spoint_00` (and foreshortened from outside in `S05` `spoint_02`). Confirms the **exact post-2017 black/dark-bronze sash divisions**: central 1.50 m round arch has semicircular fanlight, springing transom bar (`z = 5.43 m`), tall vision pane, and lower bar (`z = 4.12 m`); flanking 0.87 m rectangular windows have the single lower bar (`z = 4.12 m`).
  2. **NE ground windows (`u_NE = 1.89, 4.18 m` from B) & fence height:** `S05` (`spoint_02`) shows both ground-window soldier lintels and upper frame heads projecting above the ~1.95 m vertical-slat gate/fence; north half (`u_NE > 5 m`, Mechanical room on 2015 plans) is blank.
  3. **Yard fence materials reconciled (`S05`, `S10`, `S03`, `S15`):** On the SE front starting at corner B is the **tan/khaki-bronze vertical-slat double gate** (~1.95 m tall, `S05`, `S10`), while the NE/NW yard return and deeper enclosure use **dark bronze/black vertical-picket / slatted security fencing** (~1.95–2.0 m tall, `S10` far right, `S03`, `S15`), enclosing the 3.67 m projection (`FID 110`) aligned flush with the NW wall.
  4. **Small bronze canopy at far right of `S05` resolved (`S14`, `S15`):** Both orthophotos prove that the small square bronze canopy (~2.0 x 1.6 m) seen in the background at the far right of `S05` is attached to **Mechanical Engineering's south entrance (~8 m east of RAIL corner B)**, NOT part of `american_railway_building`. Do not model that canopy in RAIL.
  5. **Yard origin & equipment:** `S16` proves `FID 110` was added in **1997** (*"In 1997 an air conditioning unit was added to the American Railway building"*); 2015 plan `idx111` notes a chiller/mechanical tie-in, LiDAR (`S07`) measures `2.0–2.7 m` (p50 `2.49 m`), and `S15` (2025 ortho) shows a rectangular grey equipment pad/unit inside the fenced enclosure (note: the bright silver rectangle just SE of the gate in 2023 `S14` is a parked SUV/truck, absent in 2025 `S15`).
- **Remaining minor uncertainty:** Lower NE brick wall below the 1.95 m fence and exact condenser model inside shadowed `FID 110` are not directly photographed at ground level (keep generic condensing units on concrete pad as labelled estimate).

---

## RESEARCH REQUEST 3 (Gap G03): Rooftop Vents, Hatches & Equipment

- **New sources:**
  - `S14` (`sources/ortho_indiana_2023_3in.jpg` and `sources/ortho_indiana_2023_3in_roof_grid.jpg`): **2023 Indiana GIO 3-inch (`0.0762 m/px` native GSD, CC0) leaf-off orthophoto**, rectified by 2D homography on the four coping corners `C, B, A, D`.
  - `S15` (`sources/ortho_indiana_2025_6in_leafon.jpg`): **2025 Indiana GIO 6-inch (`0.1524 m/px`, CC0) leaf-on COG** (`in2025_30001885_06.tif`).
  - Cross-checked against **453 inner-roof 2018 LiDAR returns** (`audit/american_railway_building/second_pass/lidar_stats.json`).
- **Measured / verified facts:**
  1. **NO roof hatch and NO rooftop HVAC / RTU** (both 2023 3-inch and 2025 6-inch orthophotos show clean light-grey membrane; 2015 second-floor plans also have no roof-access stair/ladder).
  2. **Exactly TWO vertical dark pipe vents** standing near the longitudinal centreline (measured on `S14` 4-corner homography, `±0.12 m`, confirmed unchanged in 2025 `S15`):
     - **Vent 1 (SW-central):** `u_from_SW = 5.92 m` (= `u_SE` from corner C), `v_from_SE = 3.94 m` (`0.20 m` SE of `W/2 = 4.141 m`), local asset XY **`(-1.90, -2.09) m`**; diameter **~0.20–0.25 m**; height **~0.40–0.45 m** above membrane (`z_top ≈ 9.65–9.70 m`, never exceeding the 9.66 m parapet in ground views; matches the highest inner 2018 LiDAR return `z = 9.44 m` near `u = 6.47, v = 3.83`).
     - **Vent 2 (NE-central):** `u_from_SW = 9.23 m` (= `u_SE` from corner C), `v_from_SE = 3.71 m` (`0.43 m` SE of `W/2 = 4.141 m`), local asset XY **`(+0.80, -0.17) m`**; identical diameter **~0.20–0.25 m** and height **~0.40–0.45 m** above membrane (NNE shadow lengths `0.87 m` and `0.98 m` in `S14`).
  3. **Low roof drain strainer (<0.10 m high):** small dark circle at `u_from_SW = 1.74 m, v_from_SE = 3.73 m`, local asset XY **`(-5.01, -4.90) m`** (`0.08 m` shadow).
  4. **Membrane drainage slope (2018 LiDAR plane fit, n=453):** `z = 9.161 + 0.0011*u_from_SW + 0.0211*v_from_SE` m (`~9.16 m` along SE rising ~2.1% to `~9.33 m` along NW; median `9.25 m`).

---

## RESEARCH REQUEST 4 (Gap G04): SE Storefront Left Jamb, Mullions, Frame Colour & Pad

- **New source:** `S10` (`sources/photo_purdue_reenvisioning_2018_sw_se.jpg`, winter/early-spring leaf-off post-renovation view from **SSW**, opposite oblique direction to `S05` from ESE, with dormant leafless twigs), plus `S14` (2023 3-inch ortho).
- **Measured / verified facts (plumb alignment against Upper Arches 3 & 4 in `S10`, `reenv_se_ground_ruler_3x.jpg`):**
  1. **Left jamb (`u_SE = 6.62 m`) & Left mullion (`u_SE = 7.44 m`) CONFIRMED:**
     - Upper Arch 3 masonry opening spans `u_SE = 6.265–7.435 m`; Upper Arch 4 spans `u_SE = 8.425–9.595 m`.
     - In leaf-off `S10`, the **left vertical mullion** (between left sidelight and door leaf) is **plumb with Upper Arch 3's right brick jamb (`u_SE = 7.435 m`)**, confirming the modeler's `r02` `u = 7.44 m` to **0.005 m**!
     - The **left brick jamb** of the storefront sits `~0.30–0.35 m` right of Arch 3's left jamb (`u_SE = 6.57–6.62 m`), confirming `r02`'s **`u = 6.62 m`** (`±0.04 m`).
     - Right mullion (`u = 8.35 m`, ~0.08 m left of Arch 4's left jamb `8.425 m`) and right jamb (`u = 9.06 m`) also match `S10` to `±0.02 m`. Thus left sidelight = `0.82 m` frame-to-mullion, single door = `0.91 m` (standard 3'-0" leaf, pull on left stile), right sidelight = `0.71 m`.
  2. **Frame colour:** Matte black / very dark charcoal-bronze anodized aluminium, identical in finish to the upper/ground window frames (`S05`, `S10`).
  3. **SE concrete landing pad (`HANDOFF.md` L11):** Confirmed by **both** `S10` and `S14` (2023 3-inch ortho): a flat concrete stoop/landing pad (`~2.6 m` wide along SE centred on the storefront x `~1.7 m` deep to the sidewalk, `~0.12–0.15 m` exposed curb height at the SE mulch bed) with a dark rectangular entrance mat (`~1.5 x 0.9 m`) in front of the door.
  4. **Water-table base course (`D14`):** `S10` and `S11` show a continuous **3-course (`~0.21 m`) vertical-soldier brick base course** near grade (`z ≈ 0.05–0.26 m`) above a thin concrete foundation edge (`~0.05–0.08 m` exposed at corner C, hidden in mulch elsewhere).

---

## RESEARCH REQUEST 5 (Gap G05): SW Inscription Tablet & Date Stones

- **New sources:** `S11` (`sources/photo_flickr_2018_sw_nw_alley.jpg`, grazing morning sun, 2D planar homography `rms = 1.63 px`), `S10` (`sources/photo_purdue_reenvisioning_2018_sw_se.jpg`), `S12` (`sources/photo_flickr_2005_sw_nw_full.jpg`, dead-on frontal SW), and composite 6x proof sheet `sources/proof_sw_tablet_blocks_louver.jpg`.
- **Measured / verified facts:**
  1. **CRITICAL CORRECTION — BOTH SW date stones are inscribed `1926` (`S11`, `S10`, `proof_sw_tablet_blocks_louver.jpg`):**
     - Grazing sunlight in `S11` (and autocontrast on `S10`) proves that **the left limestone block (`u_SW = 1.91 m`) is NOT plain — it carries the exact same incised serif `1926` inscription as the right block (`u_SW = 6.37 m`)**! Overcast sky glare in `S03` washed out the shallow carving on the left block.
  2. **Exact symmetric centring of BOTH `1926` stones (`S11`, `S12`):**
     - Direct brick count on `S11` and `S12` (zero lens/fit distortion): each upper SW rectangular window (`0.87 m` wide) has a **13-soldier-brick lintel**; above 2 running-bond courses sits the `1926` stone, spanning from **soldier brick 4.0 to 10.0** (`3.5` bricks inside both left and right jambs!).
     - Both `1926` blocks are **2 stretcher bricks wide (`~0.405–0.415 m`) x ~3.5–4 brick courses tall (`~0.26–0.29 m`, `z ≈ 5.96–6.25 m`)** and **dead-centred on the window axes (`u_SW = 1.910 m` and `u_SW = 6.370 m`, offset `0.00 ± 0.01 m`)**. The `0.125 m` shift in `S03` was camera-fit residual at the oblique edge.
  3. **SW Tablet (`AMERICAN RAILWAY | ASSOCIATION | BUILDING`) joints, border & letterforms (`S10`, `S11`, `S12`):**
     - **3 limestone blocks (2 vertical mortar joints):** Confirmed across `S10`, `S11`, `S12`, and `S02` p.104 — **no joint** between `AMERICAN` and `RAILWAY`.
     - **Joint ratios along tablet width:** On `S11` (`x = 344.5..666.5`), Joint 1 (`RAILWAY | ASSOCIATION`) sits at **`47.3%`** of tablet length from left (`2.69 m` on a `5.68 m` tablet; `r02` has `2.704 m` = `47.6%`, **within 1.5 cm!**) and Joint 2 (`ASSOCIATION | BUILDING`) sits at **`76.6%`** from left (`4.35 m` on `5.68 m`; `r02` has `4.386 m` = `77.2%`, **within 3.5 cm!**).
     - **Vertical span by brick count:** `1 stretcher course` (`z = 7.035–7.11 m`) separates the lower vertical-soldier band from the tablet bottom; the tablet spans **~6.5–7 courses (`z ≈ 7.11–7.60 m`)** right up to the underside of the upper proud stretcher course (`z = 7.615 m`).
     - **Recessed rectangular panel border:** Both `S10` and `S11` show a shallow **~3.5–4 cm raised flat margin** around all four outer edges of the 3-stone tablet (recessed inner panel ~8–12 mm deep, continuous across the two stone joints), within which the tall condensed Roman serif capitals (~68–72% of full tablet height) are V-incised.

---

## RESEARCH REQUEST 6 (Gap G07 / D13): Purdue Historic Campus DB Footprint Phases (1926–1997 vs 1997–present)

- **New source:** `S16` — retrieved live from `https://collections.lib.purdue.edu/campus/buildings/37`, `/campus/map` (`:all-structures` JSON), and the underlying ArcGIS FeatureServer `https://mapsweb.lib.purdue.edu/arcgis/rest/services/Purdue/campus/FeatureServer/0` (`OBJECTID IN (50, 52)`), plotted in `sources/map_historic_db_phases_overlay.jpg`.
- **Measured / verified facts (`D13` RESOLVED):**
  1. **Phase 1 (`structure_id = 89`, `OBJECTID = 50`, `1926–1997`):** Constructed 1926 ($25,000, 2,800 sq ft, Pres. Edward C. Elliott). Name history: *American Railway Building* (1926–1955), *Mechanical Engineering Annex* (1955–1986), *Student Services Annex #2* (1986–1994), *American Railway Building* (`RAIL`, 1994–present). Its 5-point WGS84 ring (`Shape__Area = 226.987` Web-Mercator m²) matches current Purdue GIS **`FID 107`** (`Shape__Area = 226.988`) to **0.03 m at all four corners**.
  2. **Phase 2 (`structure_id = 640`, `OBJECTID = 52`, `1997–present`):** Database description reads verbatim: ***"In 1997 an air conditioning unit was added to the American Railway building. No other information is currently available regarding this structure."*** Its 8-point WGS84 ring (`Shape__Area = 247.191` Web-Mercator m²) is **identical at the 4 building corners (`0.03 m`)** and appends the exact 3.67 m NE equipment-yard rectangle (**`FID 110`**, `Shape__Area = 19.93`).
  3. **Conclusion:** The 1926 brick building shell (`FID 107`, `15.855 x 8.282 m`) **did not change in 1997**; the 1997 phase was solely the addition of the `FID 110` outdoor AC/equipment yard on the NE side.


---

## POST-`review_r02` FOLLOW-UP EVIDENCE (2026-12-09, `r02` 9.50/10 -> `r03` Target 10.0)

Independent review `review_r02/result.json` (`bdd5bec9e`, 2026-12-08) scored `r02` (`d3daff2cde17`) at **9.50 / 10.0 exterior** with **7/7 exterior gates passing**. Four newly compiled sources (`S11` 4K `3262×3914` master, `S17` Structurepoint NE + interior-outward composite, `S18/S19` elevated obliques, and `S20` brick/limestone calibration sheet) give exact measurements for every remaining deduction (`D25`–`D29` in [discrepancy_checklist.md](discrepancy_checklist.md)):

1. **Brick tone & contrast (`D25`, `review_r02` `-0.10`):** On matched `S03` SW pier crops (`S20`), real brick has `chroma = [0.487, 0.270, 0.243]` and `std_lin = 0.125`, whereas `r02` rendered at `chroma = [0.510, 0.268, 0.221]` and `std_lin = 0.060` (0.48× contrast). Target 4-class linear RGB albedos: `20%` `[0.055, 0.021, 0.020]`, `20%` `[0.095, 0.039, 0.035]`, `40%` `[0.155, 0.075, 0.066]`, `20%` `[0.270, 0.150, 0.130]` with `~9–10 mm` cool light-grey mortar `[0.44, 0.43, 0.41]`.
2. **SW upper flanking & ground-left clear Low-E glazing + roller shades (`D26`, `review_r02` `-0.05`):** `S10`, `S11 4K`, and `S17` (`spoint_04`) prove SW upper rectangular windows (`u = 1.91, 6.37 m`) and SW ground-left (`u = 1.91 m`) have clear reflective glass with interior white roller shades (~35% drawn on upper bays, open on ground-left), NOT opaque frosted-mint glass.
3. **Gooseneck RLM barn lamp saucer profile (`D27`, `review_r02` `-0.025`):** `S11 4K` (`4.45 mm/px`) measures a `0.142 m` wall plate (`z = 1.90 m`), `0.080 m` cylindrical neck, and shallow saucer reflector **`0.245 m` dia (`r = 0.122 m`, `-18.7%` vs `r02`'s `r = 0.150 m` dome) × `0.045 m` brim height** (`z = 1.78–1.83 m`).
4. **SW shouldered ("eared") door surround, 4-stone tablet & limestone jointing/weathering (`D28`, `review_r02` `-0.075`):** `S11 4K` resolves `+0.050 m` outward crossette ears (`1.528 m` total width at `z = 2.09–2.66 m`), `1.5 cm` stepped inner fascia, `0.067 m` top cornice cap, and jamb joints (`z = 0.26, 1.00, 2.16 m`) on the SW door surround; **3 vertical mortar joints (4 stones: `24.65% / 46.70% / 77.38%`)** on the SW tablet (verified across `S11 4K`, `S10`, `S03`, outer perimeter border only); `0.07 m` overhanging caps on all 4 corner blocks; and `~1.28–1.40 m` ashlar joints + rainwater streaks on cornice and coping.
5. **NE & NW git-committed proof (`D29`, `S17`):** `photo_structurepoint_ne_and_outward_windows.jpg` directly proves NE Corner A & B capped blocks, continuous NE frieze belts, absence of NE tablet/`1926` blocks, NE ground-window glass & stone sills through gate slat gaps, and NW interior-outward window frames (`spoint_00/03/04`).
