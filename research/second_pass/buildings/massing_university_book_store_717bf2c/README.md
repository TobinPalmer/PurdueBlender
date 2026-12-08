# University Book Store (`massing_university_book_store_717bf2c`) — Second-Pass Exterior Research Dossier

- **Stable Asset ID:** `massing_university_book_store_717bf2c`
- **Second-Pass Queue Rank / Owner / Mode:** Rank `68` | Owner: `Rossen` | Mode: `exterior_only` (`AGENT_BRIEF.md` §1.6, `SESSION_2026-12-08.md` §C)
- **Asset & Collection:** `modular/buildings/massing_university_book_store_717bf2c.blend` (`Asset_massing_university_book_store_717bf2c`, scene `Building_massing_university_book_store_717bf2c`, `AssetRoot` at local identity)
- **Coordinate System:** Building-local metres (`local_coordinates: true`; `+X` east, `+Y` north, `+Z` up above SW intersection sidewalk datum `z_ref = 186.975 m NAVD88 = 613.43 US survey ft`), anchored at Nominatim address point `40.4242313, -86.9100869` (`placement_origin_xy_m = [306.4291939108263, -351.85244799958355]`)
- **Reference Condition:** Post-2018 State Street Redevelopment exterior state (`2018–2025`), verified unchanged in structural massing, roof planes, awnings, fenestration, and signage across `2007–2025` photography (`S01`–`S12`), `2018` & `2023` Indiana GIO orthophotos (`S13`–`S14`), and `2018` USGS 3DEP QL2 LiDAR (`S16`).

---

## 1. Identity, Parcel Boundaries, Neighbors & Critical First-Pass Orientation Fix

### 1.1 Dual-Parcel Building Identity (`360 W State St` + `356 W State St`)
OpenStreetMap `way/117396621` v4 (`S18`, 9 vertices `V0`–`V8`, `34.53 × 38.86 m` bounding box) represents the contiguous L/stepped masonry commercial complex on the **northeast corner of North Grant Street and West State Street** in Chauncey Village, directly east across N. Grant St from **Purdue Memorial Union** (`purdue_memorial_union`) and north across W. State St from **Jerry S. Rawls Hall** (`rawls_hall`).

Cross-registration against Tippecanoe County Assessor/WFS Layers 58, 63, and 80 (`S15`, `S19`) proves `way/117396621` spans **two contiguous parcels owned/operated as University Book Store (`ClassCode 429`)**:
1. **West Main Parcel — `360 W State St` (`ParcelNo 79-07-19-282-005.000-026`, `8,263.74 sq ft`, `local X ≈ -14.34 .. +4.95 m`, `local Y ≈ -16.45 .. +22.03 m`):** Houses the primary 1-story high-parapet retail textbook/apparel hall (`Sub-volume A`), its rear white-roofed service/HVAC bay (`Sub-volume B`), and the **3-tier octagonal glazed corner turret (`Sub-volume C`)** at the 45° Southwest intersection chamfer (`V1–V2`).Founded in 1939–1940 by "Doc" Epple and "Red" Sammons (birthplace of the Purdue Pete logo in 1940), the main block received its signature camel-tan EIFS pilaster/frieze wrapper, standing-seam metal awnings, and octagonal corner turret prior to 2007 (`S06`).
2. **East Annex Parcel — `356 W State St` (`ParcelNo 79-07-19-282-004.000-026`, `7,329.88 sq ft`, `COMMENTS: UNIVERSITY BOOKSTORE`, address updated 2021-12-08 from historical `#348 W State St` visible on the transom in `S07`; `local X ≈ +4.95 .. +20.19 m`, `local Y ≈ -16.83 .. +9.69 m`):** Comprises the **2-story north-central brick bar (`Sub-volume D1`, `Z_deck = 6.75 m`)** and the **1-story Southeast retail wing (`Sub-volume D2`, `Z_deck = 4.06 m`)** wrapping toward Andrew Place, plus a private paved surface parking cutout (`X ≈ +14.0 .. +20.2 m, Y ≈ -9.5 .. +22.0 m`) on the northeast.

### 1.2 Critical Orientation Correction vs. First-Pass Baseline (`D01`)
The first-pass builder (`build_massing_university_book_store_717bf2c.py`) relied on a single directory photo (`S02`, `rvc0QR9QDp.jpg`) and **misread its camera direction by 90°**, assuming `S02` looked North from W. State St. Multi-source cross-checking (`S01`, `S02`, `S06`, `S07`, `S10`, `S13`, `S16`) proves `S02` was taken on **N. Grant Street looking East (`heading ~88°`)**:
- The 4-story limestone building at the right margin of `S02` is **Rawls Hall** south across State St (`S10`), NOT The Varsity (`101 Andrew Pl`, which is red brick with Tudor stone quoins, `S12`).
- The 2018 3DEP LiDAR point cloud (`S16`, `52` single-return roof points `H = 10.91..12.71 m`) and 2018/2023 orthophotos (`S13`, `S14`) place the **pyramidal/octagonal turret (`12.71 m` peak) exclusively at the Southwest chamfer `V1–V2` (`X = -14.2..-9.8 m, Y = -16.8..-12.0 m`)**, whereas the Southeast corner (`V3–V4`, where the first pass put a `13.77 m` glass box) is a `4.06 m` 1-story flat wing (`D2`).

