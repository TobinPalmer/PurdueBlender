# Second-Pass Exterior Research Dossier — Von's Shops (`massing_von_s_d207e41`)

- **Stable Building ID:** `massing_von_s_d207e41` (README Second-Pass Queue Rank **124**, Owner: **Rossen**, Mode: **`exterior_only`**)
- **Asset Path:** `modular/buildings/massing_von_s_d207e41.blend` (Scene: `Building_massing_von_s_d207e41`, Collection: `Asset_massing_von_s_d207e41`)
- **Street Addresses:** `315`, `317`, `319–325`, and `329 W. State Street`, West Lafayette, IN 47906 (SE corner of W. State Street & S. Pierce Street, Chauncey Village)
- **Target Reference Era:** Contemporary condition (**2023–2026**, post-2018 State Street Redevelopment; building architecture, paint scheme, awning, and murals verified unchanged across 2012–2026 in `S01, S04, S06–S10`)
- **Dossier Status:** Construction-ready exterior brief with explicit minor rear/lightwell gaps (`G1`–`G3`) documented in §9
- **Companion Files:** [`coverage_matrix.md`](coverage_matrix.md), [`viewpoint_log.json`](viewpoint_log.json), [`discrepancy_checklist.md`](discrepancy_checklist.md), [`research_report.md`](research_report.md), [`audit/massing_von_s_d207e41/second_pass/reference_index.json`](../../../../audit/massing_von_s_d207e41/second_pass/reference_index.json), and `S01`–`S16` in [`audit/massing_von_s_d207e41/second_pass/sources/`](../../../../audit/massing_von_s_d207e41/second_pass/sources/)

---

## 1. Identity, Chronology, and Shared-Structure Resolution

### 1.1 Resolution of the Multi-Storefront Complex (`OSM way 116427236`)
OpenStreetMap `way 116427236` (`building=retail, name=Von's`, projected area `975.21 m²`) is a single contiguous masonry commercial block occupying the southeast corner of W. State Street and S. Pierce Street. Live OpenStreetMap address/POI nodes (`osm_v06_bbox.osm`), Von's official history (`vonsshops.com/history`), and the Purdue University Urban Matters Lab / City of West Lafayette heritage study (`S07, S14, S15`) establish that **three distinct historic early-20th-century buildings** stand side-by-side inside this single 8-vertex footprint, all owned since 1979 by Von's founders John and Sylvia von Erdmannsdorff:

1. **Mass C — `315 W. State Street` (East 1-Story Building, `Von's Books`):**
   - Constructed **c. 1907–1915** (`Sanborn 1907/1915`). Occupied **September 1926 – c. 1965** by the **West Lafayette Post Office**, described in the September 6, 1926 *Journal & Courier* as *"an attractive one-story building of red brick, with limestone finish"* (`S07` text).
   - Occupied **c. 1966–1972** by **University One-Hour Cleaners** (whose cream-and-red painted wall sign still survives on East `Edge E6`, `S06, S07, S11`).
   - Occupied since **1973** by **Von's Book Shop** (initially sharing with The Copy Print Shop before taking over the entire building and basement).
2. **Mass B — `317 W. State Street` (Central 3-Story Flat-Roof Building + Stepped 2-Story & 1-Story Rear Extensions):**
   - Pre-1915 three-story commercial masonry block (`S15`) housing **Von's Beads & Jewelry, Cards & Novelties, and Records** on the ground floor (`OSM node 1312604556` at `X = 418.1, Y = -400.2 m`) with residential apartments and book storage on `F2–F3`. Survived a November 29, 2005 third-floor electrical fire without alteration to its exterior masonry or Classical cornice (`S14`).
3. **Mass A — `319–329 W. State Street` (West 2.5-Story Gabled Corner Building):**
   - Built **1910** (`S04` metadata & `S15`). Purchased by the von Erdmannsdorffs in **1979** (*"Purchased main building that now houses audio-video, cards, records, Harry's Chocolate shop (leases from Von's), and apartments on upper floors"*).
   - Eastern/central ground-floor storefronts (`319, 321, 323, 325 W. State St.`, `OSM nodes 1312604408 & 1312604366`) house **Von's Fashions, Gifts, Posters, Comics, and Music/Video**.
   - Westernmost corner storefront (`329 W. State St.`, `OSM node 1705344772` at `X = 392.9, Y = -398.5 m`) is leased from Von's by **Harry's Chocolate Shop** (operating continuously here since 1919). **Important boundary confirmation:** `modular/manifest.json` contains **no** separate asset for Harry's Chocolate Shop; `329 W. State St.` is an integral corner bay of `OSM way 116427236` (`massing_von_s_d207e41`) and must be modeled as Mass A's northwest corner storefront (`S04, S05`).

### 1.2 Neighboring Assets (Excluded from `massing_von_s_d207e41`)
- **East across parking drive (`dist ~8.5 m` east of `E6`):** `311 W. State St.` (`OSM way 116427223`, former Burger Chef / Von's Restaurant / Von's Computers / LovShack / Von's Dough Shack, leased since 2017 to Jimmy John's) is a separate asset **`jimmy_john_s_12edba1`**. Do not include it or its freestanding pylon sign.
- **South across service alley (`Y < -420 m`):** Residential frame/brick apartments (`massing_house_1040689753_0542323` at `Y = -425..-420.5 m`) are separate assets.
- **West across S. Pierce St. (`X < 374 m`):** Jerry S. Rawls Hall (`rawls_hall`).
- **Streetscape furniture:** Post-2018 municipal black metal sidewalk railings, bike racks, street trees, and traffic signal poles along W. State St. (`S08–S10`) sit outside the building footprint in public right-of-way and must **not** be added to `Asset_massing_von_s_d207e41`.

---

## 2. Coordinate Frame, 8-Vertex Footprint, and Internal Sub-Masses

### 2.1 Verified Perimeter Ring (`OSM way 116427236`)
`massing_von_s_d207e41` uses **campus world coordinates** (`placement_transform = identity`; `+X` East, `+Y` North, `+Z` Up in metres from `40.4274° N, -86.9137° W`). All 8 perimeter vertices (`CCW` winding, area `975.21 m²`) must be preserved without regression:

| Vertex | Lon (`EPSG:4326`) | Lat (`EPSG:4326`) | Campus `X` (m) | Campus `Y` (m) | Outgoing Edge | Length (m / ft) | Outward Normal `(nx, ny)` | Outward Azimuth | Architectural Role |
| :---: | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | --- |
| **`V0`** | `-86.9090997` | `40.4238940` | `390.1542` | `-389.3062` | **`E0`** (`V0→V1`) | `20.110 m` (`66.0 ft`) | `(-1.0000, +0.0072)` | `270.4°` (W) | Mass A West gable wall along S. Pierce St. |
| **`V1`** | `-86.9091014` | `40.4237129` | `390.0100` | `-409.4156` | **`E1`** (`V1→V2`) | `20.523 m` (`67.3 ft`) | `(-0.0271, -0.9996)` | `181.6°` (S) | Mass A South rear service apron / cooler line |
| **`V2`** | `-86.9088595` | `40.4237079` | `410.5257` | `-409.9708` | **`E2`** (`V2→V3`) | `5.475 m` (`18.0 ft`) | `(-0.9999, -0.0155)` | `270.9°` (W) | Mass B Rear 1-story/2-story west return wall |
| **`V3`** | `-86.9088605` | `40.4236586` | `410.4409` | `-415.4451` | **`E3`** (`V3→V4`) | `11.922 m` (`39.1 ft`) | `(-0.0494, -0.9988)` | `182.8°` (S) | Mass B Rear 1-story loading dock south wall |
| **`V4`** | `-86.9087201` | `40.4236533` | `422.3483` | `-416.0336` | **`E4`** (`V4→V5`) | `0.655 m` (`2.1 ft`) | `(-0.9999, -0.0129)` | `270.7°` (W) | `0.66 m` step between Mass B rear & Mass C rear |
| **`V5`** | `-86.9087202` | `40.4236474` | `422.3398` | `-416.6887` | **`E5`** (`V5→V6`) | `8.976 m` (`29.4 ft`) | `(-0.0272, -0.9996)` | `181.6°` (S) | Mass C (`315`) 1-story south rear wall |
| **`V6`** | `-86.9086144` | `40.4236452` | `431.3128` | `-416.9330` | **`E6`** (`V6→V7`) | `26.140 m` (`85.8 ft`) | `(+0.9961, -0.0880)` | `95.0°` (E) | Mass C (`315`) 1-story east wall (murals + 8 openings) |
| **`V7`** | `-86.9085873` | `40.4238797` | `433.6112` | `-390.8941` | **`E7`** (`V7→V0`) | `43.486 m` (`142.7 ft`) | `(+0.0365, +0.9993)` | `2.1°` (N) | Continuous W. State St. frontage (`315`, `317`, `319–329`) |

### 2.2 Internal Plan Partitioning (`S01, S02, S03` True-Nadir Ortho + LiDAR)
Along the `43.486 m` North frontage `E7` (`V7 → V0`, running WNW at `az 272.09°`), let `s_N` be distance measured **east-to-west from `V7` (`0.00 m`) to `V0` (`43.486 m`)**, or equivalently `u_N` measured **west-to-east from `V0` (`0.00 m`) to `V7` (`43.486 m`)**:

| Sub-Volume | Campus `X` Bounds (m) | Campus `Y` Bounds (m) | Width along `E7` | Plan Description & Party-Wall Geometry |
| --- | --- | --- | :---: | --- |
| **Mass A Main Gabled Block (`319–329`)** | `390.01 .. 410.00` | `-408.10 .. -389.31` | `19.86 m` (`u_N = 0.00..19.86 m`) | 2.5-story corner commercial block (`65.2 ft × 60.7 ft`). South brick eave wall stands at `Y ≈ -408.10 m` (`~1.3–1.8 m` north of `E1`). |
| **Mass A Rear Service Apron / Enclosures** | `390.01 .. 410.53` | `-409.97 .. -408.10` | — | `1.3–1.8 m` south strip to `E1`: keep ground slab/curb on `V1–V2` (`Z = 0..0.20 m`) plus low enclosed cooler/stair sheds on west (`X = 390.5..399.5 m`, `H = 3.6–7.0 m`) and 5 condenser boxes on east (`X = 400.5..409.0 m`) (`S01–S03`). |
| **Central Lightwell Slot** | `409.70 .. 411.30` | `-408.10 .. -395.30` | — (bridged at N) | North `5.3 m` (`Y = -395.3..-390.0 m`) is full-height party-wall contact at `X = 410.00 m`; south of `Y = -395.3 m`, Mass B steps east to `X = 411.30 m`, leaving a `1.3–1.6 m × 12.8 m` lightwell floored by a `H = 4.30 m` 1-story roof (`S02, S03`). |
| **Mass B Main 3-Story Block (`317`)** | `410.00/411.30 .. 423.30` | `-408.30 .. -390.03` | `13.31 m` (`u_N = 19.86..33.17 m`) | 3-story brick block (`43.7 ft` N front, `39.4 ft` behind lightwell, `~60.0 ft` deep). Unpainted red-brick East party wall along `X = 423.30 m`. |
| **Mass B Rear 2-Story Step** | `410.50 .. 423.00` | `-411.20 .. -408.30` | — | `2.90 m` deep intermediate rear roof step (`H = 7.19 m`, `S02, S03, S11`). |
| **Mass B Rear 1-Story Loading Wing** | `410.44 .. 422.35` | `-416.03 .. -411.20` | — | Bounded by `E2`, `E3`, `E4` (`11.92 m × 4.83 m`, `H = 3.99 m`, `S01–S03, S11`). |
| **Mass C 1-Story Bookstore (`315`)** | `422.34/423.30 .. 433.61` | `-416.93 .. -390.45` | `10.32 m` (`u_N = 33.17..43.49 m`) | Bounded by `E5`, `E6`, east `10.32 m` of `E7`, and `X = 423.30 m` party wall (`~33.8 ft × 85.8 ft`). |

---

## 3. LiDAR & Vertical Datum Constraints (`S03`)

- **Dataset:** Indiana Statewide 2018 USGS 3DEP QL2 LiDAR (`in2018_30001885_12.copc.laz`, `EPSG:2968` NAD83(HARN) Indiana West `ftUS`, vertical datum `NAVD88 ftUS`, acquired April 2018 leaf-off, LAS header `2018-10-19`).
- **Local Ground Datum (`Z = 0.000 m`):** Median of `5,323` Class-2 bare-earth returns in a `0.5–15.0 m` exterior buffer around `way 116427236` is **`Z0 = 185.566 m` NAVD88 (`608.81 ftUS`)**.
  - **Side-by-side terrain slope:** West S. Pierce St. median `+0.271 m` (`185.837 m`), North W. State St. median `+0.110 m` (`185.675 m`), South rear alley median `-0.137 m` (`185.428 m`), East parking drive median `-0.308 m` (`185.258 m`).
  - **Modeling constraint (`AGENT_BRIEF.md` §1.5/1.6):** Keep all asset geometry at **`Z >= 0.000 m`** so `sp_render.py`'s `SP_Ground` plane sits flush at `Z = 0.000 m` without exposing an artificial sub-grade plinth.

### 3.1 Least-Squares Fitted Roof Planes (`H = a·X + b·Y + c` above `Z0 = 185.566 m`)

