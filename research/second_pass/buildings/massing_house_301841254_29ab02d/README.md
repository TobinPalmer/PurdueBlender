# Beta Sigma Psi / 525 University Street (`massing_house_301841254_29ab02d`) — Second-Pass Exterior Research Dossier

**Queue rank:** 90 · **Stable ID:** `massing_house_301841254_29ab02d` · **Owner:** Rossen · **Scope:** Exterior + Interior (`AGENT.md` 10/10 target)  
**Asset path:** `modular/buildings/massing_house_301841254_29ab02d.blend` · **Collection:** `Asset_massing_house_301841254_29ab02d` · **Scene:** `Building_massing_house_301841254_29ab02d`  
**Purdue GIS:** `SOBSY` (`Beta Sigma Psi`, cached `FID 793` / live `FID 707`, `525 University St, West Lafayette, IN 47906`; OSM `way/301841254`; Tippecanoe Parcel `79-07-19-127-062.000-026` / `PIN 164018000795`, `16,008 sq ft`)  
**Updated:** 2026-12-09 · **Status:** Construction-ready exterior + interior dossier with explicit sub-gaps (`[G1]–[G2]`, `[IG1]–[IG4]`).

Companion files: [`interior_layout.md`](interior_layout.md) · [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · [`audit/massing_house_301841254_29ab02d/second_pass/reference_index.json`](../../../../audit/massing_house_301841254_29ab02d/second_pass/reference_index.json).

---

## 1. Identity, Construction Chronology, Orientation Proof & Boundaries

### 1.1 Critical Orientation Alert (`180°` First-Pass Reversal Resolved)
- **525 University Street sits on the WEST side of N. University Street at the SW corner of W. 6th Street.** In `SV-EAST-FRONT` (`pano Y4KmPWdSoh5sr7LgMX0bpw`), `yaw = 0°` (`SV-UNIV-NORTH`) looks **North** up N. University St (`Alpha Gamma Rho`, `607 University St`, on the left/west; `PUSH`, `601 Stadium Mall Dr`, on the right/east), `yaw = 90°` looks **East** at `PUSH` & `Heine Pharmacy`, and `yaw = 270°` (`SV-EAST-FRONT`) looks **West** from N. University St directly at Beta Sigma Psi's **EAST** public street facade.
- The first-pass builder (`modular/buildings/build_massing_house_301841254_29ab02d.py` L190–196) misread `"yaw 270"` as `"camera west of house"` and built the portico, red door, front gable, shutters, and dormers on the **West rear alley wall (`v01→v02`)** — **180° backwards** (`D1`). Every facade in this dossier is registered to its true cardinal direction.

### 1.2 Two-Phase Architectural History & Current Physical Target
1. **Phase I (`c. 1920s–1930s`, documented on `SANBORN-1951` Sheet 61, Block 4 Lots 27–28):** Built as the `2½`-story brick-veneered Colonial/Georgian Revival chapter house of **Alpha Chi Omega Sorority** (labeled `"(28) FRAT. HO. (VEN'D)"`, `2½` stories, non-combustible shingle roof on `SANBORN-1951`). Comprised an **L-shaped `2½`-story plan**: the **West N–S Hipped Dormitory Wing (`Mass A`)**, the **South E–W Main Wing (`Mass B`)** with its **White-Clad South Cross-Gable (`Mass B1`)**, and the **South-East Projecting Front-Gable Wing (`Mass C`)**, leaving an open NE L-courtyard facing 6th & University.
2. **1952–1961 Phase II NE Infill & 1965 Chapter Transition (`1962 Debris` p. 306 `BSP-DEBRIS-INT-1962-2001` Panel A, `BSP-HIST-2025`, `1966 Debris` p. 326, `ORTHO-2005..2023`):** An exterior photo in the *1962 Purdue Debris* (p. 306) proves Alpha Chi Omega completed the **2-story flat-roofed North-East Hall (`Mass D`)** and **full-height 4-column white Colonial Portico (`v03–v04`, with 3 East pedimented dormers on a pitched charcoal-shingled false-mansard parapet screen)** between **1952 and 1961**, before **Beta Sigma Psi (`Beta Chapter`, est. 1925)** acquired `525 University St` from Alpha Chi Omega in **fall 1965** (*Beta Rays* Spring 2025 p. 2). Keeping `Mass D` flat at `z = 6.95–7.36 m` preserved daylight to all **5 original `2½`-story inner courtyard dormers** (`3` on `Mass A` east slope + `2` on `Mass B` north slope)!
3. **Roof Membrane Evolution (`2005 → 2013 → 2023`):** `Mass D`'s flat roof carried a timber sun-deck in `ORTHO-2005` (exposing the diagonal braces behind the North & East false-mansard screens), dark EPDM rubber in `ORTHO-2013`/`ORTHO-2018`, and **bright white reflective TPO membrane** in `ORTHO-2023` (`2023-02-11`). **Modeling target:** Current `2023–2026` physical state (`SV-EAST-FRONT`, `AXD-NW-WEST`, `ORTHO-2023` with white TPO flat roof on `Mass D`).

### 1.3 Site Boundaries & Neighbor Separation (`ORTHO-2023-WIDE`)
- **East (`u = 21.27..35 m`):** Raised front lawn (`Z_NAVD88 = 190.80 m`) retained above the N. University St sidewalk (`190.63 m`) and roadway (`189.86 m`, `-0.94 m`) by a **low curved red-brick retaining wall** (`~0.55 m` high at sidewalk, curving inward to 3 concrete steps, a curved concrete walk to the portico, a NE brick-curbed patio with red painted wooden `ΒΣΨ` benches, an aluminum flagpole, and a diagonal timber post-and-panel `BETA SIGMA PSI` sign at the NE corner). **Keep modeled geometry within or Tight to the `FID 793` + portico apron bounds (`check no_footprint_regression`, Section 2.2)**; omit movable red wooden benches and parked cars.
- **South (`v < -1.40 m`):** Narrow paved side walk and parking lane bordering **`Alpha Xi Delta` (`519 University St`, GIS `SOAXD` `FID 697` / `massing_house_301841248_fe939c7`)**.
- **West (`u < 0.00 m`):** Gravel/asphalt head-in parking strip along the N–S public rear alley (`Z_NAVD88 = 190.78 m`), opposite rear parking for `506/514 Waldron St` and `Acacia`.
- **North (`v > 21.29 m`):** 4-car asphalt parking pad (`Z_NAVD88 = 190.47 m`) and **W. 6th Street** (`190.03 m`), opposite **`Alpha Gamma Rho` (`607 University St`, `massing_house_301841253_f0b3be3`)**.

---

## 2. Coordinate Frame, Footprint Audit & 2018 QL2 LiDAR Constraints

### 2.1 Campus World Frame & Building-Aligned `(u, v, z)` Frame
- **Asset contract:** Direct campus-world massing-ID library (`placement_origin_xy_m: null`); keep `AssetRoot` (and exported meshes inside `Asset_massing_house_301841254_29ab02d`) at **identity transform `(0, 0, 0)`** in **Campus World Metres** (`+X` east, `+Y` north, `+Z` up; origin `40.4274° N, -86.9137° E`).
- **Rectilinear building frame `(u, v, z)`** (all 14 edges of `FID 793` align to `1.428°` / `91.428°` compass within `±0.15°`!):
  - **Origin `(u = 0, v = 0)`:** `FID 793` vertex **`v01` (SW brick corner) = `(X₀, Y₀) = (-297.9857, 280.0201) m`**.
  - **Unit axes:** `û = (0.999690, -0.024917)` (**East** toward N. University St); `v̂ = (0.024917, 0.999690)` (**North** toward W. 6th St).
  - **Exact transform:** `X = -297.9857 + 0.999690·u + 0.024917·v`, `Y = 280.0201 - 0.024917·u + 0.999690·v`.
  - **Vertical datum `z = 0.00 m`:** **`Z_ref = 190.80 m NAVD88`** (measured median grade of the East upper lawn `190.80 m`, West alley `190.78 m`, and South yard `190.91 m` in `LIDAR-2018-QL2`). **Hard `sp_render.py` constraint (brief 1.5/1.6):** `SP_Ground` drops to `min(Z)` of the collection — **never place any vertex below `z = 0.00 m`** (replace first-pass `z = -0.15 m` foundation slab with `z = 0.00..0.22 m` above-grade plinth!).

### 2.2 Decoding All 14 Vertices of `Purdue GIS FID 793` (`= Live FID 707`)
1. **Exact GIS & attribute reconciliation:** Live Purdue GIS `FID 707` (`SOBSY`) matches cached `FID 793` (`14` vertices, world XY `[-297.986..-276.475] × [278.318..301.303]`, true area `410.59 m²` local / `410.79 m²` `EPSG:2968`, perimeter `87.96 m`) to **`0.000000 m`**. API `Shape__Area = 709.77` and `Shape__Length = 115.63` are simply unprojected `EPSG:3857` Web Mercator values (`410.79 / cos²(40.43°) = 709.0`, `87.96 / cos(40.43°) = 115.6`), resolving the first-pass metadata note. `OSM way 301841254` (`10` nodes) is a coarser trace differing by up to `4.13 m`; **`FID 793` is authoritative**.
2. **Physical meaning of every `FID 793` edge (`DIAG-ORTHO-4WAY`, `DIAG-LIDAR-UV`):**
   - `v01(0.00, 0.00) → v02(0.00, 21.29)`: `21.29 m` straight **West rear brick wall** of `Mass A`.
   - `v02(0.00, 21.29) → v03(17.18, 21.29)`: `17.18 m` straight **North line** (`u = 0.00..15.60 m` enclosed North brick wall along W. 6th St + `u = 15.60..17.18 m` North end of the **East Portico**).
   - `v03(17.18, 21.29) → v04(17.18, 10.39)` (`10.90 m`) + `v04 → v05(17.47, 10.39) → v06(17.47, 9.81)`: **Outer East Colonnade & Cornice Line of the 4-Column Portico**! `ORTHO-2005`, `ORTHO-2018`, `ORTHO-2023`, and `LIDAR-2018-QL2` prove the **recessed East brick wall of `Mass D` sits `1.58 m` west inside the portico at `u = 15.60 m`**, while the 4 square columns stand along `u = 17.18 m` (`entablature/eave to u = 17.47 m`).
   - `v06(17.47, 9.81) → v07(21.27, 9.82)` (`3.80 m`): Exposed **North brick return wall** of `Mass C` (`SE Front-Gable Wing`) ahead of the portico!
   - `v07(21.27, 9.82) → v08(21.27, 0.32)` (`9.50 m`): Street-facing **East Gable Wall** of `Mass C`.
   - `v08(21.27, 0.32) → v09(17.37, 0.32) → v10(17.37, -0.11)`: `3.91 m` South return of `Mass C` + **`0.43 m` southward wall step** into `Mass B`.
   - `v10(17.37, -0.11) → v11(11.98, -0.11)` (`5.38 m`): South-central brick wall (`Zone S3`).
   - `v11(11.98, -0.11) → v12(11.98, -1.40) → v13(8.29, -1.40) → v00(8.29, 0.00)`: **`3.70 m × 1.35 m` Projecting White-Clad South Cross-Gable (`Mass B1`, `Zone S2`)**.
   - `v00(8.29, 0.00) → v01(0.00, 0.00)` (`8.29 m`): SW brick wall (`Zone S1`).

### 2.3 Measured Massing & Roof Constraints (`LIDAR-2018-QL2`: `21,955` pts, `±0.10 m` vertical)

| Mass / Element | Structural Wall / Plan `(u, v)` Bounds (m) | Eave `z` (m) | Ridge / Deck `z` (m) | Roof Form, Pitch & Intersections |
| :--- | :--- | :---: | :---: | :--- |
| **Mass A: West N–S Hipped Wing** | `u = 0.00..10.50`, `v = 0.00..21.29` | `6.80` | N–S ridge `u = 5.25` (`v = 5.25..16.05`), **`z = 10.14`** | `2½`-story brick dormitory wing; **hipped at both North (`v = 16.05→21.29`) & South (`v = 5.25→0.00`) ends**; `32.5°` (`7.6:12`) dark charcoal shingle slopes; `0.32 m` white box cornice overhang; round vent stack at `(4.6, 16.8)`, `z = 10.58`. |
| **Mass B: South E–W Main Wing** | `u = 5.25..17.37`, `v = -0.11..9.81` | `6.80` (S) / `7.05` (N) | E–W ridge `v = 4.85` (`u = 5.25..17.37`), **`z = 10.14`** | `2½`-story brick wing; meets Mass A ridge at `(5.25, 4.85)` at identical **`10.14 m`** height with diagonal SW hip & NE inner valley `(10.50, 9.81)`. |
| **Mass B1: South Cross-Gable** | `u = 8.29..11.98` (`3.70 m`), `v = -1.40..-0.11` | `6.80` | N–S ridge `u = 10.14` (`v = -1.40..4.85`), **`z = 10.14`** | Full-height **white-clad** projecting South gable (`42.0°` slopes, `1.85 m` half-span rising `3.34 m` to co-equal **`10.14 m`** ridge!). |
| **Mass C: SE Front-Gable Wing** | `u = 17.37..21.27`, `v = 0.32..9.82` (`9.50 m`) | `6.60` | E–W ridge `v = 5.07` (`u = 14.5..21.27`), **`z = 9.27`** | Projecting `2½`-story red-brick street gable (`29.3°` / `6.75:12` pitch; white raking cornice + short horizontal cornice returns at `z = 6.60 m`); dies westward into Mass B east slope (`9.27 < 10.14 m`). |
| **SE Brick Chimney Stack** | `u = 17.10..18.35` (`1.25 m`), `v = 4.45..6.00` (`1.55 m`) | — | Cap **`11.04`** · Pots **`11.26`** | Massive rectangular red-brick stack rising through the North slope of Mass C right at the `u = 17.37 m` step; pale concrete/stone cap + **2 dark rectangular flue pots**. |
| **Mass D: NE Flat-Roof Hall + Mansard Screens** | Brick walls `u = 10.50..15.60`, `v = 9.81..21.29`; N mansard `v = 20.20..21.29` | `6.65` | White TPO flat deck **`z = 7.36`** (`W`) → **`6.95`** (`E`); N mansard crest **`7.45`** | 2-story brick infill wing covered by **white TPO flat membrane** (`ORTHO-2023`), screened along W. 6th St (`v = 20.20..21.29`) and East Portico (`u = 15.60..17.47`) by `~42°` charcoal-shingled false-mansard parapet slopes (`z = 6.65→7.45 m`). |
| **East 4-Column Portico** | Deck `u = 15.60..17.35`, cols `u = 17.18`, cornice `u = 17.47`, `v = 9.82..21.29` | `6.15` (soffit) / `6.65` (cornice) | Porch deck **`z = 0.48`** · 3 dormers **`z = 7.55`** | Full-height Colonial portico: **4 fluted/paneled square white columns** (`0.46 m` sq) at `v = 10.15, 13.82, 17.48, 21.14 m`; **3 concrete steps (`u = 17.35..18.45 m`) ONLY on South Bay 1 (`v = 10.3..13.6 m`)**. |
| **SW Stoop & N Entry Canopy** | SW vestibule `u = 5.2..8.2, v = -1.1..0.0`; N canopy `u = 11.8..14.6, v = 21.29..22.9` | `2.75` | Crest **`z ≈ 3.35`** | Compact 1-story brick/shingled SW rear vestibule (`AXD-SW-ALLEY`) and 1-story dark-shingled hipped North side-entry canopy on white posts (`AGR-NW-NORTH`, `ORTHO-2013`); keep within outer XY gate tolerance (`Section 7.2`). |

---

## 3. Walk-Around Viewpoint Summary

Eleven distinct camera/sensor entries (`7` ground-level views across `6` independent camera positions + `4` multi-angle registered `3-in`/`6-in` leaf-off aerials) are logged in [`viewpoint_log.json`](viewpoint_log.json):
- **East (street front):** Direct frontal `SV-EAST-FRONT` (`14.95 px/m`), SE raking oblique `AXD-SE-OBLIQUE`, and close-up porch detail `BSP-PORCH-2022` (`1237×1600`).
- **West (rear alley):** Full-length eye-level oblique `AXD-NW-WEST` + narrow-FOV `AXD-WEST-ZOOM`, cross-registered with `3-in` East-offset `ORTHO-2013`.
- **South (side yard):** `3-in` South-offset winter `ORTHO-2023` (`exposing the entire sunlit South facade at 0.04 m/px`) + ground-level alley view `AXD-SW-ALLEY` + `ORTHO-2005`.
- **North (W. 6th St):** Ground-level oblique `AGR-NW-NORTH` (`showing NW corner, North windows & 1-story North canopy`) + `ORTHO-2013/2018/2023`.

---

## 4. Per-Face, Per-Wing & Per-Floor Opening Schedules

Coordinates `(u, v, z)` are in metres (`Section 2.1`); `[M]` = GIS/LiDAR measured (`±0.10–0.15 m`), `[P]` = photogrammetric from calibrated ground/3-in ortho views (`±0.12–0.20 m`), `[E]` = bay-alignment estimate where partially screened. Standard window (`W-STD`): white `1-over-1` double-hung sash (`1.05 m` W × `1.52 m` H frame, `0.10 m` brick reveal, flat soldier-course brick lintel, `0.09 m` pale stone/precast sill); shuttered bays (`+SH`) add `0.36 m`-wide **white painted louvered shutters** on both jambs (**never** dark green — first-pass error `D6`!).

### 4.1 East Public Street Elevation (`v = 0.32 → 21.29 m`, South-to-North = Left-to-Right in `SV-EAST-FRONT`)

| Plane & Span | Level (`z` sill → head, m) | Count & `v`-Center Sequence (m) | Opening Type, Divisions & Supporting Evidence (`DIAG-EAST-RULER`) |
| :--- | :--- | :--- | :--- |
| **Plane E-A: SE Front-Gable** (`u = 21.27`, `v = 0.32..9.82`, red brick) | **Attic** (`7.62 → 8.22` `[P]`)<br>**F2** (`4.28 → 5.82`; ctr `4.65 → 5.70` `[P]`)<br>**F1** (`1.15 → 2.75` `[P]`) | **1 fan louver** at `v = 5.07` (`1.05 m` W)<br>**3**: `v = 2.60 (+SH)`, `5.07 (small)`, `7.54 (+SH)`<br>**2 wide** at `v = 2.75`, `6.95` (`1.60 m` W each) | **Attic:** Semicircular white louver under soldier-brick arch.<br>**F2:** Outer 2 `W-STD + white shutters` (`window AC in right bay`); center compact `0.70 × 1.05 m` white-cased window with keyed lintel (`no shutters`).<br>**F1:** **2 wide paired `1-over-1` white-cased windows (`no shutters`)** partially behind 3 arborvitae (`SV-EAST-FRONT`, `AXD-SE-OBLIQUE`). |
| **SE Wing North Return** (`v = 9.82`, `u = 17.47..21.27`, facing `+v` North) | **F2** (`4.28 → 5.82` `[P]`)<br>**F1** (`1.15 → 2.75` `[P]`) | **1** at `u = 19.40`<br>**1** at `u = 19.40` | Unshuttered single `W-STD` on both F2 and F1 (`SV-EAST-FRONT` `x = 308..322 px`), white downspout at `u = 17.7 m`. |
| **Plane E-B: NE Portico Wing** (`wall u = 15.60`, `cols u = 17.18`, `v = 9.82..21.29`) | **Mansard Dormers** (`6.70 → 7.55` `[M]`)<br>**F2** (`4.35 → 5.75` `[P]`)<br>**Spandrel** (`3.15 → 3.85` `[P]`)<br>**F1** (`1.15 → 2.70`; Door `0.48 → 2.95` `[P]`) | **3 dormers (`D-E1..3`)** at `v = 11.98, 15.65, 19.31`<br>**3** `W-STD +SH` at `v = 11.98, 15.65, 19.31`<br>**1 Crest Plaque** at `v = 15.65` (`0.65 × 0.72 m`)<br>**1 Door + 2 `W-STD +SH`**: **Door** at `v = 11.98`; windows at `v = 15.65, 19.31` | Strictly framed between the **4 square white columns (`v = 10.15, 13.82, 17.48, 21.14 m`)**:<br>• **Bay 1 (`v = 11.98`, South/Left):** **Crimson-red 6-panel door** (`0.98 × 2.12 m`) inside wide white pilaster/sidelight/entablature surround (`1.95 m` W) + brass lantern + 3 concrete steps (`u = 17.35..18.45`); `W-STD + white shutters` on F2; `D-E1` above.<br>• **Bay 2 (`v = 15.65`, Center):** `W-STD + white shutters` on F1 & F2, with polychrome **`ΒΣΨ` black/gold shield crest** (`BSP-PORCH-2022`) centered between floors; `D-E2` above.<br>• **Bay 3 (`v = 19.31`, North/Right):** `W-STD + white shutters` on F1 & F2 (`red interior curtain visible on F1`); `D-E3` above. |

### 4.2 West Rear Alley Elevation (`u = 0.00 m`, North-to-South `v = 21.29 → 0.00 m`; `AXD-NW-WEST`, `AXD-WEST-ZOOM`, `ORTHO-2013`)
- **Roof (`z = 6.80 → 10.14 m`):** **4 white clapboard pedimented gabled dormers (`D-W1..D-W4`)** centered at **`v = 16.50, 12.83, 9.17, 5.50 m` `[M]`** (`1.25 m` W each, `z = 7.25 → 8.55 m`, `1-over-1` sash).
- **Sub-zone W1 (`NW bay`, `v = 21.29 → 17.60 m`, north of 1st white downspout):** **F2 (`4.28 → 5.80`)** `1` `W-STD + white shutters` at `v = 19.35 m` `[P]`; **F1 (`1.15 → 2.68`)** `1` `W-STD + white shutters` at `v = 19.35 m` `[P]`; **Grade (`0.00 → 0.42`)** `1` dark basement vent well at `v = 18.20 m` `[P]`.
- **Sub-zone W2 (`Central run`, `v = 17.60 → 3.80 m`, between white downspouts at `v = 17.60` & `3.80 m`):**
  - **F2 (`4.28 → 5.80` `[P]`):** `1` `W-STD + white shutters` at **`v = 15.60 m`** (`AC in lower sash`) · `1` `W-STD + white shutters` at **`v = 13.00 m`** · **1 paired (`2-mulled`) `1-over-1` window + outer white shutters** (`1.85 m` sash span, `2.55 m` incl. shutters) centered at **`v = 9.60 m`** · solid brick wall from `v = 8.3 → 3.8 m` (`electrical mast at v = 5.0 m`).
  - **F1 (`1.35 → 2.62` `[P]`):** **2 wide unshuttered 2-light horizontal sliding/casement white windows** (`1.72 × 1.27 m` each) centered at **`v = 14.50 m`** and **`v = 10.00 m`** (`black wall-pack floodlight between them at v = 12.3 m, z = 2.55 m`) · `1` narrow white-cased service window/door at **`v = 5.60 m`** `[P/E — behind Jeep roof in AXD-WEST-ZOOM, confirmed in ORTHO-2013]`.
- **Sub-zone W3 (`SW bay`, `v = 3.80 → 0.00 m`, south of 2nd white downspout):** **F2** `1` `W-STD + white shutters` at **`v = 1.90 m`** `[P]`; **F1** `1` `W-STD + white shutters` at **`v = 1.90 m`** `[P]`.

### 4.3 South Side Elevation (`u = 0.00 → 21.27 m`, West-to-East; `ORTHO-2023`, `AXD-SW-ALLEY`, `DIAG-SWN-RULER`)
- **Zone S1 (`SW brick wall`, `u = 0.00..8.29 m`, `v = 0.00 m`):**
  - **Roof:** **1 arched/round-headed white dormer (`D-S1`)** at **`u = 5.90 m`** (`z = 7.25 → 8.55 m` `[M]`).
  - **F2 (`4.28 → 5.80`):** **2 unshuttered `W-STD` windows** at **`u = 2.40 m`** and **`u = 5.90 m`** (`proven in BOTH AXD-SW-ALLEY & ORTHO-2023`!).
  - **F1 (`0.00 → 2.75`):** `1` unshuttered `W-STD` at **`u = 2.40 m`** (`ORTHO-2023`), plus **1-story brick/shingled SW rear vestibule (`u = 5.20..8.20 m, v = -1.10..0.00 m, z = 0..3.30 m`)** (`AXD-SW-ALLEY`).
- **Zone S2 (`White South Cross-Gable`, `u = 8.29..11.98 m`, `v = -1.40 m`, white clapboard/stucco cladding):** Centered F2 paired/single window (`u = 10.14 m, z = 4.28 → 5.80 m`) and F1 window (`u = 10.14 m, z = 1.15 → 2.70 m`) `[P/E — sunlit white glare in ORTHO-2023, Gap G2]`; `0.9 m` blank east/west return cheeks (`v = -1.40 → 0.00 m`).
- **Zone S3 (`South-Central brick wall`, `u = 11.98..17.37 m`, `v = -0.11 m`):** **Roof:** **1 arched/round-headed white dormer (`D-S2`)** at **`u = 14.50 m`** `[M]`; **F2 & F1:** Centered **3-part mulled white window band** (`~2.80 m` wide, centered at **`u = 14.60 m`**) on both F2 (`4.28 → 5.80 m`) and F1 (`1.15 → 2.70 m`) (`ORTHO-2023` `[P]`).
- **Zone S4 (`SE Wing South brick return`, `u = 17.37..21.27 m`, `v = +0.32 m`):** Centered **3-part Palladian / curved-hooded white window assembly** at **`u = 19.32 m`** (`~2.25 m` W): curved white pediment/eyebrow hood breaking the `z = 6.60 m` eave over F2 (`4.28 → 6.10 m`) and matching 3-part white window on F1 (`1.15 → 2.75 m`) (`ORTHO-2023` `[P]`).

### 4.4 North Side Elevation (`v = 21.29 m`, East-to-West `u = 15.60 → 0.00 m`) & Inner Courtyard Roof Dormers
- **North Brick Wall (`v = 21.29 m`, `AGR-NW-NORTH` + `ORTHO-2013/2018`, Gap `[G1]`):**
  - **1-Story Hipped North Side-Entry Porch Canopy (`u = 11.80..14.60 m`, `v = 21.29..22.85 m`, `z_eave = 2.75 m`, `z_hip = 3.40 m`):** Dark charcoal shingled hipped roof on 2 square white posts sheltering the North side door at **`u = 13.20 m`** (`z = 0.00 → 2.20 m`), with concrete steps ascending east to the NE lawn patio (`ORTHO-2013`).
  - **North Wall Windows (`u = 0.00..15.60 m`):** `BSP-INT-DINING-WORSHIP-2017` (*Beta Tidings* Fall 2017 p. 3 unobstructed NE oblique) directly proves the eastern half (`Mass D`, `u = 10.50..15.60 m`): **2 shuttered `W-STD` windows on F2 (`u ≈ 11.80, 14.30 m, z = 4.35 → 5.75 m`)** beneath the North shingled false-mansard screen, **1 wide paired white window on F1 (`u ≈ 14.30 m, z = 1.15 → 2.70 m`)** near the NE corner, and the **North kitchen door (`u = 13.20 m`) with concrete steps + white handicap ramp rail**; west of `u = 10.50 m` (`Mass A`), `AGR-NW-NORTH` confirms red brick, continuous white eave fascia (`z = 6.80 m`), and aligned unshuttered `W-STD` windows (`model 3 vertical columns at u = 2.60, 6.20, 9.50 m`; middle F1 bay `[E]`, Gap `[G1]`).
- **5 Inner Courtyard Roof Dormers Overlooking the `Mass D` White TPO Flat Roof (`ORTHO-2013`, `ORTHO-2018`, `ORTHO-2023` — 100% Measured `[M]`):**
  - **3 East-facing gabled dormers on `Mass A` (`u = 7.8 → 9.8 m`, `z = 7.45 → 8.85 m`):** **`D-WI1` (`v = 17.40 m`)**, **`D-WI2` (`v = 14.10 m`)**, **`D-WI3` (`v = 10.80 m`)**.
  - **2 North-facing gabled dormers on `Mass B` (`v = 7.2 → 9.6 m`, `z = 7.45 → 8.85 m`):** **`D-SN1` (`u = 11.40 m`)**, **`D-SN2` (`u = 14.30 m`)**.
  *(Total building roof dormers = **`14`**: `3` East portico + `4` West + `3` Inner-East + `2` Inner-North + `2` South arched!)*

---

## 5. Signature Architectural Details, Profiles & Depths

1. **Full-Height 4-Column Colonial Revival East Portico (`SV-EAST-FRONT`, `BSP-PORCH-2022`):**
   - Spans the entire `11.47 m` width of `Mass D` (`v = 9.82..21.29 m`, depth `1.58 m` from brick wall `u = 15.60 m` to column centerline `u = 17.18 m`).
   - **4 square white wood columns (`0.46 × 0.46 m` shaft, `z = 0.76..5.90 m`)** with **recessed vertical panels / fluting** on each face (`proven in BSP-PORCH-2022`), resting on `0.60 × 0.60 × 0.28 m` molded plinth bases over the `z = 0.48 m` concrete deck, topped by `0.58 × 0.58 × 0.25 m` Tuscan/Doric capitals (`z = 5.90..6.15 m`) and a `0.50 m`-tall architrave/frieze + overhanging dentil cornice (`z = 6.15..6.65 m`, `u = 17.47 m`).
2. **Crimson-Red Classical Entrance Surround & Polychrome `ΒΣΨ` Crest (`SV-EAST-FRONT`, `BSP-PORCH-2022`):**
   - **Asymmetric placement in South Portico Bay 1 (`v = 11.98 m`):** Bright crimson-red 6-panel door (`0.98 × 2.12 m`) framed by `0.48 m`-wide white paneled pilaster/sidelight casings and a `0.35 m`-tall projecting classical entablature lintel (`total white surround 1.95 m W × 2.47 m H`), approached by 3 concrete steps (`3.40 m` wide, `u = 17.35..18.45 m`).
   - **Center Bay 2 Spandrel (`v = 15.65 m, z = 3.15..3.85 m`):** Sculpted **black-and-gold shield plaque** (`~0.65 × 0.72 m`, `0.06 m` relief) bearing gold `ΒΣΨ` letters on the upper bar and the red/white Luther rose heart below.
3. **14 Roof Dormers in Two Distinct Architectural Families (`SV-EAST-FRONT`, `AXD-NW-WEST`, `AXD-SW-ALLEY`, `ORTHO-2013/2023`):**
   - **12 Pedimented Gable Dormers** (`3` compact `1.05 m`-W East portico dormers + `9` larger `1.25 m`-W dormers across `4` West, `3` Inner-East, and `2` Inner-North): white horizontal clapboard cheeks, crisp white raking pediment gables (`~32°` pitch), dark charcoal shingle roofs, single white `1-over-1` sash.
   - **2 Barrel/Arched-Cap South Dormers (`D-S1` at `u = 5.90 m`, `D-S2` at `u = 14.50 m`):** White cheeks with **curved/segmental-arched top hoods** (`proven in AXD-SW-ALLEY & ORTHO-2023`).

---

## 6. Multi-View Calibrated Material & Color Map (`DIAG-SWATCHES`)

Photographic sRGB statistics below are measured across neutral overcast (`SV-EAST-FRONT`, `AXD-WEST-ZOOM`), warm porch shade (`BSP-PORCH-2022`), and sunlit leaf-off orthophotos (`ORTHO-2013`, `ORTHO-2023`); convert sRGB → linear in Blender Principled BSDF.

| Material | Texture, Joint Scale & Distribution | Close / Sunlit sRGB | Overcast / Nadir sRGB | Procedural Shader Guidance |
| :--- | :--- | :---: | :---: | :--- |
| **Colonial Red-Brown Brick** (all walls except Zone S2) | Running bond, **`~67 mm` vertical course pitch** (`8.24 px/course` FFT on `AXD-WEST-ZOOM`), flush pale-grey/tan mortar (`~10 mm`), flat soldier-course lintels. | Porch lit `(177, 143, 120)` (`M3`) | West close `(100, 78, 76)` (`M1`); East `(89, 65, 57)` (`M2`) | Procedural brick (`row_h = 0.057 m, mortar = 0.010 m, brick_w = 0.203 m`) blending warm terracotta-red & muted russet-brown (`sRGB ~142, 92, 82`, `roughness ~0.80`). **No horizontal white belt course** (first-pass error `D7`!). |
| **White Painted Wood Trim, Columns, Shutters & Zone S2** | Portico columns/entablature, **all window shutters**, sash frames, box cornices, dormer cheeks, and **South Cross-Gable (`Zone S2`)** cladding. | Column `(203, 213, 219)` (`M5`); S2 sunlit `(235, 235, 232)` | Overcast trim `(102, 105, 104)` (`M4`, sky-shaded) | Crisp architectural off-white (`sRGB ~236, 238, 240`, `roughness ~0.42`). **Shutters are WHITE, never dark green!** |
| **Charcoal-Grey Asphalt Shingles** | Architectural tab shingles on all pitched roofs, false-mansard screens, canopies & dormers. | Sunlit `(84, 94, 92)` (`M7`) / `(92, 95, 99)` (`M8`) | Overcast East `(66, 73, 86)` (`M6`) | Dark charcoal-slate (`sRGB ~68, 73, 80`, `roughness ~0.82`) with subtle `0.14 m` shingle course bump. |
| **White TPO Flat Roof Membrane** | Smooth reflective welded membrane over `Mass D` (`u = 10.50..15.60, v = 9.81..20.20 m`). | Winter sun `(184, 185, 191)` (`M9`, `ORTHO-2023`) | — | Clean matte light cool-grey/off-white (`sRGB ~215, 217, 222`, `roughness ~0.68`) with `0.6 m` seam lines. |
| **Crimson-Red Entry Door** | Gloss/semi-gloss painted 6-panel front door (`Bay 1`, `v = 11.98 m`). | `(137, 52, 52)` (`p90`) | `(123, 48, 49)` (`M10`) | Rich crimson Colonial red (`sRGB ~168, 36, 38`, `roughness ~0.35`). |
| **Precast / Limestone Sills & Concrete Porch** | Window sills, chimney cap (`11.04 m`), portico deck (`z = 0.48 m`) & 3 Bay-1 steps. | `(165, 160, 148)` | `(121, 118, 108)` (`M12`) | Pale warm grey-buff concrete/limestone (`sRGB ~178, 173, 162`, `roughness ~0.75`). |
| **Glazing & Interior Backing** | Reflective glass with white venetian blinds / curtains (`red curtain in E-B Bay 3 F1`). | — | — | Glass (`IOR 1.50, roughness 0.06`) + floor slabs (`z = 0.35, 3.35, 6.35 m`) + recessed blind/curtain planes at `0.18 m` depth (`brief 1.6`). |

---

## 7. Interior Dossier Cross-Reference & Construction Brief

### 7.1 Full Second-Pass Interior Evidence Dossier ([`interior_layout.md`](interior_layout.md))
- **Scope upgraded to Exterior + Interior (`AGENT.md` 10/10 target, 2026-12-09):** Complete multi-floor slab schedule (`1F` `+0.48 m`, `2F` `+3.50 m`, `3F` `+6.48 m` in `Masses A–C` only; `FinishLivingArea = 16,008 sq ft` = `4 × 4,002 sq ft`), `sp_render` below-grade exclusion (`B` at `-2.05 m`), dual-stairwell circulation (`Colonial walnut South stair` + `CMU/oak-tread North stair`), signature `1F` rooms (**John & Hilda Hingst Memorial Living Room** in `Mass C`, **Tiled Crimson Entrance Foyer** & **Chapter Dining Hall** in `Mass D`, **Rehmer-Barton Library / "Moose Room"** in `Mass B1`, **Schmidt Trophy Room** in `Mass B`, **Commercial Kitchen** in NW `Mass A`), `2F` Greek-lettered study suites + `4`-shower bath, `3F` **Cold-Air Dorm** (`Mass A`, `7` dormers + `2` roof ventilators) + **2 `3F` rooms** (`Mass B`, `4` dormers), calibrated interior swatches `IM1–IM10`, and through-glazing specs are documented in **[`interior_layout.md`](interior_layout.md)**.
- **Current first-pass asset interior (`build_massing_house_301841254_29ab02d.py` L327–384):** Schematic 1st-floor-only primitives oriented **180° backwards** and joined into `House_301841254` (`zero 2F/3F slabs`); replace with properly oriented `1F–3F` geometry per [`interior_layout.md`](interior_layout.md).

### 7.2 Evidence-Led Construction Brief for the Modeler
1. **Fix the 180° reversal first (`D1`):** Build in Campus World Coordinates (`AssetRoot` at `(0,0,0)`) using the exact `(u, v, z)` transform in Section 2.1 (`+u` East toward N. University St, `+v` North toward W. 6th St, `z ≥ 0.00 m` strictly!).
2. **Carve the recessed East Portico (`D2`) & 4 distinct roof masses (`D3`):** Do **not** extrude `FID 793` as one hip-roofed block! Set `Mass D`'s enclosed East brick wall at **`u = 15.60 m`** behind the 4 fluted square white columns at **`u = 17.18 m`** (`v03–v04`), build the `10.14 m` L-hipped `Mass A + B` + white `Mass B1` South Cross-Gable, the `9.27 m` `Mass C` SE Front-Gable, the `11.26 m` SE Brick Chimney (`D4`), and the `6.95–7.36 m` white TPO flat roof on `Mass D` screened by the North & East shingled false-mansards.
3. **Footprint gate discipline (`no_footprint_regression`):** Keep primary building bounds tightly matching `FID 793` (`X = [-297.99, -276.48]`, `Y = [278.32, 301.30]`, `Z = [0.00, 11.26]`), with only true attached architectural projections (`Bay-1 portico steps to u = 18.45 m → X = -279.3` [already inside `max_X = -276.48`!], `0.32 m` eaves, `SW vestibule v = -1.10 m` [already inside `min_Y = 278.32`!], and compact `North entry canopy` if within gate tolerance). Do **not** model distant street-curb retaining walls out to `X = -265 m` (`which would inflate world X bounds by +11 m and fail no_footprint_regression`!).

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Current Public Evidence Is Incomplete | Sources Checked | Modeling Consequence & Required Handling |
| :--- | :--- | :--- | :--- | :--- |
| **`G1`** | **North Elevation (`v = 21.29 m`, W. 6th St) — middle `Mass A` F1 bay (`u ≈ 9.5 m`)** | Eastern `Mass D` North bays (`2` shuttered F2 windows, `1` wide F1 NE window, North kitchen steps & white ramp rail) are now **100% resolved** by `BSP-INT-DINING-WORSHIP-2017` (*Beta Tidings* Fall 2017 p. 3), and western `Mass A` bays by `AGR-NW-NORTH`; only the middle `Mass A` F1 bay (`u ≈ 9.5 m`) behind canopy/cars remains `[E]`. | `BSP-INT-DINING-WORSHIP-2017`, `AGR-NW-NORTH`, `ORTHO-2005/2013/2018/2023`, *Beta Rays* (2013–2025). | Model proven `Mass D` North openings (`2` shuttered F2 + `1` wide F1 + kitchen door/steps/ramp) and aligned western `Mass A` `1-over-1` windows (`[E]` on `u ≈ 9.5 m` F1). |
| **`G2`** | **South Elevation (`Zone S2` White Cross-Gable `u = 8.29..11.98 m` & `Zones S3–S4` F1) — fine sash muntins** | Narrow private drive next to `519 University St` blocks frontal ground views east of `u = 9 m`; `ORTHO-2023` (`3-in` South-lean) exposes the entire South wall in bright sun, slightly overexposing white-on-white sash bars on `Zone S2`. | `ORTHO-2023`, `ORTHO-2005`, `AXD-SW-ALLEY`, `AXD-SE-OBLIQUE` (`all 10 neighbor panos checked`). | Zone widths, `Zone S2` white cladding, `2` arched South dormers (`D-S1, D-S2`), `Zone S3` wide 3-part bands, and `Zone S4` curved-hooded 3-part assembly are **proven**; sash subdivisions inside `S2–S4` are `[P/E]`. |
| **`G3`** | **GIS `NUM_LEVELS = 1` & `Shape__Area = 709.77` vs. physical building** | Purdue GIS `FID 793`/`707` lists default `NUM_LEVELS = 1, Extrution = 22` for private Greek houses and unprojected Web Mercator `Shape__Area`. | Reconciled in `Sections 1.2 & 2.2` (`SANBORN-1951` `"2½"`, `LIDAR-2018-QL2` `10.14 m`, `SV-EAST-FRONT`, `BSP-HIST-2025`). | **Resolved:** True building is `2½` stories (`Masses A–C`, `10.14 m` / `9.27 m` ridges) + `2` stories (`Mass D`, `6.95–7.36 m` flat roof) over `410.79 m²` footprint. |