### 1.3 Neighboring Asset Boundaries (Shared-Scope Exclusions)
- **North:** Separated by the Grant Street Parking Garage exit drive (`Y ≈ +23..+35 m`) from `massing_grant_street_parking_garage_pgg_f46c894` (`120 N Grant St`). Three street trees north of `V8→V0` and the fenced utility transformer pad in the NE parking corner (`X ≈ +16..+20 m, Y ≈ +18..+22 m`, outside `way/117396621`, `S11`, `S13`) are off-footprint site context — do NOT add them to `Asset_massing_university_book_store_717bf2c`.
- **East:** Separated by Andrew Place (`X ≈ +21..+29 m`) from **The Varsity** (`101 Andrew Pl`, `massing_house_117396625_dcbaf5c`, built 1928).

---

## 2. Exterior Walk-Around & Viewpoint Summary

Fifteen distinct exterior viewpoints (`S01`–`S16`, logged in `viewpoint_log.json` and indexed with hashes in `audit/massing_university_book_store_717bf2c/second_pass/reference_index.json`) establish full 3D control:
- **West (`N. Grant St`, `V0 → V1`):** Covered end-to-end by `S01` (`2025-12-20` `5120×3407` leaf-off telephoto at `~117.6 px/m`), supplemented by close-ups `S02` (Bays W3–W4 + SW turret), `S03` (Bay W1 raised entry + Window W2a), `S04` (Bay W4 brick bond & serif sign), and `S05` (under-awning soffit & recessed downlight).
- **SW Corner Turret (`V1 → V2`):** Covered from W (`S01`, `S02`, `S09`), S (`S06`), SSW oblique (`S07` showing full pyramidal standing-seam roof), and nadir orthos/LiDAR (`S13`, `S14`, `S16`).
- **South (`W. State St`, `V2 → V3`):** Covered straight-on across `360 W State St` by `S06` (`~59.3 px/m`), obliquely across `360` + `#348/356` + upper `D1` by `S07`, and up close under the `S2/S3` canopies by `S08`.
- **North & Roof (`V8 → V0`, `A`, `B`, `D1`):** Covered from ~28 m elevation by `S11` (ARSEE PMU-tower oblique looking NE) plus `S01` (`V0` return & `8.35 m` chimney), `S13`–`S14` (orthos), and `S16` (LiDAR).
- **East (`V3 → V4`, `V5 → V6`):** Covered obliquely across Andrew Place at 5K resolution in `S12` (left frame margin) plus `S13`–`S16`.

---

## 3. Exact Footprint Vertex Schedule & Per-Face Opening Schedules

### 3.1 Preserved OSM Footprint (`way/117396621`, Local Metres)
Per `modular/AGENTS.md` (`no_footprint_regression`), preserve the exact 9-vertex local polygon (`anchor = [306.429194, -351.852448]`):

| Vertex | OSM Node | Campus `X` (m) | Campus `Y` (m) | Local `X` (m) | Local `Y` (m) | Outgoing Edge | Length (m) | Azimuth (° CW from N) | Architectural Role |
|---|---|---:|---:|---:|---:|---|---:|---:|---|
| `V0` | `1322458241` | `292.088` | `-329.910` | `-14.341` | `+21.942` | `V0 → V1` | `35.549` | `179.06°` | West (`N. Grant St`) storefront wall |
| `V1` | `10145013621` | `292.673` | `-365.454` | `-13.756` | `-13.602` | `V1 → V2` | `3.618` | `133.19°` | SW 45° chamfer (`SW Glazed Turret`) |
| `V2` | `1322459396` | `295.310` | `-367.931` | `-11.119` | `-16.079` | `V2 → V3` | `30.872` | `91.40°` | South (`W. State St`) storefront (`360` + `356`) |
| `V3` | `1322458678` | `326.173` | `-368.686` | `+19.744` | `-16.834` | `V3 → V4` | `7.409` | `3.48°` | East wall of 1F SE Wing `D2` (Andrew Pl) |
| `V4` | `1322459741` | `326.623` | `-361.290` | `+20.193` | `-9.438` | `V4 → V5` | `6.124` | `269.27°` | North return of 1F SE Wing `D2` |
| `V5` | `1322459448` | `320.499` | `-361.368` | `+14.070` | `-9.516` | `V5 → V6` | `18.955` | `359.46°` | East wall of 2F Brick Wing `D1` (parking lot) |
| `V6` | `1322458734` | `320.321` | `-342.414` | `+13.892` | `+9.438` | `V6 → V7` | `8.799` | `271.66°` | North wall of 2F Brick Wing `D1` |
| `V7` | `1322459815` | `311.526` | `-342.158` | `+5.097` | `+9.694` | `V7 → V8` | `12.341` | `358.50°` | East rear wall of `360` (`A` north + `B`) |
| `V8` | `1322459140` | `311.204` | `-329.822` | `+4.775` | `+22.030` | `V8 → V0` | `19.117` | `269.73°` | North rear brick parapet wall (`360`) |

### 3.2 West Facade Opening & Bay Schedule (`V0 → V1`, `35.55 m`, Facing West onto N. Grant St)
Calibrated from `S01` (`5120×3407` at `117.58 px/m`), `S02`–`S05`, and `S16` LiDAR (`s` = distance south from `V0`; `Z` above `z_ref = 186.975 m`, keeping all wall/curb bases at `Z = 0.00 m` per `sp_render.py` rule):