| Roof Surface | Inlier Returns | Plane Equation `H(X, Y)` (m) | RMSE (m) | Slope & Dip Azimuth | Measured Key Heights `H` above `Z0` |
| --- | :---: | --- | :---: | :---: | --- |
| **Mass A North Gable Slope** | `421 / 421` | `-0.00632·X - 0.33275·Y - 116.885` | **`0.038 m`** | `18.41°` (`~4:12`), az `1.1°` N | North eave (`Y = -389.6`): **`10.23–10.35 m`**; Ridge (`Y = -398.7..-399.3`): **`13.38–13.44 m`** |
| **Mass A South Gable Slope** | `494 / 497` | `+0.01244·X + 0.32565·Y + 138.404` | **`0.048 m`** | `18.05°` (`~3.9:12`), az `182.2°` S | South eave (`Y = -408.2`): **`10.28–10.53 m`**; Ridge (`Y = -398.7..-399.3`): **`13.38–13.44 m`** |
| **Mass B 3-Story Main Roof** | `546 / 546` | `+0.00290·X + 0.08391·Y + 44.524` | **`0.047 m`** | `4.80°`, az `178.0°` S | North deck (`Y = -390.5`): **`13.00 m`**; South rear eave (`Y = -408.0`): **`11.48 m`** |
| **Mass B 2-Story Rear Step** | `58` | Horizontal / slight south pitch | `~0.09 m` | `~2.0°` S | Deck median: **`7.19 m`** (stair/bulkhead transition up to `8.41 m`) |
| **Mass B 1-Story Rear Wing** | `103 / 121` | `-0.00095·X + 0.04556·Y + 23.279` | **`0.062 m`** | `2.61°`, az `181.2°` S | North abutment (`Y = -411.3`): **`4.37 m`**; South edge `E3` (`Y = -415.5`): **`3.68 m`** (med **`3.99 m`**) |
| **Mass C 1-Story Roof (`315`)** | `572 / 574` | `+0.00018·X + 0.03428·Y + 18.027` | **`0.021 m`** | `1.96°`, az `179.7°` S | North deck (`Y = -391.0`): **`4.71 m`**; South eave `E5` (`Y = -416.8`): **`3.81 m`** (med **`4.26 m`**) |

### 3.2 Reconciled Floor-to-Floor & Facade Datum Schedule (Photogrammetry + LiDAR)
Cross-calibrating pixel heights in `S04`, `S05`, `S06`, `S08`, `S09`, and `S11` against the LiDAR-measured cornice/parapet/roof elevations yields (`±0.08–0.12 m`):

- **Continuous North Mansard Canopy (`E7` + NW/NE wraps):**
  - Underside flat soffit height: **`Z = 2.75 m`** (`S04, S08, S13`); sloped shingle top edge against wall: **`Z = 4.15 m`**; horizontal projection from wall plane: **`1.45 m`** (`S02, S06`).
- **Mass A (`319–329 W. State St.`, 2.5-Story Gabled):**
  - `F1` Storefront bulkhead top / display sill: `Z = 0.58 m`; storefront glazing head: `Z = 2.65 m` (`transom band Z = 2.25..2.65 m`).
  - `F2` Tall `1-over-1` windows (North `E7`): sill `Z = 4.65 m`, head `Z = 7.45 m` (`height = 2.80 m`, `width ≈ 1.05 m`, `1.22 m` in Bay W6); West `E0` Pierce St. `6` segmental-arched windows: sill `Z = 4.65 m`, head `Z = 7.35 m` (`width ≈ 0.88 m`).
  - Architrave molding band (`E7`): `Z = 7.95..8.15 m`; **10 attic frieze windows**: `Z = 8.35..8.90 m` (`0.55 m` high × `0.95 m` wide); projecting **dentil/bracketed cornice**: `Z = 9.25..9.95 m`; recessed cream attic fascia wall above cornice to north eave gutter: `Z = 9.95..10.30 m`.
- **Mass B (`317 W. State St.`, 3-Story):**
  - `F1` Storefront bulkhead top: `Z = 0.58 m`; glazing/double-door head: `Z = 2.68 m`.
  - `F2` Windows (North `E7`): sill `Z = 4.65 m`, head `Z = 7.15 m` (`height = 2.50 m`, `width ≈ 0.96 m`).
  - `F3` Windows (North `E7`): sill `Z = 8.15 m`, head `Z = 10.55 m` (`height = 2.40 m`, `width ≈ 0.96 m`).
  - Architrave band (`E7`): `Z = 11.05..11.22 m`; **5 attic frieze vents**: `Z = 11.42..11.88 m` (`0.46 m × 0.85 m`); projecting **bracketed cornice**: `Z = 12.15..12.75 m` (wrapping `~1.1 m` onto East wall `S06`); stepped north parapet coping top: **`Z = 13.35 m`** (`pier caps 13.48 m`).
  - Mass B East Upper Brick Wall (`X = 423.30 m`, visible above `Z = 4.5 m` Mass C roof): `F2` window sills `~4.85 m`, heads `~6.85 m`; `F3` window sills `~8.15 m`, heads `~10.35 m` (limestone lintels `0.22 m` tall); horizontal attic vents `~11.20..11.58 m`; south-sloping brick parapet `Z = 13.25 m` (N) to `11.75 m` (S) (`S06, S10, S11`).
- **Mass C (`315 W. State St.`, 1-Story):**
  - North storefront (`E7`): brick/wood bulkhead top `Z = 0.55 m`, 4-pane display window `Z = 0.55..2.65 m`, stepped red-brick front parapet behind awning **`Z = 5.05 m`** (`S04, S06, S08`).
  - East wall (`E6`): terracotta-coped brick parapet slopes `1.96°` south from **`Z = 5.05 m`** (at NE stepped return `Y = -390.9.. -392.0 m`) to **`Z = 4.82 m`** (`Y = -392.0 m`) down to **`Z = 4.15 m`** at SE corner `V6` (`S06, S07, S11`). `5×4` steel windows `E6-1..E6-8`: limestone lug sill `Z ≈ 1.45 m`, steel lintel head `Z ≈ 3.05 m` (`height ≈ 1.60 m`).

---

## 4. Roof, Skylight, Chimney, and Rooftop Equipment Specifications

