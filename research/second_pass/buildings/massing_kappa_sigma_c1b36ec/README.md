# Kappa Sigma / 308 North Street (`massing_kappa_sigma_c1b36ec`) — Second-Pass Exterior Research Dossier

**Queue rank:** 72 · **Stable ID:** `massing_kappa_sigma_c1b36ec` · **Owner:** Rossen · **Scope:** Exterior + Interior (`AGENT.md` 10/10 target)  
**Asset path:** `modular/buildings/massing_kappa_sigma_c1b36ec.blend` · **Collection:** `Asset_massing_kappa_sigma_c1b36ec` · **Scene:** `Building_massing_kappa_sigma_c1b36ec`  
**Purdue GIS:** `SOKS` (`Kappa Sigma`, cached `FID 804` / live `FID 730`, `308 North St, West Lafayette, IN 47906`)  
**Updated:** 2026-12-09 · **Status:** Construction-ready exterior + interior dossier with explicit rear/alley/partition gaps (`[G1]–[G3]`, `[IG1]–[IG4]`).

Companion files: [`interior_layout.md`](interior_layout.md) · [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · [`audit/massing_kappa_sigma_c1b36ec/second_pass/reference_index.json`](../../../../audit/massing_kappa_sigma_c1b36ec/second_pass/reference_index.json).

---

## 1. Identity, Construction Phases, Current Condition & Boundaries

### 1.1 Identity & Multi-Era Construction Chronology
- **Building identity:** Historically the **Chi Chapter House of Kappa Sigma Fraternity** at Purdue University (`308 North Street`, numbered `312 North Street` in 1951 prior to street renumbering), situated one half-block east of Purdue Memorial Union on the north side of North Street.
- **Three documented structural phases:**
  1. **1920s Historic Tudor Revival Chapter House (`u = 14.09..42.22 m`, proven in `SANBORN-1951` Sheet 64):** Comprises the **Center-West Projecting 3-Story Gable (`S3`)**, **Center-West 2.5-Story North Wing**, **Central Steep Tudor Hall (`S4`, with 2 ornate 3-ribbed brick chimneys, Roman-arched portal, and raised brick terrace)**, and **East Half-Timbered Cross-Gable Wing (`S5`, labeled `"BR. 1ST"` on `SANBORN-1951`: brick 1st floor with jettied cream-stucco and grey half-timbered 2nd/3rd floors and 3 East projecting window hoods)**.
  2. **1956 / 1962 West Addition:** Initial expansion into the lot between `308/312 North` and `320 North` (`University Presbyterian Church`, now `University Church`, Purdue GIS `FID 717`).
  3. **2000–2001 $3M Reconstruction & Expansion (`24,250 sq ft`, dedicated Homecoming October 2001 per `Fall2000NL.pdf`, `Summer2001NL.pdf`, `Winter2002NL.pdf`):** Coordinated by alumnus Doug Kowert '60 (VP, Walsh Construction), completed in Phase I (Aug 2000) and Phase II (Oct 2001). Unified the **West N–S Gable Wing (`S1`)**, **West Recessed Connector (`S2`)**, and **Two-Tier North Courtyard Timber Deck (`Mass F`)** with matching variegated Tudor brickwork, white `1-over-1` windows, and steep charcoal-grey asphalt shingle roofs.

### 1.2 Intended Exterior Condition: Fraternal (`2001–c.2023`) vs. Current (`2024–2026`) Reconciliation
- Today the property operates as independent student housing (**"308 North Street"**, `308northstreet.com`, unaffiliated with an active Greek chapter or Purdue), while Purdue GIS (`FID 804` / `FID 730`) and this repository retain the historical name `Kappa Sigma` (`massing_kappa_sigma_c1b36ec`).
- **Comparison of `EXT-01..05` (`2024–2025`) vs. `CHIKS-2019-BRICK` / `CHIKS-SNOW` / `CHIKS-LEGACY` (`2001–2022`) proves 100% permanent architectural continuity** across all masonry, half-timbering, roofs, dormers, windows, doors, terrace walls, and decks. Only removable fraternal insignia changed:
  - **Removed by 2024–2025 (`EXT-01`, `EXT-05`):** White raised `KΣ` letters on the West Chimney Pier (F2 level) and the Star-and-Crescent relief above the center F2 window.
  - **Retained permanently in both eras (`EXT-05`):** Both rectangular carved Indiana limestone commemorative/crest plaques on the West and East Chimney Piers (F1 level), the two angled flagpole brackets flanking the center F2 window, and the cast-concrete monument sign frame on the SE lawn (whose inset panel changed from black/gold `"KΣ Kappa Sigma Chi Chapter"` to white `"308 North Street / West Lafayette"`).
  - **Modeling target:** Model the **current physical exterior (`EXT-01..06`, without removable `KΣ` wall letters)** so the model matches present-day campus photography without anachronistic signage conflicts, while retaining the permanent limestone plaques and SE monument sign frame.

### 1.3 Site Boundaries & Neighbor Separation
- **West (`X < 353.57 m`):** Narrow `~3.5 m` service alley separating `308 North St` from **`University Church` (`320 North St`, GIS `FID 717`)**. Two small brown shed/dumpster enclosures in the alley (`ORTHO-2013`, `EXT-03`) are movable/site accessories outside `FID 804`; do **not** include them in the building mesh.
- **East (`X > 396.11 m`):** Surface asphalt parking lot (`Z_NAVD88 ≈ 187.54 m`), with West Lafayette Fire Station No. 1 (`300 North St`) beyond to the east.
- **North (`Y > -131.25 m`):** Private rear parking lot and alley (`Z_NAVD88 ≈ 188.13 m`), with Chauncey/Fowler apartment buildings to the north (`EXT-06`).
- **South (`Y < -153.70 m`):** Landscaped front lawn sloping down `~0.9 m` across concrete steps to North Street (`Z_NAVD88 ≈ 186.93 m`), directly opposite **`Grant Street Parking Garage` (`120 N Grant St`, GIS `FID 603`)**. Keep foreground lawn/sidewalk steps within reasonable asset apron or keep strict `FID 804` perimeter per section 2.2.

---

## 2. Coordinate Frame, Footprint Audit & LiDAR Dimensional Constraints

### 2.1 Campus World Frame & Building-Aligned `(u, v, z)` Construction Frame
- **Asset coordinate contract:** Simple massing-ID library (`placement_origin_xy_m: null`); `AssetRoot` (or single/grouped objects inside `Asset_massing_kappa_sigma_c1b36ec`) stays at **identity transform `(0, 0, 0)`** with vertices in **Campus World Metres** (`+X` east, `+Y` north, `+Z` up; origin `40.4274° N, -86.9137° E`).
- **Building-aligned orthogonal frame `(u, v, z)`** (derived from `FID 804` longest wall `v30→v31`, azimuth `-1.688°` south-of-east):
  - **Origin `(u=0, v=0)`:** `FID 804` vertex `v31` (SW corner of West Wing) = **`(X₀, Y₀) = (353.5739, -150.7012) m`**.
  - **Unit axes:** `û = (0.999566, -0.029457)` (east along street facade); `v̂ = (0.029457, 0.999566)` (north into lot).
  - **Exact transform:** `X = 353.5739 + 0.999566·u + 0.029457·v`, `Y = -150.7012 - 0.029457·u + 0.999566·v`.
  - **Vertical datum `z = 0.00 m`:** Set at **`Z_ref = 187.90 m NAVD88`** (measured median grade of the upper front lawn and perimeter ground in `LIDAR-2018-QL2`). Remember `sp_render.py` places `SP_Ground` at `min(Z)` of the collection: **never place geometry below `z = 0.00 m`**.

### 2.2 Critical Footprint Reconciliation (`FID 804` vs. `LiDAR 410022` vs. `ORTHO-2013/2018`)
1. **First-pass overlay bug resolved (`D11`):** Live Purdue GIS `FID 730` matches cached `FID 804` (`66` vertices, `42.532 × 22.451 m` world XY bounds `[353.574..396.106] × [-153.698..-131.247]`) to **`0.000000 m`**. The first-pass `orthophoto_with_purdue_outline.png` looked shifted `~10 m` east only because its script plotted against the requested bbox (`0.0019°`) instead of ArcGIS's returned `4:3` extent (`0.0024°`). True `EPSG:3857` registration (`evidence_ortho_4way_and_dormer_ruler.jpg`) proves `FID 804` locks onto the real building within **`±0.10–0.15 m`**.
2. **Decoding `FID 804`'s 66 vertices (`D2`, `evidence_lidar_2018_and_footprint_zones.jpg`):** `FID 804` is a photogrammetric roof/projection outline, **not** a uniform ground wall ring:
   - **West teeth (`v32..v47`, `u = -0.07..+0.43 m`):** The straight ground brick wall runs along **`u = 0.41 m`**; the three `~0.47 m` westward teeth (`v = 4.78..7.01`, `8.53..10.94`, `12.52..14.87 m`) are the **3 West-slope roof dormers** (`and overhanging eaves to u = 0.00 m`)!
   - **East teeth (`v07..v20`, `u = 41.71..42.34 m`):** The straight ground brick wall runs along **`u = 41.72 m`** (`2nd/3rd-floor jetty at u = 41.92 m`); the three `~0.62 m` eastward teeth (`v = 1.70..3.53`, `5.34..7.07`, `8.86..10.72 m`) are the **3 East-elevation projecting window hoods** (plus SE gable eave `v19–v20`)!
   - **North Courtyard (`v49..v52`, `u = 10.31..14.81 m, v = 18.66 m`):** `v50–v51` traces the **north railing of the open 2-tier Timber Deck**; the enclosed heated building wall steps back `8.16 m` south to **`v = 10.50 m`**!
   - **Central North Shadow-Clip Error (`v60..v03`, `u = 21.10..31.65 m, v = 9.66..10.46 m`):** Proven by **four independent sources** (`ORTHO-2013`, `ORTHO-2018`, `IGIO LiDAR 410022 L03–L04`, `QL2 LiDAR` roof slope `v = 7.3→14.3 m`, and `SANBORN-1951` Sheet 64): `v60..v03` erroneously cuts `4.8 m` southward into the middle of the steep shaded north roof slope. In reality, the **Central/NE Hall north wall runs straight along `v = 14.57 m` from `u = 21.59 m` to `u = 41.03 m`** (continuing `v04–v05` westward to meet the CW-North Wing at `v54`!). Extending this concave pocket wall to `v = 14.57 m` stays **strictly inside** the verified `FID 804` outer XY bounds (`no_footprint_regression` passes cleanly).

### 2.3 Measured Massing & Roof Table (`LIDAR-2018-QL2` + `GIS` + `46.1 px/m` Photogrammetry)
Dataset: `in2018_30001885_12.copc.laz` (`EPSG:2968` horizontal ftUS, `EPSG:6360` NAVD88 Geoid12B ftUS, acquired `2018-04-20`, `11,652` pts clipped, last-return filtered; `Z_ref = 187.90 m = z 0.00 m`; uncertainty `±0.10 m` vertical, `±0.15 m` horizontal).

| Mass ID & Name | Structural Wall `(u, v)` Bounds (m) | Eave `z` (m) | Ridge Axis & `z` (m) | Roof Form, Pitch & Intersections |
| :--- | :--- | :---: | :---: | :--- |
| **Mass A: West N–S Gable Wing** | `u = 0.41..10.31`, `v = 0.00..19.46` *(eaves/dormers to `u = -0.07`)* | `8.65` | N–S at `u = 5.18`, **`z = 13.38`** | Full gable ends on South (`v = 0.00`) & North (`v = 19.46`); `~43°` (`11.2:12`) slopes; `0.35 m` white soffit/rake overhangs. |
| **Mass B: West-Central E–W Connector** | `u = 10.31..14.81`, `v = 0.00..10.50` | `8.80` (S) / `9.28` (N) | E–W at `v = 5.25`, **`z = 13.44`** | Cross-gable intersecting Mass A east slope along valley `u = 5.18..10.31` and dying into Mass C/D hipped slopes on east. |
| **Mass C1: Center-West South Gable** | `u = 14.09..21.49`, `v = -1.35..4.50` | `8.95` | N–S at `u = 17.79`, **`z = 12.05`** | Projecting 3-story Tudor brick front gable (`v = -1.35 m`); `~40°` slopes intersecting Mass D/B roof in two diagonal valleys (`v = -1.35→4.5 m`). |
| **Mass C2: Center-West North Wing** | `u = 14.81..21.59`, `v = 9.00..19.33` | `9.30` | N–S at `u = 18.20`, **`z = 11.85`** | 2.5-story wing flanking east side of North Deck; **hipped north end** (`v = 16.0→19.33 m` in `ORTHO-2013/2023`); south ridge rises into central hip transition (`~13.1 m` at `v = 5.3 m`). |
| **Mass D: Central High Tudor Hall & NE Wing** | `u = 21.49..35.20` (S) / `21.59..41.03` (N), `v = 0.00..14.57` *(center entry break `v = -0.45`? Wait: `v24–v25` steps `+0.46 m` INWARD/NORTHWARD to `v = +0.46 m`!)* | `9.35` | E–W at `v = 7.30`, **`z = 15.73`** (`u = 24.5..35.8`) | Dominant `42.5°` (`11:12`) steep Tudor roof! **West end (`u ≈ 24.5 m`) is a Jerkinhead / Clipped-Gable** (small triangular gablet near ridge `z = 14.6..15.73 m` over lower hip slope descending to `u ≈ 19.5 m`); **East/NE end (`u = 35.8..41.03 m`) hips down** into Mass E and NE eave (`v = 14.57 m`). *Note on `v24–v25`:* Center 3 bays (`u = 25.6..32.7 m`) sit `~0.35–0.45 m` recessed behind the two projecting `~2.2 m`-wide Chimney Breasts (`u = 23.3..25.5` & `32.7..34.9`, front face `v ≈ 0.00 m`)! |
| **Mass E: East Half-Timbered Cross-Gable** | F1 brick `u = 35.20..41.72`, `v = -1.75..10.72`; F2–F3 jetty `+0.20 m` out (`u = 35.00..41.92`, `v = -1.95..10.72`) | `9.15` | N–S at `u = 38.60`, **`z = 12.64`** | Full half-timbered gable on South (`v = -1.95 m`, `0.55 m` deep vergeboard overhang); `~44°` slopes; north end hips into Mass D NE roof around `v = 10.7 m`. |
| **Mass F: North Courtyard 2-Tier Deck** | `u = 10.31..14.81`, `v = 10.50..18.66` | — | Lower deck **`z = 4.45`** · Upper deck **`z = 7.15`** | Open timber structure: 2nd-floor composite deck covers full `v = 10.50..18.66 m` (`1.10 m` wood picket railing to `z = 5.55 m`); 3rd-floor deck covers southern half `v = 10.50..14.80 m` (`railing to z = 7.85 m`). |
| **Front South Brick Terrace & Steps** | `u = 21.49..35.20`, `v = -2.20..0.00` | — | Deck **`z = 0.82`** · Coping **`z = 1.80`** | Brick retaining/parapet wall (`0.98 m` above terrace deck) with `0.12 m` overhanging buff limestone coping; central stair opening `u = 27.0..30.2 m` flanked by 2 stepped brick piers (`z = 2.15 m` & `1.45 m`). |

---

## 3. Walk-Around Viewpoint Summary

Sixteen distinct camera/sensor stations (`EXT-01..06`, `CHIKS-SNOW`, `CHIKS-2003-ELEV`, `CHIKS-2003-SW`, `CHIKS-2001-ARCH`, `CHIKS-2019-BRICK`, `CHIKS-LEGACY`, and multi-angle leaf-off aerials `ORTHO-2013` E-lean, `ORTHO-2018` nadir, `ORTHO-2023` S-lean, `ORTHO-2005` W-lean) are logged with coordinates, bearings, focal estimates, and visibility limits in [`viewpoint_log.json`](viewpoint_log.json). Together they provide:
- Near (`3–18 m`), medium (`28–42 m`), and elevated distant (`50–55 m`, `z = 11.5–16 m` from Grant St Garage) coverage across the entire South streetscape in both leaf-on autumn (`EXT-01..05`) and leaf-off winter/spring (`CHIKS-SNOW`, `CHIKS-2003-ELEV`, `CHIKS-2003-SW`, `CHIKS-LEGACY`);
- Eye-level SW and SE raking obliques (`EXT-03`, `EXT-04`) paired with opposing 3-inch/6-inch off-nadir orthophotos (`ORTHO-2013` for West, `ORTHO-2005` for East);
- Direct interior-courtyard deck photography (`EXT-06`) looking north between the two rear wings;
- True-nadir (`ORTHO-2018`) and `QL2 LiDAR` 3D point coverage over all roof planes, dormers, and chimneys.

---

## 4. Per-Face, Per-Wing & Per-Floor Opening Schedules

All coordinates `(u, v, z)` are in metres in the building-aligned frame (`Section 2.1`); `[M]` = GIS/LiDAR measured (`±0.10–0.15 m`), `[P]` = photogrammetrically scaled from `46.1 px/m` frontal / `0.055 m/px` ortho imagery (`±0.10–0.20 m`), `[E]` = alignment estimate where occluded by shadow/grade. Standard single window (`W-STD`): white painted `1-over-1` double-hung sash (`1.02 m` wide × `1.62 m` tall overall frame `[P]`, `~0.12 m` brick reveal, soldier-course flat brick lintel on brick walls, `0.10 m`-thick projecting buff Indiana limestone sill).

### 4.1 South Street Elevation (`u = 0.00 → 42.22 m`, West-to-East)

| Zone & Span | Level (`z` sill → head, m) | Count & `u`-Center Sequence (m) | Opening Type, Divisions & Supporting Evidence |
| :--- | :--- | :--- | :--- |
| **Zone S1: West Gable** (`u = 0.41..10.31`, `v = 0.00`, brick) | **F3** (`6.75 → 8.25` `[P]`)<br>**F2** (`3.85 → 5.45` `[P]`)<br>**F1** (`0.95 → 2.55` `[P]`) | **2** at `u ≈ 3.25, 7.35`<br>**2** at `u ≈ 3.25, 7.35`<br>**2** at `u ≈ 3.25, 7.35` | Strict symmetric **2 × 3 grid** of `W-STD` (`1-over-1` white sash, soldier lintels, limestone sills). Proven across `EXT-02`, `EXT-03`, `CHIKS-2003-ELEV`, `CHIKS-2003-SW`. White rake cornice (`0.22 m` fascia); no apex vent on S1. |
| **Zone S2: West Connector** (`u = 10.31..14.09`, `v = 0.00`, brick) | **F3 Dormer** (`8.45 → 9.80`, top `10.02` `[M]`)<br>**F2** (`3.85 → 5.45` `[P]`)<br>**F1** (`0.95 → 2.55` `[P]`) | **1 triple dormer** centered `u = 12.20` (`2.75 m` wide)<br>**2** at `u ≈ 11.15, 13.25`<br>**2** at `u ≈ 11.15, 13.25` | **F3:** White-clad horizontal shed dormer with **3 contiguous `1-over-1` sashes** (`EXT-02`, `EXT-03`). **F2 & F1:** Two single `W-STD` windows per floor proven in leaf-off `CHIKS-SNOW` & `CHIKS-2003-ELEV` (`green louvered AC screen in front of left F1 bay`). |
| **Zone S3: Center-West Gable** (`u = 14.09..21.49`, `v = -1.35`, brick) | **Apex Vent** (`10.55 → 11.29` `[P]`)<br>**F3** (`6.86 → 8.64` `[P]`)<br>**F2** (`3.91 → 5.54` `[P]`)<br>**F1** (`0.91 → 2.93` `[P]`) | **1** at `u = 17.79` (`0.26 × 0.74 m`)<br>**1** at `u = 17.79` (`1.06 × 1.78 m`)<br>**1 paired** at `u = 17.79` (`2.26 × 1.63 m`)<br>**1 5-part arch** at `u = 17.79` (`3.73 m` wide) | Measured at `46.1 px/m` in `EXT-05`: narrow white louvered lancet attic vent; **F3** single `1-over-1`; **F2** twin `1-over-1` sashes with `0.12 m` center mullion; **F1** signature **5-bay segmental-arched window** (`narrow 0.52 m – wide 0.78 m – wide 0.78 m – wide 0.78 m – narrow 0.52 m` lights + upper transoms under a `0.24 m` soldier-course segmental brick arch, `1.61 m` springline height, `2.02 m` crown height). |
| **Zone S4: Central Tudor Hall** (`u = 21.49..35.20`, `v = 0.00..0.46`, brick, 7 sub-zones) | **F3 Eave Dormers** (`8.65 → 10.05`, cornice `10.23` `[M]`)<br>**F2** (`3.85 → 5.45` `[P]`)<br>**F1** (`1.05 → 2.65` `[P]`; Portal `0.82 → 3.45` `[P]`) | **3 dormers** at `u = 26.40, 29.25, 32.10` (`1.32 m` wide each)<br>**5 windows** at `u = 22.45 (C1), 26.40 (C2), 29.25 (C3), 32.10 (C4), 34.80 (C5)`<br>**4 windows + 1 portal**: windows at `u = 22.45, 26.40, 32.10, 34.80`; **Portal** at `u = 29.25` | Proven in `EXT-05`, `CHIKS-2001-ARCH`, `CHIKS-2019-BRICK`:<br>• **`C1` (`u=21.49..23.3`) & `C5` (`u=34.4..35.2`):** Recessed link bays outside chimney piers (`1×F2 + 1×F1` each, **no F3 dormer**).<br>• **West (`u=23.3..25.5`) & East (`u=32.7..34.4`) Chimney Piers:** Projecting solid brick breasts (`v ≈ 0.00 m`), **0 windows**, each carrying a carved rectangular buff limestone plaque (`0.48 × 0.80 m`) centered at `z ≈ 1.95 m`.<br>• **`C2, C3, C4` (`u=25.5..32.7`, wall `v = 0.40 m`):** Topped by **3 classical flat/low-hipped cornice dormers** (`molded overhanging eaves/returns`) breaking through the `z = 9.35 m` eave, with white downspouts at `u = 27.55` & `31.00 m`. **Center F1 (`u = 29.25`):** **Roman-arched brick portal** (`1.62 m` outer arch width, `0.98 × 2.10 m` 6-panel warm wood door + semicircular glazed fanlight). |
| **Zone S5: East Half-Timbered Gable** (`u = 35.20..42.22`, F1 `v = -1.75`, F2–F3 jetty `v = -1.95`) | **F3** (`6.75 → 8.35` `[P]`)<br>**F2** (`3.75 → 5.35` `[P]`)<br>**F1** (`0.91 → 2.93` `[P]`) | **1** at `u = 38.71` (`1.04 × 1.60 m`)<br>**1 paired** at `u = 38.71` (`2.20 × 1.60 m`)<br>**1 5-part arch** at `u = 38.71` (`3.70 m` wide) | Proven across `EXT-04`, `CHIKS-SNOW`, `CHIKS-LEGACY`: **F1** recessed red-brick wall carries a **5-part segmental-arched window** identical to Zone S3 F1! **F2 & F3** sit inside the overhanging cream-stucco + grey vertical half-timbered field (`6` main vertical timber posts dividing `7` stucco panels; paired `1-over-1` window spanning the middle panels on F2; single `1-over-1` window on F3; open Tudor king-post + curved collar truss under the `0.55 m` deep gable vergeboard). |

### 4.2 East Parking-Lot Elevation (`u = 41.03..42.34 m`, South-to-North `v = -1.75 → 14.57 m`)
- **Half-Timbered Main Span (`v = -1.75 → 10.72 m`, `EXT-04` + `ORTHO-2005` + `FID 804 v07..v20`):**
  - **Wall & material wrap:** Red-brick 1st floor (`z = 0..3.35 m`, `u = 41.72 m`) + white molded jetty belt (`z = 3.35 m`) + cream stucco & vertical grey half-timbering (`z = 3.35..9.15 m`, `u = 41.92 m`), matching the South gable!
  - **Signature 3 Projecting Pent/Gabled Window Hoods (`EXT-04` right edge & `FID 804` teeth):** Centered at **`v = 2.62 m`, `v = 6.21 m`, and `v = 9.79 m` `[M]`** (each `~1.80 m` wide, projecting `+0.42 m` east to `u = 42.34 m` on white shaped timber brackets at **both F3/eave level AND F2 head level** — look at `EXT-04` right edge: there is an upper row of 3 bracketed pent hoods near `z ≈ 8.4 m` AND a middle row of bracketed pent hoods above the F2 windows near `z ≈ 5.6 m`!). Each of the 3 bays carries an upper window (`F3/high-F2`) + `F2` window under the hoods; **F1** brick base carries `3` aligned `W-STD` windows `[E — raking/shadowed in EXT-04 & ORTHO-2005]`.
- **North-East Brick Return (`v = 10.72 → 14.57 m`, `u = 41.03 m`, `v05→v06`):** Recessed `0.69 m` west of the Half-Timbered Wing; red brick up to `z = 9.35 m` hipped eave (`ORTHO-2005`); `1` bay (`1×F2 + 1×F1` `W-STD` `[E]`).

### 4.3 West Alley Elevation (`u = 0.41 m`, South-to-North `v = 0.00 → 19.46 m`)
- **Covered SW Side-Entry Porch (`v = 2.10 → 4.65 m`, `EXT-03` + `ORTHO-2013`):** Raised brick/concrete stoop (`z ≈ 0.85 m`) with stairs descending south to `v ≈ 0.6 m`, black iron pipe handrail, side entry door centered at `v ≈ 3.4 m`, sheltered by a curved/hipped dark navy/black awning canopy (`z ≈ 3.1–3.6 m`) on slender black steel posts (`projecting ~1.4 m west`).
- **3 West Roof Dormers & Wall Bays (`ORTHO-2013` 3-in E-lean + `FID 804 v33..v46`):**
  - **Roof (`z = 8.4 → 9.85 m`):** **3 asphalt-roofed shed dormers** (`white cheeks & front fascia, 2-part sash each`) centered at **`v = 5.90 m` (`2.22 m` wide), `v = 9.74 m` (`2.40 m` wide), and `v = 13.70 m` (`2.35 m` wide) `[M]`**.
  - **F2 & F1 brick wall (`u = 0.41 m`):** `EXT-03` confirms solid brick corner south of `v = 2.1 m`; `ORTHO-2013` E-lean shows white-trimmed windows aligned under the 3 dormer bays (`v ≈ 5.90, 9.74, 13.70 m`) plus northern bay (`v ≈ 17.0 m`): model `4` `W-STD` bays on F2 (`v = 5.9, 9.7, 13.7, 17.0 m`) and `3` `W-STD` bays on F1 (`v = 5.9, 9.7, 13.7 m`) plus the `v = 3.4 m` side entry door (`[P/E]` sash divisions `1-over-1`).

### 4.4 North Courtyard Timber Deck (`Mass F`) & Rear North Elevations
- **Courtyard Return Walls (`u = 10.31 m` facing east & `u = 14.81 m` facing west, `v = 10.50 → 18.66 m`, `EXT-06` + `ORTHO-2018/2005`):**
  - **F2 (`deck level z = 4.45 m`, directly photographed in `EXT-06`):** Both left (`u = 14.81`, CW-North west wall) and right (`u = 10.31`, West Wing east wall) red-brick walls show **white `1-over-1` double-hung windows** (`sill ~0.55 m` above deck = `z ≈ 5.00 m`, head `z ≈ 6.55 m`, projecting pale sills; wooden shelf bracket attached below right window), diagonal white metal counter-flashing strips descending northward across the brick (`remnant of earlier sloped roof profile`), and vertical white downspouts near `v ≈ 18.2 m`! Door access onto `z = 4.45 m` and `z = 7.15 m` decks sits on the south back wall (`v = 10.50 m` `[E]`).
  - **F3 Courtyard Roof Dormers (`ORTHO-2018`, `ORTHO-2005`, `ORTHO-2013`):** `2` east-facing shed dormers on West Wing (`v ≈ 12.6, 15.8 m`), `1` north-facing shed dormer on Connector (`u ≈ 12.8 m, v ≈ 9.0 m`), and `1` west-facing dormer on CW-North Wing (`v ≈ 15.2 m`).
- **Outer North Parking-Lot Elevations (`v = 19.46 m`, `19.33 m`, and `14.57 m`):**
  - **Central/NE North Roof Slope (`u = 21.59..41.03 m, v = 14.57 m`, `ORTHO-2013`):** **4 evenly spaced North Dormers** centered at **`u = 25.0, 28.8, 32.7, and 36.6 m` `[M]`** (`matching the classical eave dormers on the South slope`, `z_top ≈ 10.2 m`).
  - **CW-North East Slope (`u = 21.59 m`, `ORTHO-2013` + `FID 804 v55..v59`):** **2 small east-facing dormers** centered at `v ≈ 13.2 m` and `v ≈ 16.2 m`.
  - **Vertical North Brick Walls (`F1–F2`, Gap `[G1]`):** Unphotographed from the private rear parking lot and shadowed in orthos; model clean red brick with modest, aligned `W-STD` bays (`2×3` or `2×2` on West Wing north gable `u = 3.25, 7.35 m`; `2` bays per floor on CW-North `u = 16.8, 19.6 m`; `4` bays per floor aligned strictly under the `4` North dormers at `u = 25.0, 28.8, 32.7, 36.6 m`) and label `[E — rear lot unphotographed]`.

---

## 5. Signature Architectural Details, Profiles & Depths

1. **Twin Ornate Tudor Front Chimneys (`EXT-05`, `CHIKS-2019-BRICK`):**
   - Lower breasts (`z = 0..9.35 m`): `2.20 m` wide (`u = 23.3..25.5` & `32.7..34.9`), projecting `~0.40 m` forward of the recessed central bays (`v = 0.00` vs `0.40 m`).
   - Stepped eave transition (`z = 9.35..10.15 m`): two symmetrical corbelled/limestone-capped weatherings narrowing the shaft to `~1.75 m` wide × `0.95 m` deep, with visible terracotta-red/copper step flashing (`CHIKS-2019-BRICK`).
   - Upper 3-ribbed shafts (`z = 10.15..13.35 m`): three crisp projecting vertical brick pilaster ribs (`0.22 m` wide × `0.10 m` deep) dividing two recessed vertical brick flues on the south face, topped by a corbelled bricknecking band + `0.12 m` buff limestone cap (`z ≈ 13.45 m`) + **2 cylindrical/octagonal buff clay chimney pots** (`0.35 m` tall, tops at `13.89 m` W / `13.77 m` E `[M]`).
2. **Roman-Arched Brick Main Entrance Portal (`EXT-05`, `CHIKS-2001-ARCH`):**
   - Centered at `u = 29.25 m`, `v = 0.40 m`, rising from terrace deck `z = 0.82 m` to outer arch crown `z = 3.55 m`.
   - **3-order stepped concentric brick round arch** (`outer span 1.62 m`, `inner opening 1.04 m`, total reveal depth `~0.34 m`), punctuated by **2 pale Indiana limestone springline impost blocks** (`z ≈ 2.45 m`) and **1 tapered keystone** (`z ≈ 3.45 m`).
   - **Glazed semicircular fanlight transom** with curved white perimeter bar and radial/arched muntin (`CHIKS-2001-ARCH`) over a **warm stained 6-panel wood door** (`z = 0.85..2.90 m`). Black hexagonal carriage lanterns mounted at `z ≈ 2.25 m` on both flanking brick piers.
3. **East Half-Timbered Tudor Gable & Bracketed Hoods (`EXT-04`):**
   - **Jetty overhang (`z = 3.35 m`):** Continuous white molded wood cornice projecting `+0.20 m` beyond the F1 brick base on both South and East faces.
   - **Half-timber layout:** `0.16 m`-wide × `0.04 m`-proud painted medium-grey vertical timber studs (`spacing ~0.95 m`, `6` main verticals across the `7.02 m` South gable) with horizontal sill/head rails framing the F2 paired and F3 single windows.
   - **Gable apex truss (`z = 11.2..12.64 m`):** Projecting white vergeboards (`0.55 m` deep) supported by a central king-post, horizontal collar tie, and two curved/angled Tudor struts casting crisp shadows onto the recessed stucco (`EXT-04`).
   - **East elevation window hoods (`3 × upper + 3 × middle`, `v = 2.62, 6.21, 9.79 m`):** Pent/gabled shingle-topped canopies (`~1.80 m` wide, `0.42 m` projection) carried on pairs of white shaped triangular/curved brackets.

---

## 6. Multi-View Calibrated Material & Color Map

All values below are **uncalibrated photographic sRGB observations** (`evidence_material_swatches_calibrated.jpg`); convert sRGB → linear in Blender Principled BSDF and test under `sp_render.py` Cycles neutral daylight so sunlit renders match `EXT-01/05` without blowing out trim.

| Material | Observed Texture & Joint Scale | Sunlit sRGB (`EXT-04/05`) | Diffuse / Shaded / Nadir sRGB | Procedural Shader Guidance |
| :--- | :--- | :---: | :---: | :--- |
| **Variegated Tudor Red-Brown Brick** | Running bond with scattered dark clinker/header bricks; **`67 mm` vertical course pitch** (`~15 courses/m`, verified via `21.4 px/course` FFT on `CHIKS-2019-BRICK`), recessed warm-tan mortar (`~11 mm`). | Wall avg `(168, 133, 121)` (brick cores `145–175, 75–98, 62–82` + tan mortar) | Overcast `(113, 109, 106)` (`CHIKS-2019-BRICK`); shade `(65, 73, 81)` | Procedural brick node (`brick_h = 0.056 m`, `mortar = 0.011 m`, `brick_w = 0.203 m`) mixing warm rust-red, burnt umber, and occasional dark plum clinker bricks (`roughness ~0.82`). Do **not** use uniform flat red! |
| **Indiana Buff Limestone** (copings, caps, plaques, sills, keystone/imposts) | Smooth dressed ashlar blocks (`~0.10–0.12 m` thick copings/caps). | Top highlight `(210, 201, 193)`; vertical face `(182, 176, 174)` | Shaded face `(108, 104, 105)` | Warm pale buff-grey stone (`sRGB ~205, 197, 186`, subtle fine noise bump, `roughness ~0.72`). |
| **Tudor Cream Stucco** (Mass E F2–F3) | Fine-troweled matte plaster between timber studs. | `(244, 238, 230)` (`M7`) | Light shade `(195, 193, 188)` | Warm cream off-white (`sRGB ~236, 230, 220`, fine plaster micro-bump, `roughness ~0.85`). |
| **Half-Timber Framing** (Mass E studs/rails) | Smooth painted sawn timber boards (`40 mm` relief). | `(160, 171, 181)` (`M8`, cool medium slate-grey) | Shade `(115, 125, 123)` | Cool medium grey-taupe painted wood (`sRGB ~152, 158, 162`, `roughness ~0.68`). |
| **White Window Trim, Sash & Cornices** | Painted wood/clad sash, mullions, dormers, soffits, downspouts. | `(242, 242, 240)` | Shade `(175, 182, 190)` | Clean architectural off-white (`sRGB ~238, 238, 235`, `roughness ~0.45`). |
| **Charcoal-Grey Asphalt Shingles** | Architectural tab shingles across all steep roofs & dormers. | Sky-reflecting slope `(161, 170, 179)` (`M9`) | **True nadir `(51, 57, 63)`** (`M10`, `ORTHO-2018`) | Note: `M9` is bright because the `42.5°` south slope reflects blue sky at grazing angle! Base albedo is **dark charcoal-slate (`sRGB ~68, 72, 76`, `roughness ~0.80`)** with subtle horizontal shingle courses. |
| **Warm Stained Wood Portal Door** | 6-panel hardwood door (`EXT-05`). | `(127, 88, 56)` (lit stiles) | Recessed avg `(83, 68, 62)` (`M11`) | Rich medium-warm walnut/oak (`sRGB ~125, 78, 46`, `roughness ~0.42`). |
| **North Deck Composite Wood** | Grooved brown composite decking (`EXT-06`) & stained pressure-treated railings/joists. | `(114, 99, 97)` (`M12`) | Joists `(72, 56, 46)` | Warm cocoa-brown grooved planks (`sRGB ~112, 92, 84`, `roughness ~0.65`). |
| **Window Glazing & Interior Backing** | Reflective clear glass with pale horizontal interior venetian blinds visible in most windows (`EXT-05`, `CHIKS-2019-BRICK`). | — | — | Glass (`IOR 1.50, roughness 0.06, alpha/transmission`) backed at `0.15–0.25 m` depth by subtle pale-cream/warm-dark blind planes + floor slabs (`z = 0.85, 3.70, 6.60 m`) so **no black voids or slab-across-glass artifacts** appear (`brief 1.6`). |

---

## 7. Interior Layout Cross-Reference & Construction Brief

### 7.1 Full Second-Pass Interior Dossier ([`interior_layout.md`](interior_layout.md))
- **Current first-pass asset interior:** **`none`** (`modular/buildings/massing_kappa_sigma_c1b36ec.blend` contains a single hollow/solid exterior shell mesh `Kappa Sigma` with `0` interior floor slabs, rooms, or furniture).
- **Complete interior evidence (`INT-01`..`INT-12`, documented in [`interior_layout.md`](interior_layout.md)):**
  1. **Floor levels & gross area (`24,250 sq ft` / `2,253 m²`):** `1F` (`z = 0.82 m` locked to Front Terrace), `2F` (`z = 3.72 m` main wings + `z = 4.45 m` rear split locked to Lower North Deck), and `3F` (`z = 6.62 m` dormer wings + `z = 7.13 m` Cathedral-Vaulted Chapter/Theatre Hall locked flush to Upper North Deck), with the fully below-grade Basement (`z < 0.00 m`) excluded per `sp_render.py` ground rules.
  2. **Interior-side resolution of exterior ground-floor windows (`INT-01` & `INT-08`):** `INT-01` (`Main Dining Hall`) proves the `1F` Central/NE North wall (`v = 14.57 m`, `u = 21.59..41.03 m`) has **5 window bays (`1` single + `3` paired `1-over-1` + `1` single)** and **`0` windows** on the `1F` NE Return East wall (`u = 41.03 m`); `INT-08` (`Knotty-Pine Library`) proves `2` single `1-over-1` `1F` East windows on `Mass E` (`u = 41.72 m`).
  3. **Forensic source note:** `6` virtually/AI-staged listing edits (`rooms-01..04, 10, 11`) and off-site hotel banquet photos (`hall-of-fame-2022`, `homecoming-2003` at University Inn) were identified and excluded; all `12` saved interior references (`INT-01`..`INT-12`) are verified unretouched photographs.

### 7.2 Evidence-Led Construction Brief for the Modeler
1. **Start clean in Campus World Coordinates:** Keep `AssetRoot` at `(0,0,0)` inside `Asset_massing_kappa_sigma_c1b36ec`; purge `essentials_brushes-gp_draw.blend` and external preview paths (`D10`).
2. **Build the 6 distinct architectural volumes (`Masses A–F`) in `(u, v, z)` (`Section 2.3`):** Never extrude the raw 66-vertex `FID 804` ring as one flat-roofed prism (`D1, D2, D7`). Keep outer perimeter vertices matching `FID 804` bounds (`X 353.574..396.106, Y -153.698..-131.247`), carve out the open `4.50 × 8.16 m` North Courtyard for the 2-tier timber deck (`Mass F`), and run the Central/NE north wall straight along `v = 14.57 m`.
3. **Prioritize visual-identity anchors (`5.5 / 10` rubric weight on Windows + Signature Architecture):**
   - Twin 3-ribbed front Tudor brick chimneys (`13.89 m` & `13.77 m`) with stepped shoulders, copper flashing, limestone caps, and twin clay pots (`D4`);
   - Jettied cream-stucco + grey half-timbered East Cross-Gable (`Mass E`) with apex truss brackets and 3×2 East bracketed window hoods (`D3`);
   - Both 5-part segmental-arched F1 windows (`Zones S3 & S5`), paired F2 windows, 3-light Connector dormer, 3 South classical eave dormers, 4 North dormers, and 3 West dormers (`D5`);
   - Recessed 3-order Roman-arched brick portal with limestone imposts/keystone, fanlight, 6-panel wood door, lanterns, raised brick-walled Front Terrace (`z = 0.82 / 1.80 m`), concrete steps, and chimney-pier limestone plaques (`D6`).
4. **Glazing support (`brief 1.6`):** Place floor slabs (`z = 0.85, 3.70, 6.60 m`) clipped cleanly away from the tall F1 arched windows (`head z = 2.93 m`) and portal (`head z = 3.45 m`), plus recessed window blind/room backing planes.

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Current Public Evidence Is Incomplete | Sources Checked | Modeling Consequence & Required Handling |
| :--- | :--- | :--- | :--- | :--- |
| **`G1`** | **Outer North (Rear) Brick Walls — F1 & F2 openings** (`v = 19.46, 19.33, 14.57 m`) | Facing a private dead-end surface parking lot off Chauncey/North; no public Street View, Wikimedia, Flickr, e-Archives, `308northstreet.com`, or `chikappasigma.org` photo looks south at the rear parking-lot walls, and leaf-off orthos (`ORTHO-2013/2018/2023/2005`) cast north walls in self-shadow below the **proven** 4 North dormers & roof eaves. | `308northstreet.com` (all 67 gallery images), `chikappasigma.org` (87 album photos + 9 PDFs), Wikimedia geosearch (600 m), Purdue e-Archives, IGIO 2005–2025 orthos, Esri World Imagery. | Roofline, hipped CW-North end, continuous `v = 14.57 m` wall plane, and all **4 North dormers (`u = 25.0, 28.8, 32.7, 36.6 m`)** are **measured**; F1/F2 wall windows beneath those dormers must be modelled by vertical bay alignment and labelled `[E]`. |
| **`G2`** | **Ground level (`z = 0..4.45 m`) beneath North Courtyard Timber Deck** (`u = 10.31..14.81, v = 10.5..18.66 m`) | `EXT-06` is taken on the `z = 4.45 m` 2nd-floor deck; overhead decks occlude `z < 4.45 m` in all aerials and LiDAR. | `EXT-06`, `ORTHO-2005/2013/2018/2023`, `LIDAR-2018-QL2`. | Model clean timber support posts from `z = 0.0` to `4.45 m`, concrete patio slab at `z = 0.05 m`, and simple service door on `v = 10.50 m` labelled `[E]`. |
| **`G3`** | **Lower West Alley (`u = 0.41 m, v > 5 m`) & East Base (`u = 41.72 m, F1`) exact muntins** | Narrow `3.5 m` West alley next to `320 North St` and tree/car-lined East F1 base are seen only in 3-in/6-in aerial obliques (`ORTHO-2013`, `ORTHO-2005`) and steep raking `EXT-03/04`. | `EXT-03`, `EXT-04`, `ORTHO-2013`, `ORTHO-2005`, `wm_university_church_320north.jpg`. | Bay counts and `3` West dormers / `3` East hoods are **proven**; use standard building-wide `1-over-1` white sash (`W-STD`) on lower bays (`[E]`). |
| **`G4`** | **GIS `FID 804` `v60..v03` vs. real North wall conflict** | Cached/live Purdue GIS `FID 804`/`730` steps `4.8 m` south onto the dark north roof slope (`v = 9.72..10.46 m`), conflicting with `LiDAR 410022`, `QL2 LiDAR`, `ORTHO-2013/2018`, and `SANBORN-1951`. | Reconciled in `Section 2.2` (`evidence_ortho_4way_and_dormer_ruler.jpg`, `evidence_lidar_2018_and_footprint_zones.jpg`). | **Resolved:** Build Central/NE north wall at `v = 14.57 m` (stays strictly inside `FID 804` outer world bounds `[353.574..396.106] × [-153.698..-131.247]`). |