| Element (North → South) | `s` from `V0` (m) | Local `Y` Span (m) | Width (m) | Vertical `Z` Span (m) | Description & Supporting Sources |
|---|---:|---:|---:|---:|---|
| **NW Brick Corner Return** | `0.00 .. 0.14` | `+21.94 .. +21.80` | `0.14` | `0.00 .. 5.05` | Exposed red running-bond brick corner + utility conduit (`S01`, `S11`) |
| **Pilaster `WP0` (NW Pier)** | `0.14 .. 0.71` | `+21.80 .. +21.24` | `0.56` | `0.00 .. 7.64` | Full-height EIFS pilaster (`+0.12 m` W projection) on `0.95 m` soldier-capped brick base (`S01`, `S03`) |
| **Bay `W1` (North Entry Bay)** | `0.71 .. 6.52` | `+21.24 .. +15.42` | `5.82` | `0.00 .. 7.64` | **Raised `7.64 m` EIFS sign parapet** (`recessed frieze Z=5.80..7.25 m` with white serif `UNIVERSITY / BOOK STORE`); **8-panel (`7`-seam) awning `AW_W1`** (`Z = 3.65..5.55 m`, `1.05 m` W proj) (`S01`, `S03`, `S11`, `S16`) |
| ↳ **Doorway `D_W1`** | `1.02 .. 2.89` | `+20.92 .. +19.05` | `1.87` | `0.25 .. 3.40` | Recessed (`0.38 m` E) clear-anodized silver aluminum double glass doors (`Z=0.25..2.52 m`) + single-pane glass transom (`Z=2.52..3.40 m`, gold/black store decal); solid red brick right of `s=2.89 m` (`S01`, `S03`) |
| **Pilaster `WP1`** | `6.52 .. 7.08` | `+15.42 .. +14.86` | `0.56` | `0.00 .. 7.64 / 7.02` | Steps parapet down from `7.64 m` (N) to standard `7.02 m` (S); `0.95 m` brick base (`S01`, `S03`, `S16`) |
| **Bay `W2` (3-Window Bay)** | `7.08 .. 18.14` | `+14.86 .. +3.80` | `11.06` | `0.00 .. 7.02` | Standard `7.02 m` EIFS parapet (`frieze panel Z=5.65..6.60 m`); **14-panel (`13`-seam) awning `AW_W2`** (`Z = 3.60..5.48 m`, `1.05 m` W proj); **`3` paired white-framed display windows** over `0.19 m` soldier-brick sills (`S01`, `S03`): |
| ↳ **Windows `W2a, W2b, W2c`** | `7.46..9.53` / `11.48..13.55` / `15.54..17.60` | `+14.48..+12.42` / `+10.46..+8.39` / `+6.40..+4.34` | `2.07` each | `1.28 .. 3.21` | Recessed `0.12 m`; wide (`90 mm`) **bright white** outer frame + `80 mm` central vertical mullion (`2` equal vertical panes per window); `1.95 m` brick piers between windows (`S01`, `S03`) |
| **Pilaster `WP2`** | `18.14 .. 18.70` | `+3.80 .. +3.24` | `0.56` | `0.00 .. 7.02` | Full-height EIFS pilaster (`+0.12 m` proj) on `0.90 m` soldier-capped brick base (`S01`) |
| **Bay `W3` (Door + 2 Windows)** | `18.70 .. 25.94` | `+3.24 .. -4.00` | `7.24` | `0.00 .. 7.02` | Standard `7.02 m` EIFS parapet; **11-panel (`10`-seam) awning `AW_W3`** (`Z = 3.55..5.45 m`, `1.05 m` W proj) (`S01`, `S02`): |
| ↳ **Window `W3a` (North)** | `19.08 .. 21.01` | `+2.87 .. +0.94` | `1.93` | `1.15 .. 3.05` | Paired **bright white** 2-pane display window over soldier-brick sill (`S01`, `S02`) |
| ↳ **Doorway `D_W2` (Center)** | `21.43 .. 23.13` | `+0.51 .. -1.19` | `1.70` | `0.12 .. 2.46` | Recessed (`0.32 m` E) **silver-anodized aluminum** double glass doors with horizontal push bars; **NO transom** (`brick courses between Z=2.46 m head and awning soffit`) (`S01`, `S02`) |
| ↳ **Window `W3b` (South)** | `23.56 .. 25.49` | `-1.62 .. -3.55` | `1.93` | `1.12 .. 3.02` | Paired **bright white** 2-pane display window over soldier-brick sill (`S01`, `S02`) |
| **Pilaster `WP3`** | `25.94 .. 26.51` | `-4.00 .. -4.57` | `0.57` | `0.00 .. 7.02` | Full-height EIFS pilaster on `0.85 m` projecting soldier-capped brick base (`S01`, `S02`, `S05`) |
| **Bay `W4` (Brick Sign Wall)** | `26.51 .. 33.42` | `-4.57 .. -11.48` | `6.91` | `0.00 .. 7.02` | **12-panel (`11`-seam) awning `AW_W4`** (`Z = 3.50..5.42 m`, `1.05 m` W proj, recessed soffit downlights `S05`); windowless red brick wall with **pin-mounted white serif `UNIVERSITY` / `BOOK STORE`** (`s=28.3..31.6 m, Z=1.85..2.85 m`, `S01`, `S02`, `S04`); **cyma-scroll parapet cap** at south end (`s=32.3..33.4 m`, rising `7.02 → 7.75 m`); **cast-concrete sidewalk curb** (`s=30.4..34.8 m`, `0.22 m` thick, `Z=0.00..0.58 m`) (`S02`, `S04`) |
| **Pilaster `WP4` (Turret Pier)** | `33.42 .. 34.38` | `-11.48 .. -12.44` | `0.96` | `0.00 .. 8.00` | Heavy turret-flanking EIFS pier (`+0.22 m` proj) with `2` stacked recessed shaft panels, `0.78 m` brick plinth, and molded `8.00 m` cornice cap (`S02`, `S16`) |
| **Turret West Glass Facet** | `34.38 .. 35.55` | `-12.44 .. -13.60` | `1.17` | `0.78 .. 6.48` | West return facet of SW Glazed Turret (`Section 4.1`) (`S02`, `S09`) |