1. **Mass A Gable Roof (`319–329`):** Warm dark-brown architectural asphalt shingles (`S01, S02, S04`). Overhangs West `E0` by `~0.25 m` with dark-brown painted rake fascia; flush box gutter at North `Z ≈ 10.30 m` draining into a `0.12 m` cream-painted round downspout that runs **diagonally across the entire upper West `E0` gable wall** from `(390.15, -389.5, 10.25)` to `(390.01, -408.0, 4.90)` (`S04, S05`). Nine (`9`) small dark-brown round/mushroom roof vents (`Ø ~0.40 m, h ~0.22 m`) sit in an E-W line along `Y ≈ -399.8 m` (`X = 392..408 m`, just south of the ridge, `S01, S02`). Lattice steel TV mast (`3.05 m` tall, top `Z = 16.51 m`) at `(X = 391.6, Y = -398.8)` (`S03, S04`).
2. **Mass B Roof (`317`):** Matte charcoal-black EPDM membrane with `5` visible E-W seam ribs (`S01, S02`), surrounded on North (`Y = -390.0`), West (`L`-jog along `X = 410.0` & `411.3`), and East (`X = 423.3`) by `0.32 m` wide walls capped with light-gray/off-white metal/stone coping (`S01, S02`). Small white flat roof-access hatch (`~1.1 × 1.3 m`, `h ~0.35 m`) at `(X = 411.8, Y = -391.5)`.
3. **Square Red-Brick Chimney (`X = 423.5, Y = -403.0 m`):** Rises at the junction of Mass B's East wall and Mass C's roof (`~0.85 × 0.85 m` plan, unpainted red brick with projecting `0.12 m` Indiana limestone cap at **`Z = 12.25 m`**, `S03, S06, S10`).
4. **Mass C Historic Post-Office Skylight & Curbs (`315`):**
   - Bright white TPO membrane (`S01, S02`).
   - **Historic `2 × 4`-pane Gabled Monitor Skylight:** Centered at `(X = 429.3, Y = -397.7 m)`, footprint `~1.95 m` (E-W) × `4.10 m` (N-S), white curbed base (`h ~0.35 m`) + shallow N-S ridged metal-framed glass gable (`4` panes along Y × `2` slopes along X = `8` dark glass panes, ridge **`Z = 5.23 m`**, `S01–S03`).
   - **West Rooftop Exhaust/HVAC Curb:** `(X = 425.3, Y = -398.2 m)`, `~1.1 × 1.8 m`, top **`Z = 5.96 m`** (`S01–S03`).
   - **Southern Raised N-S Curb Beam:** Narrow white membrane-wrapped curb (`~0.45 m` wide × `8.8 m` long, `h ~0.35 m`) running along `X ≈ 428.0 m, Y = -411.5..-402.7 m` (`S01, S02`).

---

## 5. Per-Face and Per-Floor Opening Schedules

### 5.1 North Facade — `Edge E7` (`V7 → V0`, `43.486 m` along W. State Street)
Parameter `u_N` runs **west-to-east from `V0` (`u_N = 0.00 m`, NW Pierce St. corner) to `V7` (`u_N = 43.486 m`, NE parking-lot corner)**.

#### A. Upper Floors (`F2`, `F3`, and `Attic Frieze`) on `Edge E7` (`S04, S05, S09, S14`)
- **Window Reveals & Sash:** All upper `E7` windows are recessed `~0.14 m` into cream-painted brick openings with dark chocolate-brown (`#3B2D28`) wood/aluminum `1-over-1` double-hung frames (`0.07 m` jamb/head trim, `0.05 m` meeting rail at mid-height) and slightly projecting painted sills (`0.08 m` tall × `0.06 m` projection). Attic frieze vents are dark-brown single-pane/louvered horizontal rectangles recessed `~0.10 m`.