### 3.3 South Facade Opening & Bay Schedule (`V2 → V3`, `30.87 m`, Facing South onto W. State St)
Calibrated from `S06` (`59.31 px/m`), `S07`, `S08`, `S12`, and `S16` LiDAR (`local X` from `-11.119 m` at `V2` to `+19.744 m` at `V3`):

| Element (West → East) | Local `X` Span (m) | Width (m) | Vertical `Z` Span (m) | Description & Supporting Sources |
|---|---:|---:|---:|---|
| **Turret South Glass Facet** | `-11.12 .. -9.62` | `1.50` | `0.78 .. 6.48` | South return facet of SW Glazed Turret over `0.78 m` soldier-capped red-brick plinth (`S06`, `S07`) |
| **Pilaster `SP0` (Turret Pier)** | `-9.62 .. -8.74` | `0.88` | `0.00 .. 8.00` | Heavy EIFS pier (`+0.22 m` S proj) matching `WP4`, `2` recessed vertical panels, `0.78 m` brick plinth, `8.00 m` cap (`S06`, `S07`, `S16`) |
| **Bay `S1` (West Display Bay)** | `-8.74 .. -6.85` | `1.89` | `0.00 .. 6.98` | Concave **cyma-scroll parapet wing** (`X=-8.74..-7.46 m`, `Z=7.75 → 6.98 m`); **5-panel (`4`-seam) awning `AW_S1`** (`Z=3.55..5.35 m`, `0.95 m` S proj); **1 wide silver-aluminum display window** (`Z=0.78..3.45 m`, transom bar `Z=2.85 m`) over `0.78 m` soldier-capped brick wall (`S06`, `S07`) |
| **Pilaster `SP1`** | `-6.85 .. -6.21` | `0.64` | `0.00 .. 6.98` | Full-height EIFS pilaster (`+0.14 m` S proj) on `0.78 m` soldier-capped brick plinth (`S06`, `S07`) |
| **Bay `S2` (Grand Main Entry)** | `-6.21 .. -1.15` | `5.06` | `0.00 .. 6.98` | **TALL DEEP 11-panel (`10`-seam) awning `AW_S2`** (`Z_lip = 3.48 m` → **`Z_top = 6.45 m`**, **`1.65 m` S projection** verified by LiDAR `Y_min = -18.05 m`); **3-step red-brick porch** (`Z=0.00..0.42 m` across full `5.06 m` bay); **`1.15 m`-deep splayed aluminum storefront** (`0.42 m` outer sidelights + `1.15 m` angled display panes + centered `1.48 m` double glass doors `D_S1` [`X=-4.42..-2.94 m, Z=0.42..2.58 m`] + continuous **4-bay upper glass transom** `Z=2.58..3.40 m` + square soffit downlights) (`S06`, `S07`, `S08`, `S16`) |
| **Pilaster `SP2`** | `-1.15 .. -0.51` | `0.64` | `0.00 .. 6.98` | Full-height EIFS pilaster on `0.78 m` projecting soldier-capped brick plinth (`S06`, `S07`, `S08`) |
| **Bay `S3` (Brick Sign Wall)** | `-0.51 .. +4.38` | `4.89` | `0.00 .. 6.98` | **11-panel (`10`-seam) awning `AW_S3`** (`Z=3.55..5.35 m`, `0.95 m` S proj, `LiDAR Y_min=-17.14 m`, `3` circular recessed soffit can lights + red fire strobe at right `S08`); solid red-brick wall over `0.78 m` base with **pin-mounted white serif `UNIVERSITY` / `BOOK STORE`** (`X=+0.45..+3.85 m, Z=1.95..2.90 m`) (`S06`, `S07`, `S08`) |
| **Pilaster `SP3` (`360/356` Pier)** | `+4.38 .. +4.95` | `0.57` | `0.00 .. 6.98` | East corner EIFS pilaster of `360 W State St` on `0.78 m` brick plinth (`S06`, `S07`) |
| **East 1F Wing `D2` (`356/#348`)** | `+4.95 .. +19.74` | `14.79` | `0.00 .. 4.25` | Steps down to **`4.06 m` flat roof / `4.25 m` coping** (`S16`); continuous **lower standing-seam tan metal awning `AW_D2`** (`Z=2.85..3.95 m`, `0.75 m` S proj across `X=+5.05..+19.74 m`, `S07` + `S16` LiDAR); western `#348` bay (`X=+5.10..+9.80 m`, `S07`) has `0.48 m` buff-brick sill + splayed dark-bronze/silver aluminum storefront & recessed glass door; eastern `X=+9.80..+19.74 m` **estimated** (`E`) continuation of matching 2-bay commercial display glazing/buff-CMU pier rhythm (`Gap G01`) |

### 3.4 Recessed 2F Wall (`D1` South) & East / North Rear Schedules
- **Recessed 2F South Wall of `D1` (`X = +5.85 .. +13.89 m` at `Y = -9.52 m`, `Z = 4.06 .. 6.95 m`):** Unpainted red-brown running-bond brick rising `2.89 m` above the `D2` roof deck, capped by silver/tan sheet-metal coping (`Z = 6.95 m`); `S07` shows `1` rectangular dark metal louver (`~0.75 × 0.90 m` near `X ≈ +6.6 m, Z ≈ 5.3..6.2 m`) and a silver rooftop condenser (`~1.1 × 0.9 × 1.1 m`) on the `D2` deck near `X ≈ +8.0 m`.
- **East Wall of 1F Wing `D2` (`V3 → V4`, `7.41 m` along Andrew Pl, `Z = 0.00 .. 4.25 m`):** Tan/buff painted `8-inch` (`0.20 m`) CMU block wall with `0.18 m` dark-brown metal coping (`S12`). Contains **`1` observed white-framed vertical 2-sash window** (`~0.90 m W × 1.35 m H`, `Z ≈ 1.15..2.50 m`) centered `~1.4 m` north of `V3` (`S12`); northern `4.9 m` unseen (`U`, keep clean painted CMU, no invented windows).
- **East/North Parking Cutout Walls (`V4→V5`, `V5→V6`, `V6→V7`, `V7→V8`):** `V5→V6` (`18.96 m`, `Z = 0.00..6.95 m`) has pale grey painted masonry at upper story with silver sheet-metal coping (`S12`); `V6→V7` (`8.80 m`, `Z = 0.00..6.95 m`) and `V7→V8` (`12.34 m`, `Z = 0.00..5.05 m`) are unpainted red-brown brick with silver metal coping (`S11`). Ground-level rear service doors inside the private parking lot are unseen (`U`, `Gap G02`).
- **North Rear Wall (`V8 → V0`, `19.12 m`, `Z = 0.00 .. 5.05 m`):** Unpainted red-brown running-bond brick topped by silver sheet-metal parapet coping (`S01`, `S11`). Upper wall (`Z > 3.2 m`) is **verified windowless** (`S11`); lower wall is screened by street trees/shrubs (`U`, `Gap G02` — remove the 4 fictional windows that the baseline builder placed inside the roof at `Y = +18.0 m`!).

---

## 4. Signature Architectural Details, Profiles & Depths

### 4.1 Southwest Chamfered Corner Glazed Turret & Octagonal Cupola (`Sub-volume C`, `V1–V2`)
This landmark feature (`S02`, `S06`, `S07`, `S09`, `S13`, `S16`) anchors the Grant & State intersection and requires accurate multi-tier 3D geometry:
1. **Plan Footprint (`local X = -14.15 .. -9.62 m`, `local Y = -16.80 .. -12.00 m`):** Spans the `3.618 m` 45° chamfer `V1→V2` plus the `1.17 m` West glass return (`V1` to `WP4`) and `1.50 m` South glass return (`V2` to `SP0`), forming **3 exterior showcase facets** (`West 270°`, `SW 225°`, `South 180°`) divided by `0.22 m × 0.22 m` silver anodized aluminum corner mullions.
2. **Tier 1 — Red-Brick Base Plinth (`Z = 0.00 .. 0.78 m`):** Running-bond red brick capped by a `0.19 m` projecting vertical soldier-brick sill (`+0.04 m` proud of upper glass plane).
3. **Tier 2 — 2-Part Tall Showcase Glazing (`Z = 0.78 .. 5.32 m`):** Clear/lightly tinted double-height display glass recessed `0.06 m` inside aluminum mullions, divided horizontally at `Z = 4.20 m` by a `0.09 m` silver aluminum transom bar (`lower pane 3.42 m H`, `upper pane 1.03 m H`).
4. **Tier 3 — Clerestory Sign Band & Flanking `8.00 m` Piers (`Z = 5.32 .. 8.00 m`):**
   - Molded camel-tan EIFS intermediate cornice (`Z = 5.32 .. 5.85 m`, `+0.16 m` projection),
   - Fixed horizontal clerestory windows on all 3 facets (`Z = 5.85 .. 6.48 m`, framed by EIFS corner posts),
   - Upper showcase cornice & flat setback roof ledge (`Z = 6.48 .. 8.00 m`), aligning with the molded caps of the heavy flanking EIFS piers **`WP4`** (`0.96 m` W) and **`SP0`** (`0.88 m` W).
   - **Cyma-Scroll Parapet Wings (`S02`, `S06`, `S07`):** Smooth concave S-curve EIFS scroll walls (`0.42 m` thick, capped with stepped tan coping) transitioning down from `Z = 7.75 m` against `WP4` (northward `~1.15 m`) and `SP0` (eastward `~1.28 m`) to the `7.00 m` main parapets.
5. **Tier 4 — Stepped-In Octagonal Cupola Lantern (`Z = 8.00 .. 10.95 m`):**
   - Regular/semi-regular octagon (`circumscribed width ~3.85 m`, centered at `local X = -12.00 m, Y = -14.45 m`, inset `~0.40 m` inside Tier 3),
   - Exterior facets carry **`2×2` grid-mullioned clear glass windows** (`Z = 8.20 .. 10.35 m`; white/silver `60 mm` sash frames; **see-through in daylight**, proven by sky shining straight through the cupola in `S07` and `S09` — keep the cupola interior open and glazed on all visible facets with NO opaque core block!),
   - Topped by a multi-stepped projecting EIFS/metal cupola cornice + gutter (`Z = 10.35 .. 10.95 m`, `+0.26 m` overhang; `52` LiDAR edge points at `10.91..11.05 m`).
6. **Tier 5 — Octagonal / Pyramidal Standing-Seam Metal Roof (`Z = 10.95 .. 12.71 m`):**
   - 8-sided (octagonal) hipped roof in warm camel-tan standing-seam metal (`matching awning color`, `2` standing seams per facet plus hip ridge caps, `S07`, `S13`), rising `1.76 m` (`~38.5°` slope) to a single apex at **`(local X = -12.00 m, Y = -14.49 m, Z = 12.71 m)`** (`S16` single-return LiDAR peak `12.706 m`).