| Sub-Building & Bay | `u_N` Span (m from `V0`) | Flanking Pilasters (`0.48–0.65 m` wide, `+0.10 m` relief) | `F2` Windows (`Z = 4.65..7.45 m` Mass A; `4.65..7.15 m` Mass B) | `F3` Windows (`Z = 8.15..10.55 m`, Mass B only) | Attic Frieze Windows (`Z = 8.35..8.90 m` A; `11.42..11.88 m` B) | Tie-Rod Star / Notes |
| --- | :---: | --- | --- | --- | --- | --- |
| **Mass A — NW Quoined Pier** | `0.00 .. 0.68` | Rusticated dark-brown masonry quoins (`13` alternating blocks, `Z = 4.15..9.25 m`) | — | — | — | Heavy projecting cornice console block above (`S05-C`) |
| **Mass A — Bay W6 (`329` West)** | `0.68 .. 3.45` | Smooth brown Classical pilaster at `u_N = 3.45..3.90` | **`1`** wide `1-over-1` (`w = 1.22 m`, centered at `u_N = 2.06`) | — | **`1`** horiz. window (`w = 1.05 m`) | Above right side of `Harry's` oval sign (`S05-B`) |
| **Mass A — Bay W5 (`329` East)** | `3.90 .. 7.35` | Smooth brown Classical pilaster at `u_N = 7.35..7.80` | **`2`** `1-over-1` (`w = 1.05 m` each, centers `u_N = 4.85, 6.40`) | — | **`2`** horiz. windows (`w = 0.92 m` each) | White 5-point star anchor plate in circle between attic sill & `F2` heads (`S05-B`) |
| **Mass A — Bay W4 (`325` West)** | `7.80 .. 11.15` | Smooth brown Classical pilaster at `u_N = 11.15..11.60` | **`2`** `1-over-1` (`w = 1.05 m`, centers `u_N = 8.75, 10.20`) | — | **`2`** horiz. windows | Star tie-rod anchor centered at `Z = 7.72 m` (`S05-B`) |
| **Mass A — Bay W3 (`325` East)** | `11.60 .. 14.95` | Smooth brown Classical pilaster at `u_N = 14.95..15.40` | **`2`** `1-over-1` (`w = 1.05 m`, centers `u_N = 12.55, 14.00`) | — | **`2`** horiz. windows | Star tie-rod anchor centered at `Z = 7.72 m`; above `Von's POSTERS` (`S05-A/B`) |
| **Mass A — Bay W2 (`323` Mid)** | `15.40 .. 17.20` | Smooth brown Classical pilaster at `u_N = 17.20..17.65` | **`1`** `1-over-1` (`w = 1.00 m`, center `u_N = 16.30`) | — | **`1`** horiz. window | Narrow single-window bay (`S05-A`) |
| **Mass A — Bay W1 (`319/323` E)** | `17.65 .. 19.86` | Abuts Mass B's rusticated quoined west pilaster | **`2`** `1-over-1` (`w = 0.95 m`, centers `u_N = 18.25, 19.30`) | — | **`2`** horiz. windows | Above `Von's FASHIONS` (`S05-A`). **Mass A Totals: `10` `F2` + `10` Attic.** |
| **Mass B — West Quoined Pier** | `19.86 .. 20.48` | Rusticated dark-brown quoins (`Z = 4.15..12.15 m`) | — | — | — | Steps up `+2.8 m` above Mass A cornice (`S05-A`) |
| **Mass B — West Bay (`317` W)** | `20.48 .. 24.35` | Smooth brown center pilaster at `u_N = 24.35..24.85` (with star anchor near capital) | **`1`** `1-over-1` (`w = 0.98 m`, shifted east near `u_N = 23.25`) | **`1`** `1-over-1` (`w = 0.98 m`, aligned at `u_N = 23.25`) | **`1`** horiz. vent (`u_N = 23.25`) | Wide cream blank brick expanse on west side (`u_N = 20.5..22.5`, `S05-A, S09`) |
| **Mass B — East Bay (`317` E)** | `24.85 .. 32.55` | Rusticated dark-brown quoins at East corner `u_N = 32.55..33.17` | **`1 + 3 = 4`** `1-over-1` (`1` single at `u_N = 31.3` + `3` grouped at `u_N = 26.0, 27.3, 28.6`) | **`1 + 3 = 4`** `1-over-1` aligned directly above `F2` (`AC` in 2nd from E in `S14`) | **`1 + 3 = 4`** horiz. vents aligned above `F3` | Verified in `S04, S05-A, S09, S14`. **Mass B North Totals: `5` `F2` + `5` `F3` + `5` Attic.** |
| **Mass C (`315` 1-Story)** | `33.17 .. 43.49` | Unpainted red brick (`no upper floors`) | — (1-story parapet `Z = 5.05 m`) | — | — | Parapet steps down `-8.3 m` from Mass B (`S04, S06, S08, S10`) |

#### B. Ground Floor (`F1`, `Z = 0.00..2.75 m`) Storefront Schedule under Mansard Canopy (`S04, S05, S08, S09`)
All `F1` bays sit beneath the continuous `Z = 2.75..4.15 m` brown asphalt-shingle mansard canopy:

1. **`u_N = 0.00..1.65 m` (`329` Chamfered NW Bar Entrance — Harry's Chocolate Shop):** `45°` recessed corner vestibule (`~1.6 m × 1.6 m`) with a dark-brown round steel pipe column (`Ø 0.14 m`) supporting the corner of the awning, single wood/glass entry door (`"THE CHOCOLATE SHOP"` gold arch text on glass), and angled side display panes (`S05-B, S05-C`).
2. **`u_N = 1.65..9.60 m` (`329` North Bar Frontage):** Two `3`-pane aluminum-and-dark-brown storefront window banks (`u_N = 1.8..5.4 m` and `5.8..9.4 m`, sill `Z = 0.58 m`, small `6`-pane upper transom strip `Z = 2.28..2.65 m`) over dark-brown wood bulkheads with `2` rectangular aluminum basement vent grilles (`0.60 × 0.25 m`, `S05-B`).
3. **`u_N = 9.60..14.60 m` (`325` Music / Video / Comics Frontage):** `4`-pane display window (`u_N = 10.0..13.5 m`, red/yellow `"MUSIC | VIDEO | COMICS"` header band at top of glass) + recessed glazed single shop door (`u_N = 13.6..14.6 m`, `S05-A/B`).
4. **`u_N = 14.60..19.86 m` (`319–323` Posters / Fashions / Upper Apt Door):** `3`-pane display window (`u_N = 14.8..18.4 m`) + recessed dark-brown double-leaf wood/glass door (`u_N = 18.5..19.8 m`, `S05-A, S09`).
5. **`u_N = 19.86..33.17 m` (`317` Cards / Novelties / Beads / Jewelry):** Wide `4`-pane display window (`u_N = 20.2..24.2 m`) + recessed dark-brown glazed double entry door (`u_N = 24.3..25.8 m`, directly under `"Von's CARDS"` sign in `S09`) + `4`-pane display window (`u_N = 26.0..31.5 m`) + recessed apartment/shop door (`u_N = 31.6..32.8 m`) (`S05-A, S09`).
6. **`u_N = 33.17..43.49 m` (`315` Von's Books):** Recessed glazed entry door on west (`u_N = 33.8..35.0 m`) + wide `4`-pane clear silver-aluminum display window (`u_N = 35.2..42.3 m`, sill `Z = 0.55 m` on dark red-brown brick bulkhead with sloped rowlock sill, head `Z = 2.65 m`) + `1.18 m` solid red-brick NE corner pier (`u_N = 42.31..43.49 m`) (`S08`).

---

### 5.2 West Facade — `Edge E0` (`V0 → V1`, `20.110 m` along S. Pierce Street, `S04, S05-C, S12, S15`)
Parameter `s_W` runs **north-to-south from `V0` (`0.00 m`) to `V1` (`20.110 m`)** along the cream-painted brick gable wall:

- **Canopy Return (`s_W = 0.00..5.60 m`):** The `1.45 m` deep brown asphalt-shingle mansard canopy wraps continuously around `V0` and terminates at `s_W = 5.60 m` with a hipped return end (`S04, S05-C`).
- **`F1` Ground Floor (`Z = 0.00..4.15 m`):**
  - `s_W = 0.00..1.60 m`: Chamfered NW corner vestibule opening.
  - `s_W = 1.60..4.80 m`: `3`-pane return display window with `3` small upper transom lights over dark-brown bulkhead with centered square basement vent (`S05-C`).
  - `s_W = 6.20..7.15 m` and `7.65..8.60 m`: **`2` small high rectangular bar windows** (`w = 0.95 m, Z = 1.85..2.85 m`), deeply recessed (`0.16 m`) with dark-brown frames and projecting gray stone lug sills (`S05-C, S15`).
  - `s_W = 8.80..17.80 m`: Solid cream-painted brick bearing painted `Harry's CHOCOLATE SHOP` & `Coca-Cola` signage (see §6.4).
  - `s_W = 18.10..19.25 m`: Dark-brown flush service/delivery single door (`w = 1.05 m, Z = 0.15..2.25 m`) near SW corner `V1` (`S04, S05-C`).
- **`F2` Second Floor (`Z = 4.65..7.35 m`):** **`6` tall narrow `1-over-1` windows** (`w = 0.88 m, h = 2.70 m`), each with a **segmental-arched brick lintel**, `0.15 m` masonry reveal, dark-brown sash, and projecting stone lug sill (`0.10 m` thick), arranged in a **`2 + 4` rhythm** (`S04, S05-C`):
  - Northern spaced pair: centers at **`s_W = 2.65 m`** and **`s_W = 5.65 m`**.
  - Southern grouped quartet: centers at **`s_W = 9.35 m`**, **`11.35 m`**, **`13.25 m`**, and **`15.15 m`** (`~1.95 m` on-center spacing).
  - `s_W = 15.60..20.11 m`: Blank cream-painted brick pier (`2` small electrical/vent plates near `s_W = 16.5 m, Z = 6.8 m`).
- **Attic Gable (`Z = 7.35..13.38 m`):** Unpierced cream-painted brick rising to ridge peak at `s_W = 9.39 m` (`Y = -398.69 m, Z = 13.38 m`), crossed diagonally by the `0.12 m` cream-painted downspout from `(s_W = 0.2, Z = 10.25)` to `(s_W = 19.8, Z = 4.85)` (`S04, S05-C`).

---

### 5.3 East Elevations — `Edge E6` (`26.140 m` 1-Story) & Set-Back Mass B Upper Wall (`X = 423.30 m`)

#### A. Mass C 1-Story East Facade — `Edge E6` (`V7 → V6` north-to-south, `s_E = 0.00..26.140 m`, `S06, S07, S10, S11`)
Unpainted red-brown running-bond wire-cut brick (`mortar buff-gray`), capped by dark-brown glazed semicircular ceramic coping tiles sloping from `Z = 4.82 m` (at `s_E = 1.1 m`, behind `Z = 5.05 m` north corner step) to `Z = 4.15 m` at `V6`:

| Feature / Opening ID | `s_E` Center / Span from `V7` (m) | Width × Height (`Z` Sill..Head) | Sash / Detail Specification | Supporting Sources |
| --- | :---: | --- | --- | :---: |
| **NE Brick Corner Pier** | `0.00 .. 0.95 m` | Solid brick (`Z = 0..5.05 m`) | Stepped `5.05 m` front parapet return + east hip end of brown mansard canopy (`S06, S08`) | `S06, S08` |
| **Lower 6-Bar `Von's` Mural** | `0.95 .. 5.65 m` (`w = 4.70 m`) | `Z = 0.15 .. 4.55 m` | Painted directly on brick over `ERS!` ghost sign; `6` stacked color pill bars (see §6.2) | `S06, S10, S14` |
| **Window `E6-1` (AC bay)** | `center 6.75 m` (`6.05..7.45`) | `1.40 × 1.60 m` (`Z = 1.45..3.05`) | Limestone lug sill, dark infill header + **white window A/C unit** (`0.68×0.45×0.38 m`) over 3 lower lights | `S06, S11` |
| **Window `E6-2`** | `center 8.95 m` (`8.20..9.70`) | `1.50 × 1.60 m` (`Z = 1.45..3.05`) | Original 1926 Post Office **`5 × 4` (20-light) dark-bronze/red steel sash**, security bars, limestone sill | `S06, S11` |
| **Window `E6-3`** | `center 11.15 m` (`10.40..11.90`) | `1.50 × 1.60 m` (`Z = 1.45..3.05`) | `5 × 4` (20-light) steel sash, security bars, limestone lug sill | `S06, S11` |
| **Window `E6-4`** | `center 13.35 m` (`12.60..14.10`) | `1.50 × 1.60 m` (`Z = 1.45..3.05`) | `5 × 4` (20-light) steel sash, security bars, limestone lug sill | `S06, S11` |
| **Window `E6-5` (AC bay)** | `center 15.55 m` (`14.80..16.30`) | `1.50 × 1.60 m` (`Z = 1.45..3.05`) | `5 × 4` steel sash + **2nd white window A/C unit** + limestone sill | `S11` |
| **Window `E6-6`** | `center 17.75 m` (`17.00..18.50`) | `1.50 × 1.60 m` (`Z = 1.45..3.05`) | `5 × 4` steel sash, limestone sill | `S11` |
| **Small Opening `E6-7`** | `center 19.35 m` (`19.05..19.65`) | `0.60 × 0.95 m` (`Z = 1.65..2.60`) | Narrow recessed utility/restroom window just north of Cleaners sign | `S11` |
| **Window `E6-8` + `UNIVERSITY CLEANERS` Ghost Sign** | Window `center 21.65 m`; Sign `19.6..24.4 m` | Window `1.25 × 1.45 m` (`Z = 1.55..3.00`); Sign `Z = 3.05..4.25 m` | `5 × 4` obscure-glass steel sash w/ red iron security bars (`4` vert × `3` horiz) & limestone sill directly under `4.8 × 1.2 m` cream painted sign panel + 3-head floodlight on coping | `S07, S11` |
| **SE Solid Brick Run** | `22.30 .. 26.14 m` | Solid brick to `V6` (`Z = 0..4.15 m`) | `6` small white/maroon `Reserved Parking` plaques spaced along `E6` at `Z ≈ 0.95 m`; twin white downspouts at `V6` | `S06, S07, S11` |

#### B. Mass B Upper East Wall (`X = 423.30 m`, `Y = -390.03 .. -408.30 m`, visible above `Z = 4.5 m` Mass C roof, `S06, S10, S11`)
- **Material & Silhouette:** Unpainted red-brown running-bond brick rising from Mass C's roof (`Z ≈ 4.5 m`) to a south-sloping brick parapet (`Z = 13.25 m` at north `Y = -390.0 m`, `Z = 11.75 m` at south `Y = -408.3 m`). At the NE corner (`Y = -390.0..-391.1 m, Z = 12.15..12.75 m`), the dark-brown **Classical bracketed cornice returns `1.1 m` southward** (`S06`).
- **Upper Mural (`Y = -391.2 .. -395.8 m, Z = 9.90 .. 12.10 m`):** Black-filled, cream-bordered arched-top / pill-bottom painted sign reading **`Von's` / `• Shops •`** (`S06, S10, S11`).
- **5 Vertical Window Bays (`north-to-south` at `Y ≈ -392.4, -395.8, -399.2, -402.6, -406.0 m`):**
  - **`F3` (`Z = 8.15..10.15 m`):** **`5` `1-over-1` windows** (`w = 0.92 m, h = 2.00 m`), each with a pale **Indiana limestone rectangular lintel (`0.20 m` tall)** and **limestone lug sill (`0.12 m` tall)** (`S06, S10, S11`). Bay 1 (`Y = -392.4 m`) sits directly beneath the `Von's • Shops •` mural (`S06`).
  - **Attic Frieze Vents (`Z = 10.95..11.30 m`):** **`4` small horizontal rectangular openings** (`w = 0.72 m, h = 0.35 m`, limestone lintels & sills) aligned above Bays 2, 3, 4, and 5 (`Bay 1` is occupied by the arched top of the `Von's` mural, `S06, S11`).
  - **`F2` (`Z = 5.00..6.90 m`):** Lower `1-over-1` windows aligned on the southern bays above Mass C's roof (`visible at Bays 4–5 in S11`), plus the `0.85 × 0.85 m` red-brick chimney rising at `Y ≈ -403.0 m` to `Z = 12.25 m` (`S06, S11`).

---

### 5.4 South Rear Elevations — `Edges E5, E4, E3, E2, E1` & Mass B 3-Story Rear Wall (`S01–S03, S11, S12`)
1. **`Edge E5` (`V5 → V6`, `8.976 m`, Mass C 1-Story South Wall, `Z = 0..3.81 m`):** Unpainted red-brown brick with dark-gray metal eave gutter, twin white curved PVC/metal downspouts at SE corner `V6`, and **`1` central square multi-pane industrial steel window** (`w = 1.65 m, h = 1.55 m, Z = 1.45..3.00 m`, limestone sill) centered at `4.5 m` from `V5` (`S11`).
2. **`Edge E3` (`V3 → V4`, `11.922 m`, Mass B 1-Story Loading Wing, `Z = 0..3.99 m`):** Unpainted red brick; eastern half (`X = 417.5..421.8 m`) has a wide recessed **dark-brown double wood/steel service doorway** (`w = 2.60 m, Z = 0.00..2.35 m`) with iron security grille, topped by a white-painted wood/stucco transom panel (`Z = 2.35..3.55 m`) and a flat dark-metal canopy (`projection ~0.9 m` at `Z = 3.60 m`) (`S11`). Western half of `E3` (`X = 410.4..417.5 m`) and `5.475 m` west return `E2` (`V2 → V3`) are utilitarian red brick facing the enclosed rear parking court (`C` — see Gap `G2`).
3. **Mass B 3-Story South Wall (`Y ≈ -408.3 m`, rising from `Z = 7.19 m` to `11.48 m`):** Unpainted red brick with **`3` segmental-arched window/door openings per upper floor (`F2` & `F3`)** and a **white-painted steel/wood exterior fire-escape balcony & stair** spanning across the central/west bays (`S11`).
4. **`Edge E1` (`V1 → V2`, `20.523 m`, Mass A Rear Wall & Service Apron):** Main gabled brick rear wall stands at `Y ≈ -408.1 m` (`eave Z = 10.28–10.53 m`, painted cream near SW corner `V1` in `S12`), fronted along `Y = -409.97..-408.1 m` by single-story/stepped rear cooler & stair sheds on the west (`X = 390.2..399.5 m, H = 3.6–7.0 m`) and `5` ground/pad-mounted HVAC condensers on the east (`X = 400.5..409.0 m`) (`S01–S03`). Exact upper `F2` window positions on `E1` are occluded by summer foliage in `S12` (see Gap `G1`).