### 4.2 EIFS Pilasters, Freestanding Frieze Parapets & Dimensional Serif Signage
- **Freestanding Parapet Thickness (`S11`):** `S11` reveals from behind that the `7.00 m` West and South EIFS parapets (`7.64 m` at `Bay W1`) rise `~1.85–2.50 m` above the `4.4–5.15 m` `Sub-volume A` EPDM roof deck as **`0.45 m`-thick EIFS-clad parapet walls** capped with `0.48 m`-wide sheet-metal coping.
- **Frieze Panel Relief (`S01`, `S03`, `S06`, `S08`):** Between each pair of pilasters (`+0.12..0.14 m` proud of brick wall), the EIFS frieze has a continuous lower base molding (`Z = 5.45..5.60 m`, `+0.08 m`), a **recessed rectangular panel (`Z = 5.65..6.60 m`, inset `0.04 m` inside a `0.18 m` raised border frame)**, and a stepped top cornice (`Z = 6.72..7.00 m`, `+0.16 m`).
- **Three `UNIVERSITY / BOOK STORE` Sign Locations (`S01`, `S03`, `S04`, `S06`, `S08`):**
  1. **West `Bay W1` Raised Frieze (`Z = 6.15..6.95 m`):** Pin-mounted **off-white classic serif capitals** (`2` centered lines, `~0.34 m` letter height, `25 mm` extrusion) inside the raised EIFS frieze panel (`S01`, `S03`, `S11`).
  2. **West `Bay W4` Brick Wall (`Z = 1.85..2.85 m`, `s = 28.3..31.6 m`):** Larger (`~0.42 m` cap height, `30 mm` depth + `20 mm` standoff pins) matte-white Roman serif letters mounted directly onto the red brick (`S01`, `S02`, `S04`, `S05`).
  3. **South `Bay S3` Brick Wall (`Z = 1.95..2.90 m`, `X = +0.45..+3.85 m`):** Identical matte-white Roman serif 2-line sign centered on the brick bay (`S06`, `S07`, `S08`).

### 4.3 Segmented Standing-Seam Mansard Awnings & Soffit Lighting
- **Cross-Section Profile (`S03`, `S05`, `S08`, `S16`):** Steep (`~60°`) sloped standing-seam metal front face (`panel pitch ~0.52–0.56 m`, standing rib `22 mm W × 32 mm H`), `0.14 m` vertical bottom fascia valence (`no scallops`), triangular closed metal side cheeks, and a **flat horizontal cream soffit panel** at `Z ≈ 3.48–3.60 m` containing **`0.18 m` dark-ringed recessed circular downlights** (`3–4` per bay, `S05`, `S08`).
- **Exact Bay-by-Bay Panel Counts:** `AW_W1 = 8 panels`, `AW_W2 = 14 panels`, `AW_W3 = 11 panels`, `AW_W4 = 12 panels`; `AW_S1 = 5 panels`, **`AW_S2 = 11 panels` (`tall/deep: Z = 3.48..6.45 m, 1.65 m S proj`)**, `AW_S3 = 11 panels`; `AW_D2` (`356 W State St`) = lower continuous awning (`Z = 2.85..3.95 m, 0.75 m S proj`, `~26` panels across `14.7 m`).

---

## 5. Roof, Massing, LiDAR Metrology & `sp_render.py` Ground Constraint

### 5.1 LiDAR Dataset Provenance & Coordinate Transformation
- **Source:** Indiana Statewide 2018 USGS 3DEP QL2 LiDAR (`in2018_30001880_12.copc.laz` + `in2018_30001885_12.copc.laz`, `S16`), `135,462` points clipped around `(306.43, -351.85) m` (`2,462` strictly inside `way/117396621`).
- **Native CRS & Conversion:** Horizontal `EPSG:2968` (NAD83(HARN) / Indiana West, US survey feet) → `WGS84` via `pyproj` → project campus/local XY; Vertical `NAVD88` (US survey feet × `0.3048006096 = metres`). Reference `Z = 0.000 m` set to SW entrance sidewalk median (`z_ref = 186.975 m NAVD88`).

### 5.2 Sub-Volume Roof & Equipment Schedule (Measured, `±0.03–0.05 m`)

| Sub-Volume / Feature | Local `X` Span (m) | Local `Y` Span (m) | Deck `Z` (m) | Parapet / Peak `Z` (m) | Roof Material & Equipment (`S01`, `S07`, `S11`, `S13`, `S16`) |
|---|---:|---:|---:|---:|---|
| **`A` — Main Retail Hall (`360`)** | `-14.34 .. +5.05` | `-16.45 .. +16.40` | `5.15` (S) → `4.44` (N) | `7.00` (W/S EIFS), `7.64` (`W1` NW) | Black EPDM membrane (`0.4°` drainage slope N); `4` white/grey packaged RTUs (`RTU_A1` at `(-9.0,-9.5)`, `RTU_A2` at `(-1.2,-10.1, Z=6.05)`, `RTU_A3` at `(-7.8,+4.7, Z=5.75)`, `RTU_A4` at `(-2.2,+1.2, Z=5.80)`) |
| **Tall Red-Brick Chimney Stack** | `+2.80 .. +3.85` | `+5.45 .. +6.50` | rises from `A` | **`8.35`** (concrete cap) | `1.05 × 1.05 m` running-bond red-brick stack + `0.10 m` grey cast-concrete cap (`S01`, `S16`); secondary `0.45×0.45 m` brick flue (`Z=6.45 m`) `~1.8 m` south (`S01`) |
| **`B` — North Service Roof (`360`)** | `-14.34 .. +4.78` | `+16.40 .. +22.03` | `4.66` | `5.05` (brick + silver coping) | Bright white TPO/PVC membrane separated from `A` by `0.35 m` coped brick step-wall at `Y=+16.40 m` (`S11`, `S13`); `2` RTUs (`teal unit` at `(-8.1,+19.4, Z=5.68)`, `white unit` at `(-3.5,+19.8, Z=5.68)`) |
| **`C` — SW Corner Glazed Turret** | `-14.15 .. -9.62` | `-16.80 .. -12.00` | `8.00` (ledge) | `10.95` (eave) / **`12.71`** (peak) | Stepped octagonal glass cupola (`8.00..10.95 m`) + camel-tan standing-seam pyramidal hip roof (`10.95..12.71 m`) |
| **`D1` — East 2-Story Wing (`356`)** | `+5.05 .. +13.95` | `-9.52 .. +9.55` | `6.75` | `6.95` (silver coping) | Black EPDM membrane; `2` rooftop HVAC units (`(-+11.5,-7.2, Z=7.70)` and `(+12.3,+2.8, Z=7.58)`, `S13`, `S16`) |
| **`D2` — SE 1-Story Wing (`356`)** | `+4.95 .. +20.19` | `-16.83 .. -9.44` | `4.06` | `4.25` (dark metal coping) | Dark grey/black weathered membrane; `1` silver HVAC condenser near `(+8.0,-10.5, Z=5.15)` (`S07`) |

### 5.3 Perimeter Grade Slope vs. `sp_render.py` `Z >= 0.0` Constraint (MANDATORY)
In real life (`S16` Class 2 ground), local sidewalk grade varies from `+0.70 m` (North alley) and `+0.40 m` (NW corner `V0`) to `0.00 m` (SW Grant & State corner) and `-0.35 m` (SE Andrew Pl corner `V3`). **Per `AGENT_BRIEF.md` §1.5/§1.6, `sp_render.py` places `SP_Ground` at the minimum `Z` of all geometry in `Asset_<id>`.** Therefore:
- **Keep EVERY mesh vertex strictly at `Z >= 0.000 m`** (never drop the SE wing `D2` or any foundation below `Z = 0.000 m`, which would expose a floating plinth across State & Grant!). Represent the SW Grant Street sidewalk slope visually via the `Z = 0.00..0.58 m` concrete retaining curb along `Bay W4` (`S02`) and the `Z = 0.00..0.42 m` 3-step brick entrance porch at `Bay S2` (`S06`).

---

## 6. Multi-View Material & Color Comparison

Cross-checked across overcast winter daylight (`S01`), open shade (`S02`, `S08`), direct morning/midday sun (`S03`, `S04`, `S06`, `S07`, `S12`), and elevated autumn sun (`S11`) — all RGB/albedo notes below are photographic appearance estimates, not colorimetric measurements:

1. **Primary Running-Bond Face Brick (`360` W/S/N walls, `D1` S/W/N walls, Chimney):** Standard US modular wirecut/smooth clay brick (`~203 × 57 mm`, `67.7 mm` vertical pitch) in a **variegated medium-warm red-brown** (`~75%` medium terracotta-red, `~15%` darker clinker/charcoal-brown headers/stretchers, `~10%` muted tan-orange bricks, `S04`, `S08`) with recessed medium-warm grey mortar (`roughness ~0.82`). Baseline brick `(0.38, 0.075, 0.043)` was far too dark/monotone maroon and `4×` oversized.
2. **Camel-Tan Textured EIFS Pilasters, Frieze & Turret Cladding (`S01`–`S03`, `S06`–`S08`):** Warm sand/camel-tan acrylic stucco (`matte-rough sand finish, roughness ~0.78`, `metallic = 0.0` — baseline wrongly set `metallic = 0.28`!). Appears pale cream in overexposed overcast `S02` (`high sky exposure`) but warm camel-buff in balanced daylight (`S01`, `S03`, `S07`, `S08`).
3. **Standing-Seam Metal Awnings & Turret Pyramidal Roof (`S01`–`S03`, `S06`–`S08`, `S13`):** Factory-painted warm beige/champagne-tan Kynar/fluoropolymer sheet metal (`slightly lighter and smoother than EIFS, roughness ~0.38, metallic ~0.15`), with crisp `~0.90` warm-white flat underside soffit panels.
4. **Window & Door Frames (Two Distinct Finishes!):**
   - **West Display Windows (`W2a–c, W3a–b`) & East `V3→V4` Window:** Semi-gloss **bright white** painted wood/vinyl/clad frames (`S01`–`S03`, `S12`).
   - **Entrance Doors (`D_W1, D_W2, D_S1`), South Display Windows (`S1, S2`), `#348` Storefront & SW Turret/Cupola:** Clear/satin **silver anodized aluminum** mullions (`roughness ~0.32, metallic ~0.80`) (`S02`, `S03`, `S06`–`S08`).
5. **East Annex Secondary Masonry (`S07`, `S12`):** `D2` (`356/#348`) South base has warm buff brick (`S07`); `D2` East wall (`V3→V4`) is **tan/ochre-buff painted CMU block** (`0.20 m` courses) with dark bronze-brown coping (`S12`); `D1` upper East wall (`V5→V6`) is **cool light-grey painted masonry** with silver sheet-metal coping (`S12`).
6. **Roof Membranes (`S11`, `S13`):** Matte charcoal-black EPDM (`roughness ~0.88`) on `A` and `D1`; high-albedo off-white TPO (`roughness ~0.65`) on `B`; weathered dark grey-black membrane on `D2`.

---

## 7. Evidence-Led Construction Brief & Exterior-Only Interior Note