---

## 6. Signature Architectural Details, Profiles, and Painted Signage

1. **Continuous Mansard Storefront Canopy (`E7` + `E0` NW Wrap + `E6` NE Wrap):**
   - Total run: `0.8 m` on `E6` + `43.49 m` on `E7` + `5.60 m` on `E0` (`S02, S04, S06, S08`).
   - Cross-section (`S06, S13`): Horizontal soffit at `Z = 2.75 m` (`projection 1.45 m`, divided every `~2.4 m` by dark-brown `0.08 m` ribs with a centered `Ø 0.22 m` circular recessed light in each bay); vertical fascia lip `0.14 m`; sloped shingle face pitching inward at `~46°` from `(offset 1.45 m, Z = 2.89 m)` to `(offset 0.10 m, Z = 4.15 m)`, clad in warm medium-brown 3-tab asphalt shingles with hip ridges at NW and NE corners.
   - **7 Mounted Awning Signs (East to West along `E7`, `S04, S05, S08, S09`):** Six custom white-bordered, arched-crown / pill-base painted signboard plaques for Von's (`u_N ≈ 38.8 m` blue/white `"Von's BOOKS"`, `u_N ≈ 31.0 m` teal/white `"Von's BEADS • JEWELRY"`, `u_N ≈ 27.6 m` plum/white `"Von's RECORDS"`, `u_N ≈ 23.8 m` maroon/white `"Von's CARDS / CARDS • NOVELTIES"`, `u_N ≈ 18.6 m` sky-blue/white `"Von's FASHIONS"`, `u_N ≈ 13.0 m` coral-red/white `"Von's • POSTERS •"`), each lit by **2 black curved gooseneck conduit lamps** projecting `0.55 m` from `Z = 4.25 m`, plus **1 large dark-charcoal/gold oval plaque** (`w = 2.65 m × h = 1.15 m` at `u_N ≈ 5.6 m`) reading **`Harry's / CHOCOLATE SHOP / SINCE 1919`**.
2. **Lower East 6-Bar Stacked Mural (`Edge E6`, `s_E = 0.95..5.65 m, Z = 0.15..4.55 m`, `S06, S10, S14`):**
   - Hand-painted directly onto red brick (`0.005 m` decal/shader relief — **not** a thick projecting box!):
   - Crown: cream-white dome arch with black drop-shadow script **`Von's`** (with faded red **`ERS!`** of *University Cleaners* visible inside the white arch in `S06`).
   - Six (`6`) stacked rounded-end horizontal pill bands (`cream-white` outline & uppercase serif/display lettering, widening slightly from top `~3.4 m` to bottom `~4.6 m`):
     1. **`BOOKS`** — forest green fill (`#3D5B30`)
     2. **`RECORDS`** — dusty plum/mauve fill (`#5E4955`)
     3. **`GIFTS • CARDS`** — slate blue fill (`#5B7388`)
     4. **`BEADS • JEWELRY`** — weathered blue-gray fill (`#606D7A`)
     5. **`T-SHIRTS • COMICS`** — warm maroon-brown fill (`#694847`)
     6. **`POSTERS • VIDEO`** — weathered terracotta/brick-red fill (`#8E433B`) at base (`S10, S14`).
3. **Upper East Cartouche Mural (`Mass B` East wall `X = 423.30 m`, `Y = -391.2..-395.8 m, Z = 9.90..12.10 m`, `S06`):**
   - Matte black dome-topped / pill-base painted sign with cream double border and cream script **`Von's` / `• Shops •`**.
4. **Pierce Street Painted Wall Graphics (`Edge E0`, `s_W = 6.0..17.8 m`, `S04, S05-C`):**
   - Above/south of the `2` F1 bar windows (`Z ≈ 3.0..3.9 m`): white horizontal banner (`"CHOCOLATE SHOP"`) flanked by **two `Ø 0.85 m` red circular `"Coca-Cola"` medallions**. Below (`Z ≈ 0.9..2.6 m`): brown/red hand-painted text **`Harry's / CHOCOLATE SHOP / Since 1919`** and **`HOT WINGS / COLD BEER`** | **`SANDWICHES / CHILI`**.

---

## 7. Multi-View Material and Color Comparison (`S04, S06, S07, S08, S09, S11`)

*(All sRGB hex values are photographic estimates neutralized across overcast `S04/S08/S09` and direct winter/summer sunlight `S06/S07/S11` — never uncalibrated single-pixel samples.)*

| Material Element | Observed Locations | Texture / Bond / Scale | Neutral Daylight Base sRGB (Est.) | Roughness (Est.) | Supporting Views |
| --- | --- | --- | :---: | :---: | --- |
| **Cream-Painted Masonry Brick** | Mass A (`E7, E0, SW E1`) & Mass B (`E7` upper) | Running bond (`0.203 × 0.057 m` brick coursing visible under paint) | `#DDD5BC` (warm cream/ivory) | `0.78` | `S04, S05, S09, S12` |
| **Unpainted Red-Brown Wire-Cut Brick** | Mass C (`E7, E6, E5`) & Mass B (`East, West, South` walls + chimney) | Running bond (`0.205 × 0.058 m` brick, `0.011 m` light buff-gray `#ACA69B` mortar) | `#7A3A2E` to `#8C4536` (deep red-brown) | `0.86` | `S06, S07, S08, S10, S11` |
| **Dark Chocolate-Brown Trim & Storefronts** | Classical pilasters, quoins, cornices, window sash, F1 wood bulkheads & doors | Painted wood, pressed metal cornice, and painted rusticated brick quoins | `#3B2D28` (dark espresso brown) | `0.55` | `S04, S05, S08, S09` |
| **Brown Mansard & Gable Shingles** | Continuous North/NW/NE mansard canopy & Mass A gabled roof | Architectural 3-tab asphalt shingles (`~0.30 × 0.14 m` exposure) | `#5A4034` (warm medium-dark umber) | `0.88` | `S01, S02, S04, S06, S08` |
| **Indiana Oolitic Limestone Trim** | `E6 / E5 / Mass B East` window lug sills, `F3` lintels, chimney cap | Smooth weathered buff-gray cut stone | `#B5AEA0` | `0.76` | `S06, S07` |
| **Glazed Terracotta Coping** | `Edge E6` sloping 1-story parapet cap | Interlocking `0.30 m` round-top vitrified clay coping tiles | `#4A332D` | `0.38` | `S06, S07` |
| **Flat Roof Membranes** | Mass B (`black EPDM`) vs. Mass C (`white TPO`) vs. Mass B rear (`tan`) | Seamed single-ply roofing membranes | `#2B2D30` (B) / `#E5E6E2` (C) / `#9E9380` (rear) | `0.85` | `S01, S02` |
| **Storefront & Upper Glazing** | `F1` clear plate glass; `E6` obscure multipane; `F2–F3` `1-over-1` glass | Real glass shader (`IOR 1.50`, low roughness, partial transmission + interior backing) | `#1B2428` tint (`transmissive`) | `0.08` | `S04–S09` |