### 7.1 Modeler Priorities for `9.5–10.0/10`
1. **Fix Orientation First (`D01`–`D03`):** Keep `AssetRoot` and the exact 9-vertex `way/117396621` outer boundary, split the mass into `A`, `B`, `C` (`SW Turret` at `V1–V2`), `D1` (`2F` at `6.75 m`), and `D2` (`1F` at `4.06 m`), and keep all geometry `Z >= 0.000 m`.
2. **Build Exact West (`35.55 m`) & South (`30.87 m`) Schedules (`D04`–`D06`):** Follow the Tables 3.2 & 3.3 coordinates, panel counts, white-vs-silver frame distinction, raised `7.64 m` `Bay W1` parapet, and tall/deep `1.65 m` `Bay S2` entrance canopy + 3-step brick porch + splayed glass entry.
3. **Model Real Depth & Silhouette Details (`D02`, `D07`):** See-through octagonal `2×2`-sash cupola (`Z = 8.00..10.95 m`) + `12.71 m` standing-seam pyramidal cap, cyma-scroll parapet wings, freestanding `0.45 m` EIFS parapet backs (`S11`), `8.35 m` red-brick chimney stack, and the `7` LiDAR-located rooftop HVAC units.

### 7.2 Interior Scope Note (`exterior_only` Mode, `AGENT_BRIEF.md` §1.6)
- **Existing Baseline Interior:** First-pass asset (`3d28146e...`) contains schematic ground-floor retail shelving, book blocks, display tables, a checkout counter, and a rear partition (`build_...py` L279–305). Per brief §1.6, **preserve or carry over existing interior objects** (fixing any clipping once outer walls/turret are corrected) and record `interior_status` (`partial` or `placeholder`) with cutaway renders on the final revision.
- **Public Interior Evidence Found (`S17` & Loc8NearMe `L02, L06, L08, L10, L16, L18, L22, L27`):** No public architectural floor plan exists; interior customer photos (`S17`) confirm a single open retail floor in `A` with a **white acoustic tile ceiling at `Z ≈ 3.35–3.50 m`** (recessed `2×4` troffers), pale cream perimeter walls, wood textbook shelving, and Purdue black/gold apparel racks. Ensure a clean ceiling plane (`Z ≈ 3.45 m`, clear of all `Z <= 3.40 m` storefront heads!) and floor slab (`Z ≈ 0.05–0.15 m`) prevent sky/void light leaks through storefront glass, while keeping the SW Turret upper showcase (`Z = 0.78..6.48 m`) and cupola (`Z = 8.00..10.45 m`) cleanly open/transparent as in `S06`, `S07`, and `S09`.

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Evidence Is Incomplete | Sources Tried | Modeling Guidance & Score Impact |
|---|---|---|---|---|
| **G01** | **South Facade Eastern ~9.9 m of `356 W State St` (`D2`, `local X = +9.80 .. +19.74 m`)** | `S07` frames `360 W State St` plus the western `#348` bay (`X = +4.95..+9.80 m`) of `D2`, while `S16` LiDAR proves the lower standing-seam awning `AW_D2` runs continuously to `X = +19.79 m` (`V3`) and `S12` shows the SE corner CMU wall (`V3→V4`). Street-level glazing rhythm under `AW_D2` from `X = +9.8..+19.7 m` is outside `S07`'s right edge. | 131 Flickr candidates + 3 local photographer streams (`wacamerabuff`, `gumprecht`, `eridony`), Wikimedia Commons `500 m` geosearch, KartaView API (`0` hits), Purdue e-Archives, all 27 Loc8NearMe gallery items, `petescustomprinting.com`, `purdueu.com`, Tippecanoe WFS Layer 49 (county image paths not publicly served over HTTP). | Continue the LiDAR-verified `AW_D2` standing-seam awning (`Z = 2.85..3.95 m`) and `4.25 m` coping to `V3`, and continue the observed `#348` `0.48 m` buff-brick/CMU sill + commercial aluminum display bays cleanly as a labeled **estimate (`E`)**. Minor impact (low 1-story annex wing). |
| **G02** | **Lower Rear / Parking-Cutout Walls (`V4→V5`, `V5→V6` 1F, `V6→V7` 1F, `V7→V8` 1F, `V8→V0` below `Z = 3.2 m`)** | Upper walls, brick/painted finishes, and metal copings are observed in `S01`, `S11`, and `S12`, and all roof/wall heights are measured in `S16` LiDAR, but ground-level service doors inside the private `356` parking lot and tree-screened North alley are hidden from public streets. | `S11` ARSEE aerial, Purdue e-Archives `pbuildings/1,2,3,930–932,944` Grant St Garage photos, `S12` 5K Varsity photo, `S13`–`S14` leaf-off orthophotos. | Keep unseen lower rear masonry clean and restrained (at most simple utilitarian metal service door/meter details where supported by `S01` NW utility mast); do NOT invent decorative rear windows. Document as `unverified` (`U`). |
| **G03** | **Sub-Meter Offset Between Volunteer `way/117396621` & 2018 LiDAR Roof Drip (`~0.4–0.7 m` on `V8→V0` & `V3→V4`)** | Volunteer OSM polygon (`S18`, `34.53 × 38.86 m`) matches LiDAR/ortho walls within `0.1–0.3 m` on West/South (`V0→V1→V2→V3`) and within `~0.5–0.7 m` on North/East (`S15`, `S16`). | `S13` 2023 ortho, `S15` Esri z20 + County Parcels, `S16` 2018 3DEP QL2 LiDAR, `S18` OSM. | Per `modular/AGENTS.md` (`no_footprint_regression`), **preserve the exact `way/117396621` outer footprint** for shell walls and place internal step walls (`B` at `Y=+16.40 m`, `D1` West step at `X=+5.05..+5.85 m`) inside it. |