---

## 8. Evidence-Led Construction Brief & Interior Presence Note (`exterior_only`)

### 8.1 Modeling Priorities for Second-Pass Builder
1. **Preserve exact 8-vertex world-space perimeter (`V0..V7`) and `Z >= 0.00 m` ground rule**, while splitting the single extruded box into **Mass A (`13.4 m` E-W gable)**, **Lightwell (`4.3 m` floor)**, **Mass B (`13.0→11.5 m` 3-story + `7.2 m` & `4.0 m` rear steps)**, and **Mass C (`4.7→3.8 m` 1-story + `5.23 m` 8-pane skylight)**.
2. **Model real architectural relief:** `1.45 m` cantilevered mansard awning with paneled soffit, `0.10 m` Classical pilasters & rusticated quoined piers, `0.35–0.45 m` projecting bracketed cornices on `E7` (returning `1.1 m` onto Mass B's East wall), `0.12–0.16 m` window/door masonry reveals, `2×4` skylight curb/gable, brick chimney (`Z = 12.25 m`), `2` window AC boxes on `E6`, diagonal downspout on `E0`, and Mass B's south exterior fire escape.
3. **Move the Von's murals to the EAST elevations (`E6` north end + Mass B East upper wall)** with procedural/mesh-lettered graphic accuracy (all `6` colored bars on `E6`, arched `Von's • Shops •` cartouche on Mass B East, `UNIVERSITY CLEANERS` faded panel above `E6-8`, `6` Von's + `1` Harry's awning signs on `E7`, and `Harry's / Coca-Cola` signage on `E0`).

### 8.2 Interior Evidence & Glazing-Support Note (`AGENT_BRIEF.md` §1.6)
- **Baseline Asset Interior Status:** `none` (`build_massing_von_s_d207e41.py` L426: `"interior_status": "not modeled; no public floor plan found"`, hollow single shell with opaque stuck-on glass).
- **Public Interior Evidence Found (`S16`):** Official `vonsshops.com` department photos (`vons_wix_17..50`), Purdue StoryMap (`sm_r-Ax9JIg`), and Wikimedia Commons (`File:Von's Book Shop Basement.jpg`) document: (a) ground-floor retail rooms (`Z ≈ 0.05..3.75 m`) with **white pressed-tin ceilings**, surface linear fluorescent strip fixtures, and dense wooden bookshelves / record bins / clothing racks visible behind `E7` display windows; (b) a full below-grade **whitewashed rubblestone/concrete used-book basement** accessed by steep wooden stairs (`below grade` — must **not** be modeled per `sp_render.py` `Z >= 0` ground rule); and (c) private residential apartments and book storage on `F2–F3` of Mass A and Mass B (no public floor plans exist).
- **Required `exterior_only` Glazing Backing:** Insert horizontal interior floor slabs (`Z = 0.05, 4.25, 7.80 m`), white ceiling planes at `Z = 3.75 m`, and simple dark warm-toned shelf/blind backing planes `0.8–1.5 m` inside all `F1–F3` glazing so Cycle renders show realistic interior depth with zero black voids, sky leaks, or slab-across-window intersections.

---

## 9. Explicit Gap and Source-Conflict Register

| ID | Affected Face / Feature | Why Unresolved & Sources Tried | Modeling Constraint & Score Impact |
| :---: | --- | --- | --- |
| **`G1`** | **Mass A South Rear Wall (`Edge E1`, `X = 390.0..410.5 m`, `F1–F2` openings)** | `2018` & `2023` IGIO orthos (`S01, S02`) and `2018` LiDAR (`S03`) resolve the exact `10.28–10.53 m` south eave, `5` eastern ground condensers, and western `3.6–7.0 m` cooler/stair enclosures, while S. Pierce St. rear view (`S12`) confirms cream-painted brick at SW corner `V1`, but dense private-lot deciduous foliage screens central `F2` windows on `E1`. Checked Commons, StoryMap, Flickr, KartaView, and repo neighbor audits. | Model verified roof eave, SW painted return, low rear service enclosures, and condensers; keep unseen central `E1` upper wall conservative (plain masonry or `2–3` simple utilitarian `1-over-1` apartment windows clearly flagged as estimated). Low impact (rear alley face). |
| **`G2`** | **Mass B Rear 1-Story West Return (`Edge E2`, `5.48 m`) & West Half of `Edge E3`** | Eastern half of `E3` (`double loading door + white header + metal canopy`) is directly verified in `S11`, and roof height (`3.99 m`) is LiDAR-measured (`S03`), but `E2` faces into the narrow private parking pocket behind Mass A's condensers and has no public ground photo. | Model `E2` and west half of `E3` as plain unpainted red-brick service walls matching the visible east half of `E3` (`S11`). Minimal visual impact. |
| **`G3`** | **Inner Walls of Central `1.3 m` Lightwell Slot (`X = 409.7..411.3 m, Y = -408.1..-395.3 m`)** | Plan outline, `L`-coping, and `H = 4.3 m` bottom roof are measured in `S01–S03`, and the outer north wedge is blind red brick (`S04, S05`), but the `1.3 m` wide interior slot walls are invisible from every street viewpoint. | Model lightwell walls as unpainted red brick above `Z = 4.3 m` with white parapet coping on Mass B's west edge (`S02`). Only visible in steep overhead `roof` render. |
| **`C1`** | **Resolved First-Pass Floor-Count Conflict (`1-story parcel` vs. `upper apartments`)** | First-pass `EVIDENCE.md` noted a conflict between a 1-story county parcel summary for `315 W. State St.` and Von's history mentioning upper-floor apartments. **Fully resolved:** `315 W. State St.` (Mass C) *is* a 1-story building (`H = 3.81–4.71 m`), whereas `317` (Mass B, 3 stories) and `319–329` (Mass A, 2.5 stories) hold the upper-floor apartments inside the combined OSM footprint `way 116427236`. | **Resolved** (no remaining conflict). |
