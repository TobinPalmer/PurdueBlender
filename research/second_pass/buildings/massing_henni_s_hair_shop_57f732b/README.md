# Henni's Hair Shop (`massing_henni_s_hair_shop_57f732b`) — Second-Pass Exterior Research Dossier

- **Stable Asset ID:** `massing_henni_s_hair_shop_57f732b` (Queue Rank `136`, Rossen second-pass `exterior_only` mode)
- **Business & Historic Names:** Henni's Hair Shop / *Henni's Hairshop* (official signage & website `hennishairshop.com`, `S04–S06`); OpenStreetMap `way/116427257` (`name = "Henni's Hair Shop"`, `shop = hairdresser`, `S09`)
- **Street Address:** `121 Northwestern Avenue, West Lafayette, IN 47906-3501` (`S04, S05, S06, S10`)
- **Cadastral & State Identifiers:** Tippecanoe County / Indiana State Parcel `79-07-19-286-008.000-026` (`state_parcel_id = 790719286008000026`, `local_id = 821117010081215590`, DLGF Property Class `429` Commercial Retail, `S10`); Indiana Statewide 2018 LiDAR Building Footprint `OBJECTID = 407796` (merged Chauncey commercial block outline, `S01, S10`); no Purdue `BuildingShapesZip4` campus polygon (private off-campus Chauncey Village storefront) and unrated in IDNR SHAARD (`adjacent historic red-brick building across street at 128–136 Northwestern Ave is SHAARD 157-333-13193`, `S07`)
- **Reference Index & Staged Snapshots:** [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_henni_s_hair_shop_57f732b/second_pass/reference_index.json) (`S01–S10`) and `audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s01..s08_*.jpg`
- **Coordinate & Manifest Contract (`CRITICAL`):** `placement_transform = "identity; object coordinates retained in campus world space"` (`placement_origin_xy_m = null`, `local_bounds_m = null`). All geometry inside `Asset_massing_henni_s_hair_shop_57f732b` must be parented to an `AssetRoot` empty at `(0, 0, 0)` identity transform while **retaining campus world `(X, Y)` coordinates** (`X` East, `Y` North, `Z >= 0.00 m` up above reference East Northwestern Ave sidewalk Class-2 ground datum `Z0 = 184.654 m` NAVD88 / `605.82 ftUS`). Never recenter vertices to `(0, 0)` or the asset will displace ~558 m in `purdue_campus_master.blend` and fail `no_footprint_regression`.

---

## 1. Executive Summary, Chronology & Site Boundaries

### 1.1 Key Second-Pass Forensic Findings vs. First-Pass Baseline (`SHA 4a8ed0c7bf99...`)
Cross-examination of the first-pass asset (`1` mesh object `"Henni's Hair Shop"` + stray scene `"Review camera"`, graded `8.2/10` on first pass, `S08`) against `41,860` USGS/Indiana 3DEP QL2 LiDAR points (`S02`), 3-inch `2013` & `2023` IGIO/Esri orthophotos (`S01, S03`), the `2126 × 1091 px` official neutral-daylight SE storefront photograph (`S04`), the `2022` NE upward street oblique (`S05`), and archived/live official glazing & interior views (`S06`) uncovers seven major geometric and material errors in the baseline:

1. **Flat Parapet Roof (`8.38 m`) vs. Symmetrical `29.2°` (`6.7 : 12`) East–West Front-Gabled Roof (`Z_eave = +7.42 m`, `Z_ridge = +9.22 m`):** First-pass built a flat dark parapet box (`S08-A`). Least-squares plane fits to `183` 3DEP LiDAR roof returns (`S02`, `RMSE = 0.041–0.070 m`), corroborated by `S01, S03, S05`, prove a **symmetrical front-gabled shingled roof** (`29.45°` North slope, `29.01°` South slope) rising from boxed eaves with **classical horizontal gable returns** at `Z_eave = +7.42 m` (`+7.54 m` at wall plane) to a level East–West ridge at **`Z_ridge = +9.22 m`**, punctured by **2 rectangular skylights** (`1` North, `1` South), **3 plumbing vent stacks**, and **6 dark static attic box vents** (`S03`).
2. **Mirrored Side Elevation (`South` Party Wall Modeled Instead of `North` Alley Facade):** Because the first-pass builder mistook the NE-to-WSW camera angle of `S05` for a SE-to-NW view, it placed `4` ground-floor display windows, `3` upper windows, lap-siding seams, and a full `11.9 m` black awning along **`E0` (`P0_SW -> P1_SE`, the zero-lot-line SOUTH party wall abutting `123–127 Northwestern Ave`)**, while leaving **`E2` (`P2_NE -> P3_NW`, the exposed NORTH pedestrian alley facade)** completely blank (`S08`)! In reality, the **South wall (`E0`) has `0` windows and `0` awnings**, whereas the **North alley wall (`E2`)** has a **`2.35 m` cream-brick & black-awning corner return** (`1` `1.54 m`-wide return display window + `2` soffit drum lights), a `9.38 m` windowless painted buff/tan lower masonry run, and **exact `1` second-floor white sash window** (`w = 1.45 m` West of `P2_NE`) with unbroken horizontal lap siding westward (`S02, S03, S05, S06`).
3. **Misplaced & Miscolored Projecting `"henni's"` Blade Sign:** First-pass put a cream sign box at the SE corner (`s = 0.48 m`, `Z = 6.83 m`). Opposing obliques (`S04, S05`) and near-nadir 3-inch orthophotos (`S01, S03`) prove the double-sided backlit lightbox sign (`charcoal-black metal cabinet frame`, white acrylic faces, bold dark `"henni's"` underlined in crimson red `#C82C2C` + small `"hairshop"`, `1.30 m` projection × `0.78 m` H × `0.18 m` D) is mounted near the **horizontal center-south of the East facade (`s = 2.72 m` North of `P1_SE`, `0.41 m` South of centerline, directly above the South entrance door mullion at `Z = +4.18..+4.96 m`)**!
4. **Cool Gray Brick (`0.37, 0.38, 0.37`) vs. Warm Cream/Buff Running-Bond Brick (`#CFC7B6`) + Dark-Charcoal Rowlock Brick Sills:** Blue sky shadow in `S05` misled first-pass into modeling cool gray brick. Neutral overcast/daylight close-up `S04` and interior-out view `S06-A` prove **warm cream/buff painted/glazed running-bond brick** (`Z = 0.00..+3.88 m`, capped by a protruding brick header ledge) with **tilted dark-charcoal painted rowlock brick sills (`#2B2E32`)** beneath all three storefront display windows.
5. **Recessed Door Without Transom & Equal Windows vs. Coplanar Aluminum Storefront, Flush Door + Clear Transom & Asymmetric Display Bays:** `S04` proves the entire East storefront (`Z = +0.46..+2.51 m`) is **one flush, coplanar matte black-bronze aluminum assembly**: a wider **South display window (`2.30 m` W)**, a **flush `0.94 m` glass door (`Z = +0.02..+2.10 m`) + `0.41 m` clear transom (`Z = +2.10..+2.51 m`)**, and a slightly narrower **North display window (`2.00 m` W)**, beneath an open steel-truss black fabric awning (`Z = +2.71..+3.20 m`, `0.85 m` projection) carrying **4 East + 2 North round drum soffit lights**.
6. **Missing Segmental-Arched 2-Lite 2nd-Floor Windows, Sub-Sill AC Unit & 3rd-Level Attic Gable Window:** `S05-B` and `S03` establish **2 symmetrical 2-lite white mullioned 2nd-floor East windows (`1.20 m W × 1.62 m H`, `Z = +5.13..+6.75 m`) with curved segmental-arched heads**, a **protruding white wall AC unit (`0.62 × 0.42 × 0.45 m`)** centered beneath the North 2F window sill (`Z = +4.68..+5.10 m`), and **1 small rectangular attic gable window (`0.60 × 0.80 m`, `Z = +7.35..+8.15 m`)** centered below the East peak (`S03`).
7. **Missing `AssetRoot` & Opaque Surface-Pasted Glass Plates:** First-pass lacks `AssetRoot` (failing `fresh_open_check.py`) and pastes opaque teal plates onto a solid shell (`interior_status = none`). Second-pass requires `AssetRoot` at `(0, 0, 0)` and cut ground-floor storefront openings backed by clean floor/wall/ceiling geometry (`Brief 1.6`, `S06`).

### 1.2 Architectural & Business Chronology (`S01–S06, S10`)
- **ca. 1905–1925 *(Original Structure)*:** Constructed as a narrow `20.6 × 38.6 ft` (`6.26 × 11.77 m`) 2-story + attic wood-frame vernacular front-gabled house/shop on Chauncey Hill (`Wabash Township`, classical boxed eave returns at East gable corners, `~6.7 : 12` roof pitch). Later commercialized with a 1-story masonry storefront wrapping `2.35 m` into the North alley and horizontal cream lap siding across the upper stories.
- **2006–Present *(`Henni's Hairshop`)*:** Opened in **2006** at `121 Northwestern Avenue` (`wb_press_2013.html`: four consecutive *Purdue Exponent* Reader's Choice Awards `2009–2012`; `2025` official site: *"20+ Years of Excellence"*, women-owned salon, `S04, S06`). Exterior storefront, black wrap-around corner awning, and backlit `"henni's"` blade sign remain unchanged across `2013`, `2018`, `2022`, `2023`, and `2025` imagery (`S01, S03–S05`).

### 1.3 Site Context & Ownership Boundaries (`S01, S02, S04–S06, S10`)
- **East (`X > 474.22 m`):** Public concrete sidewalk along **Northwestern Avenue** (`way/860910537`), sloping gently `~0.08 m` southward across the `6.26 m` frontage (`S04`). Opposite across Northwestern Ave (`X ≈ 495 m`) stands the historic 3-story red-brick commercial block (`128–136 Northwestern Ave`, `SHAARD 157-333-13193`, `S07`), seen reflected in `S04` and directly through the window in `S06-B`.
- **North (`Y > -303.02 m`):** Narrow **`~1.45 m`-wide paved pedestrian alley** (`grade rising +0.46 m East-to-West`, `S02`) separating Henni's North wall from `117 Northwestern Ave` (*Potbelly Sandwich Works / Nawabi Hyderabad House*, `massing_house_71497489_1dcf09e`, Parcel `79-07-19-286-007.000-026`, red brick over split-face tan CMU with concrete stairs & galvanized pipe railing visible in `S04, S05, S06-A`). Do **not** model `117 Northwestern`'s exterior stair inside Henni's asset.
- **South (`Y < -309.58 m`):** **Zero-lot-line party/abutment boundary** against `123–127 Northwestern Ave` (`massing_house_107141384_64e5863`, Parcel `79-07-19-286-009.000-026`): 1-story gray-brick/white storefront with dark-green mansard awning & sloped tan metal front roof (`Z = +4.67..+6.99 m` over eastern `4.5 m`) backed by a flat black membrane roof with an **`+8.58 m` north brick parapet** (`western 7.3 m`, `S02, S03, S05`).
- **West (`X < 462.38 m`):** Rear half of Parcel `79-07-19-286-008.000-026` (`extending to X = 435.52 m`, grade `+0.95 m` above East sidewalk, `S01–S03, S10`), containing a 1-story rear stair/vestibule lean-to (`~3.2 m` deep) and gravel/asphalt parking space; see Section 2.2 for strict `no_footprint_regression` handling.

---

## 2. Verified Footprint, Cadastral Parcel & Datum Reconciliation (`S01–S03, S09, S10`)

### 2.1 Verified `OSM way/116427257` Structural Footprint (`Campus World Frame`)
Using the repository's documented equirectangular transform (`X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`), the 4 nodes of `way/116427257` define a `74.925 m²` (`806.5 sq ft` per floor) rectangle rotated `~0.7°` counter-clockwise from cardinal axes:

| Corner ID | OSM Node ID | WGS84 `(lat, lon)` | Campus World `(X, Y)` (`m`) | Outgoing Edge & Length (`m` / `ft`) | Compass Bearing | Facade Role |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- |
| **`P0_SW`** | `9573487784` | `(40.4246128, -86.9082481)` | **`(462.3789, -309.4907)`** | `E0 (P0 -> P1)`: **`11.7975 m`** (`38.71 ft`) | `90.43°` *(East)* | **South Zero-Lot-Line Party Wall** |
| **`P1_SE`** | `9573487785` | `(40.4246120, -86.9081090)` | **`(474.1761, -309.5795)`** | `E1 (P1 -> P2)`: **`6.2628 m`** (`20.55 ft`) | `0.39°` *(North)* | **East Northwestern Ave Storefront** |
| **`P2_NE`** | `850437027` | `(40.4246684, -86.9081085)` | **`(474.2185, -303.3169)`** | `E2 (P2 -> P3)`: **`11.7331 m`** (`38.49 ft`) | `271.46°` *(West)* | **North Pedestrian Alley Facade** |
| **`P3_NW`** | `1312604541` | `(40.4246711, -86.9082468)` | **`(462.4892, -303.0171)`** | `E3 (P3 -> P0)`: **`6.4746 m`** (`21.24 ft`) | `180.98°` *(South)* | **West Rear Service/Gable Wall** |

### 2.2 Datum Offset & Strict `no_footprint_regression` Rule (`S01, S02, S03, S10`)
- **Datum Offset Explained:** Comparing `OSM way/116427257` (`centroid = 468.316, -306.351 m`) with `NAD83(HARN) EPSG:2968` 3DEP LiDAR & 3-inch IGIO orthophotos (`roof centroid = 469.185, -306.182 m`, `S01, S02`) reveals a rigid horizontal registration offset of **`(ΔX = +0.869 m East, ΔY = +0.169 m North)`** caused by aerial-imagery tracing offset in OSM plus the repository's local projection approximation. Crucially, the physical 2-story gable dimensions agree to **`< 0.15 m`** (`11.77 m × 6.37 m` OSM walls + `~0.25–0.30 m` gable/eave overhangs = `~12.3–12.5 m × 6.80 m` roof envelope in `S01–S03`, matching Indiana Statewide Footprint `OID 407796` West step `V12–V13` at `X = 462.75..462.83 m`).
- **Modeling Constraint (`no_footprint_regression`):** Keep the 2-story structural wall base **strictly on `P0_SW..P3_NW` (`way/116427257`)** in campus world coordinates! Do **not** translate the building `+0.87 m` East (which would break alignment with neighboring OSM campus assets `House_107141384` and `House_71497489`), and do **not** extrude the `~3.2 m` West rear 1-story lean-to (`seen in S01–S03 outside way/116427257`) beyond `X ≈ 462.20 m`, because `manifest.json` bounds are `X ∈ [462.272, 474.831] m, Y ∈ [-310.076, -302.957] m` (`source_bounds_world_m: X ∈ [462.379, 474.256]`). Instead, model the verified West rear ground-floor window & recessed/flush rear exit door cleanly on `E3` (`P3_NW -> P0_SW`) with compact trim/stoop inside the verified footprint envelope, and note the `0.87 m` datum offset and unmodeled parcel-rear lean-to in `TODO_handoff.md`.

---

## 3. Elevation Data, Roof Geometry & Rooftop Fixture Schedule (`S01–S05`)

### 3.1 2018 USGS / Indiana 3DEP QL2 LiDAR Datum & Plane Fits (`S02`)
- **Dataset:** Indiana Statewide / USGS 3DEP QL2 COPC tile `in2018_30001885_12.copc.laz` (`2018-04-20`, `EPSG:2968` NAD83(HARN) Indiana West `ftUS` + `NAVD88` Geoid12B `ftUS`; `41,860` cropped points within `61 m`, `S02`).
- **Reference Ground Datum `Z0`:** **`184.654 m` NAVD88 (`605.82 ftUS`, `n = 121` Class-2 returns on East Northwestern Ave sidewalk `X ∈ [474.3, 482.0] m`)**. Natural grade rises westward up Chauncey Hill: North alley median `185.115 m` (`+0.46 m`), West rear lot median `185.607 m` (`+0.95 m`).
- **Mandatory `sp_render.py` Floor/Ground Rule:** Every mesh vertex in `Asset_massing_henni_s_hair_shop_57f732b` **must satisfy `Z >= 0.00 m`** so `SP_Ground` sits flush at `Z = 0.00 m` without dropping onto below-grade geometry.

### Table 3.1 — Measured & Photogrammetrically Calibrated Vertical Levels (`Above Z0 = 0.00 m`)
| Architectural Horizon | `Z` (`m`) | Method & Supporting Evidence | Uncertainty |
| :--- | :---: | :--- | :---: |
| **East Sidewalk Reference Grade (`Z0`)** | **`0.00 m`** | **Measured** (`S02` Class-2 median `184.654 m` NAVD88; slight `~0.06 m` N-to-S sidewalk fall in `S04`). | `±0.03 m` |
| **Storefront Rowlock Brick Sill Bottom / Top** | **`+0.36 / +0.48 m`** | **Calibrated** (`5.5–6.5` brick courses `× 0.0677 m` + `0.11 m` tilted dark-charcoal rowlock brick sill, `S04`). | `±0.03 m` |
| **Entrance Door Transom Bar / Storefront Head** | **`+2.10 / +2.51 m`** | **Calibrated** (`6'-10"` = `2.08 m` aluminum door leaf + `0.41 m` transom = `30` brick courses above sill, `S04`). | `±0.03 m` |
| **Black Awning Valance Bottom / Top / Wall Flashing** | **`+2.71 / +3.02 / +3.20 m`** | **Measured + Calibrated** (`S02` LiDAR `Z_med = +2.97 m` East / `+3.03 m` North; `3` brick courses above `2.51 m` head, `S04, S05`). | `±0.04 m` |
| **1F Cream-Brick Header Cap / 2F Lap-Siding Base** | **`+3.88 m`** *(flashing `+3.92`)* | **Calibrated** (`10` brick courses = `0.68 m` visible above `+3.20 m` awning flashing, `S05-B`). | `±0.05 m` |
| **Projecting `"henni's"` Blade Sign Bottom / Top** | **`+4.18 / +4.96 m`** | **Calibrated** (`2.5` siding courses `× 0.125 m` above `+3.88 m` brick cap; `0.78 m` H cabinet, `S05-B`). | `±0.06 m` |
| **North-East 2F Sub-Sill Wall AC Unit Bottom / Top** | **`+4.68 / +5.10 m`** | **Calibrated** (`0.42 m` H unit tucked directly beneath `+5.13 m` North 2F window sill, `S05-B`). | `±0.05 m` |
| **2nd-Floor Window Sill / Springline / Arch Crown** | **`+5.13 / +6.52 / +6.75 m`** | **Calibrated** (`10` lap-siding courses above `+3.88 m` cap; `1.62 m` total height w/ `0.23 m` arch rise, `S05-B`). | `±0.07 m` |
| **Outer Boxed Eave / Gutter (`±3.40 m` from Ridge)** | **`+7.42 m`** *(N `7.40`, S `7.43`)* | **Measured** (`S02` IRLS LiDAR plane fits: North `n = 95`, `RMSE = 0.070 m`; South `n = 88`, `RMSE = 0.041 m`). | `±0.05 m` |
| **Structural Wall-Plane Eave (`±3.185 m` from Ridge)** | **`+7.54 m`** *(N `7.52`, S `7.55`)* | **Measured** (`S02` plane evaluation at wall lines `P0–P1` and `P2–P3`). | `±0.05 m` |
| **3rd-Level Attic Gable Window Sill / Head** | **`+7.35 / +8.15 m`** | **Estimated (Calibrated)** from `2013` 3-inch slight-east oblique (`S03`) centered below `+9.22 m` peak. | `±0.12 m` |
| **Main Symmetrical Gable Shingle Ridge (`29.2°` / `6.7:12`)** | **`+9.22 m`** *(plane `+9.32`)* | **Measured** (`S02` LiDAR shingle crest `9.20–9.23 m` across full `11.8 m` E–W length, `0.0%` E–W tilt). | `±0.04 m` |

### 3.2 Roof Overhangs & Rooftop Fixture Schedule (`OSM Campus Frame`, `S01–S03, S05`)
- **Main Gable Roof Geometry:** Single symmetrical East–West ridge running from `(462.18, -306.25, +9.22)` (`0.25 m` West rake overhang past `E3`) to `(474.45, -306.45, +9.22)` (`0.25 m` East rake overhang past `E1`), sloping **`29.2°`** (`6.7 : 12`) down to boxed eaves overhanging **`0.215 m`** North & South (`Z_eave = +7.42 m`), with **`0.38 m` horizontal classical cornice/eave returns** at both East corners (`P1_SE`, `P2_NE`, `S05-B`). Half-round/K-style white aluminum gutters run along North & South eaves.
- **Skylights & Roof Vents (`Measured on 2013 & 2023 3-inch Orthophotos S01, S03`, mapped into `OSM` frame by subtracting `ΔX = +0.87 m`):**
  1. **North-Slope Rectangular Skylight:** Centered at **`(X = 465.00, Y = -304.65)`** (`2.55 m` East of `E3`, mid-slope `Z ≈ +8.36 m`), size **`0.60 m E–W × 1.15 m N–S × 0.12 m` curb height**, dark bronze/black frame with dark-tinted glass (`S03`).
  2. **South-Slope Rectangular Skylight:** Centered at **`(X = 464.55, Y = -307.85)`** (`2.15 m` East of `E3`, mid-slope `Z ≈ +8.36 m`), size **`0.65 m E–W × 1.05 m N–S × 0.12 m` curb height**, aluminum/bronze frame with bright reflective glass (`S01, S03`).
  3. **Plumbing / Flue Vent Stacks (`3` pipes near ridge, `S03`):**
     - `VP1` (North of ridge): `(X = 467.20, Y = -305.95)`, `0.08 m` dia × `0.35 m` H white PVC vent pipe (`top Z ≈ +9.42 m`).
     - `VP2` (South of ridge, west): `(X = 466.30, Y = -307.00)`, `0.10 m` dia × `0.35 m` H galvanized/white vent pipe.
     - `VP3` (South of ridge, east): `(X = 467.30, Y = -307.05)`, `0.22 m` dia × `0.40 m` H round galvanized B-vent cap.
  4. **Static Attic Box Vents (`6` low-profile dark brown/charcoal `0.34 × 0.34 × 0.10 m` turtle vents, `S03`):**
     - **4 along North lower slope** (`~0.65 m` South of North eave, `Y ≈ -303.85 m`, `Z ≈ +7.85 m`) at `X ≈ 463.6, 466.9, 469.6, 471.0 m`.
     - **2 along South lower slope** (`~0.65 m` North of South eave, `Y ≈ -308.85 m`, `Z ≈ +7.85 m`) at `X ≈ 469.3, 471.9 m`.

---

## 4. Per-Face & Per-Floor Opening Schedules (`S01, S03–S06`)

### 4.1 East Facade — Northwestern Avenue Storefront & Front Gable (`Edge E1: P1_SE -> P2_NE`, `L = 6.263 m`)
*Coordinate `s ∈ [0.000, 6.263] m` measured **South-to-North** from `P1_SE (474.176, -309.580)` to `P2_NE (474.219, -303.317)`, outward normal `(+1.000, -0.007)` East.*

| Floor | Bay / Feature ID | `s` Span (`m`) | Width × Height (`m`) | `Z` Span (`m`) | Geometry, Mullions, Reveals & Signage (`S03–S06`) |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **1F** | `Pier E1_S` | `0.00 .. 0.42` | `0.42 × 3.88` | `0.00 .. 3.88` | Warm cream/buff running-bond brick pier (`2` bricks wide). |
| **1F** | **`Win E1_1`** *(South Display)* | **`0.42 .. 2.72`** | **`2.30 × 2.05`** | **`0.46 .. 2.51`** | Single clear plate-glass lite (`recessed 0.06 m`) in `0.055 m` matte black-bronze aluminum frame; protruding dark-charcoal rowlock brick sill (`Z = 0.35..0.46 m`, `+0.05 m` proj.); interior lower black vinyl band (`Z = 0.52..0.74 m`) reading **`cut • color • perm • eyebrow`** in white (`S04`). |
| **1F** | **`Door E1_2`** *(Flush Entry + Transom)* | **`2.78 .. 3.72`** | **`0.94 × 2.49`** *(total)* | **`0.02 .. 2.51`** | **Coplanar / flush** (`NOT recessed`) with `Win E1_1` & `E1_3`, separated by `0.06 m` shared black vertical mullions (`s = 2.72..2.78`, `3.72..3.78`):<br>• **Door leaf (`Z = 0.02..2.10 m`):** `0.94 × 2.08 m` black narrow-stile aluminum glass door, hinged South, stainless push/pull bar (`Z = 1.00 m`), white vinyl door text (`121 / henni's hairshop / Walk-ins Welcome / Tel: 743-3121 / Open 7 days a week / hours`) + card decals.<br>• **Clear Transom (`Z = 2.10..2.51 m`):** `0.94 × 0.41 m` fixed clear glass above `0.055 m` transom bar (`S04`). |
| **1F** | **`Win E1_3`** *(North Display)* | **`3.78 .. 5.78`** | **`2.00 × 2.02`** | **`0.49 .. 2.51`** | Single clear plate-glass lite (`0.30 m` narrower than `Win E1_1`!), dark-charcoal rowlock brick sill (`Z = 0.38..0.49 m`); hanging oval red/blue neon **`OPEN`** sign at `Z ≈ 1.45 m`; interior lower black vinyl band (`Z = 0.55..0.77 m`) reading **`straightening • conditioning • up-do`** (`S04, S05`). |
| **1F** | `Pier E1_N` | `5.78 .. 6.263` | `0.483 × 3.88` | `0.00 .. 3.88` | NE cream-brick corner pier carrying vertical white/red Paul Mitchell **`the color`** vinyl banner (`0.36 × 1.85 m`, `Z = 0.55..2.40 m`, `S04, S05`). |
| **1F/2F** | **`Awning E1`** | `-0.04 .. 6.30` *(+ `0.78 m` N wrap)* | `6.34` W × `0.85` proj. | **`2.71 .. 3.20`** | Sloped matte-black fabric skin + `0.31 m` vertical valance (`Z = 2.71..3.02 m`) reading **`121 Northwestern   henni's hairshop   743-3121   www.hennishairshop.com`** over welded cream-painted steel open-truss brackets & **4 round white/gray drum soffit lights** (`0.24 m` dia × `0.12 m` drop at `s ≈ 1.0, 2.5, 4.0, 5.4 m`, `S04, S05`). |
| **2F** | **`Sign E1_Blade`** | **`2.63 .. 2.81`** | `0.18` T × **`1.30` proj.** × `0.78` H | **`4.18 .. 4.96`** | Double-sided backlit sign (`+0.22 m` steel tube bracket to `+1.52 m` East): matte charcoal-black `0.04 m` cabinet bezel, white acrylic faces, bold black **`henni's`**, crimson-red (`#C82C2C`) underline bar, small **`hairshop`** at lower right, black J-conduit to mortar joint (`S01, S03, S05`). |
| **2F** | **`Win E2_S`** *(South 2F Window)* | **`1.05 .. 2.25`** | **`1.20 × 1.62`** | **`5.13 .. 6.75`** | White-framed **2-lite vertical mullioned window** (`central 0.06 m white mullion`, `0.07 m` outer trim, recessed glass `0.08 m`) with **curved segmental-arched head** (`springline Z = 6.52 m, crown Z = 6.75 m`) and projecting white sill (`S03, S05-B`). |
| **2F** | **`Win E2_N`** *(North 2F Window + AC)* | **`4.01 .. 5.21`** | **`1.20 × 1.62`** | **`5.13 .. 6.75`** | Matching white-framed **2-lite segmental-arched window**, plus **protruding white metal AC unit** (`0.62 m W × 0.42 m H × 0.45 m` East proj.) centered directly below sill at **`s = 4.30..4.92 m, Z = +4.68..+5.10 m`** (`S03, S05-B`). |
| **3F** | **`Win E3_Attic`** *(Attic Peak Window)* | **`2.83 .. 3.43`** | **`0.60 × 0.80`** *(est.)* | **`7.35 .. 8.15`** | Centered small white-trimmed rectangular attic sash/vent window in upper gable triangle (`directly resolved in 2013 3-in aerial S03`). |

### 4.2 North Facade — Pedestrian Alleyway (`Edge E2: P2_NE -> P3_NW`, `L = 11.733 m`)
*Coordinate `w ∈ [0.000, 11.733] m` measured **East-to-West** from `P2_NE (474.219, -303.317)` to `P3_NW (462.489, -303.017)`, outward normal `(+0.026, +1.000)` North.*

| Floor | Bay / Feature ID | `w` Span (`m`) | Width × Height (`m`) | `Z` Span (`m`) | Geometry, Cladding & Verification (`S02–S06`) |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **1F** | `Pier N1_E` | `0.00 .. 0.48` | `0.48 × 3.88` | `0.00 .. 3.88` | Cream-brick corner return pier w/ vertical white/amber **`the color`** banner (`0.34 × 1.85 m`, `S05-C`). |
| **1F** | **`Win N1_1`** *(North Return Display)* | **`0.48 .. 2.02`** | **`1.54 × 1.99`** | **`0.52 .. 2.51`** | Single clear plate-glass return display window in black-bronze aluminum frame (`recessed 0.06 m`) over dark-charcoal rowlock brick sill (`Z = 0.41..0.52 m`, `S05-C, S06-A`). |
| **1F** | `Pier N1_ReturnEnd` | `2.02 .. 2.35` | `0.33 × 3.88` | `0.00 .. 3.88` | Cream-brick pier + protruding header cap at `Z = +3.88 m`, terminating the brick storefront wrap (`S05-C`). |
| **1F** | **`Awning N1_Return`** | **`-0.85 .. 2.35`** | `3.20` L × **`0.78` N proj.** | **`2.71 .. 3.20`** | Short North corner return of the black awning (`verified by S02 LiDAR n=8 & S03/S05`), valance text **`www.hennishairshop.com`**, open cream steel truss soffit with **2 round drum soffit lights** (`w ≈ 0.65, 1.75 m`, `S05-C`). **No awning west of `w = 2.35 m`!** |
| **1F** | `Wall N1_WestRun` | `2.35 .. 11.733` | `9.38 × 3.88` | `0.00 .. 3.88` | **0 openings** (`verified externally in S05-C & internally in S06-C`): flush painted warm buff/ochre-tan masonry (`#B59C7E`). |
| **2F** | **`Win N2_1`** *(North 2F Sash)* | **`0.95 .. 1.95`** | **`1.00 × 1.45`** | **`5.20 .. 6.65`** | Single white-framed 2-lite double-hung/slider window w/ projecting white sill (`S05-C`), followed at `w = 2.40 m` by a `0.06 m` vertical siding butt-trim strip. |
| **2F** | `Wall N2_WestRun` | `2.40 .. 11.733` | `9.33 × 3.64` | `3.88 .. 7.52` | **0 openings** (`100% continuous unbroken cream horizontal lap siding courses visible to NW corner in S05-C`, capped by `0.215 m` white boxed eave & gutter at `Z = +7.40 m`). |

### 4.3 South Facade — Zero-Lot-Line Party Wall (`Edge E0: P0_SW -> P1_SE`, `L = 11.798 m`)
- **Ground Floor (`Z = 0.00 .. +3.88 m`) & Upper Wall (`Z = +3.88 .. +7.55 m`):** **`0` windows, `0` doors, `0` awnings** (`verified by zero-lot-line abutment with 123–127 Northwestern Ave in S01–S03, S05, and interior photo S06-C`). Model lower `Z = 0.00..+3.88 m` in plain buff/tan masonry (`matching N1_WestRun`) and upper `Z = +3.88..+7.55 m` in continuous cream horizontal lap siding (`0.125 m` courses, visible on the exposed SE triangular wedge above `123 Northwestern`'s `+4.7..+7.0 m` front shed roof in `S05-A`), capped by the `+7.43 m` white boxed eave & SE classical gable return.

### 4.4 West Facade — Rear Service & Gable Wall (`Edge E3: P3_NW -> P0_SW`, `L = 6.475 m`)
*Coordinate `r ∈ [0.000, 6.475] m` measured **North-to-South** from `P3_NW (462.489, -303.017)` to `P0_SW (462.379, -309.491)`.*
- **Ground Floor (`Z = 0.00 .. +3.88 m`, buff/tan painted masonry):**
  - **`Door W1_NW` (`r ≈ 0.85 .. 1.80 m`, `0.95 m W × 2.10 m H`, `Z ≈ +0.95 .. +3.05 m` above `Z0`, matching `+0.95 m` West rear grade with compact `0.15 m` sill/threshold inside `bounds_world_m`):** Painted gray/white rear service exit door aligned with the NW interior rear corridor (`S06-C`) and NW rear stair/vestibule (`S03`; `G01` exact door panel style estimated).
  - **`Win W1_SC` (`r ≈ 3.60 .. 4.45 m`, `0.85 m W × 1.20 m H`, `Z ≈ +1.25 .. +2.45 m`):** **Directly verified from inside in `S06-C` (`wb_front2.gif`)** — sunlit clear rectangular rear window with white frame just south of the rear hallway!
- **Second Floor & Gable Peak (`Z = +3.88 .. +9.22 m`, cream horizontal lap siding + `0.25 m` West rake overhang):**
  - **`Win W2_1, W2_2` *(Estimated `G01`)*:** Two modest white-framed rectangular 2-lite double-hung windows (`0.95 m W × 1.35 m H`, `Z = +5.20..+6.55 m` at `r ≈ 1.65 m` and `r ≈ 4.80 m`) consistent with early-20th-century vernacular rear gable fenestration (`rear elevation lacks public street view; label tagged estimated`).

---

## 5. Defining Architectural Profiles & 3D Depth Requirements (`S03–S06`)

1. **Coplanar Storefront & Rowlock Sills:** Cut real openings into the `0.24 m`-thick cream-brick storefront wall; recess glass `0.07 m` inside `0.055 × 0.10 m` matte black-bronze aluminum mullions (`flush door + transom`, **never** recess the door bay alone); project tilted (`15°`) dark-charcoal rowlock brick sills `+0.05 m` outward with `0.03 m` mortar joints.
2. **Open-Truss Awning & 6 Drum Soffit Lights:** Do **not** model the awning as a solid thick box! Model a sloped (`10°`) black fabric canopy (`0.03 m` shell + `0.31 m` vertical valance) supported underneath by visible `0.04 × 0.04 m` cream-painted steel right-triangle truss frames (`5` trusses on East, `2` on North return) and **6 cylindrical/stepped drum soffit luminaires** (`4` East + `2` North, `0.24 m` dia × `0.12 m` H).
3. **Protruding Brick Cap & Lap-Siding Course Scale:** Project a `1`-course (`0.068 m` H × `0.035 m` D) cream-brick header ledge at `Z = +3.88 m` across `E1` and `w = 0..2.35 m` of `E2`. Model real beveled horizontal lap siding (`0.125 m` / `5 in` course height, `0.015 m` overlap shadow step — **not** the coarse `0.34 m` wide spacing of first-pass, which was `2.7×` too tall!).
4. **Classical Boxed Eave Returns & Segmental Window Arches:** Include `0.215 m` North/South boxed eave soffits, `0.25 m` East/West gable rake overhangs, and **`0.38 m` horizontal classical cornice returns** at `P1_SE` and `P2_NE` (`Z = +7.35..+7.52 m`, `S05-B`). Curve the upper heads of `Win E2_S` and `Win E2_N` cleanly (`0.23 m` segmental rise over `1.20 m` width) and model the `0.62 × 0.42 × 0.45 m` louvered white AC box beneath `Win E2_N`.

---

## 6. Multi-View Facade Material & Color Calibration (`S01, S03–S06`)

*Photographic sRGB hex values below are calibrated daylight visual estimates (`never physical spectrophotometer measurements`), reconciled across neutral overcast daylight (`S04`), cool sky shadow (`S05`), interior daylight (`S06`), and sunlit nadir orthophotos (`S01, S03`):*

| Material Element | Observed Appearance Across Lighting Conditions | Recommended Procedural Base Color (sRGB) & Roughness | Supporting Sources |
| :--- | :--- | :--- | :---: |
| **1F Storefront Running-Bond Brick** | Warm cream / light buff painted brick in neutral `S04` & `S06-A`; shifts cool bluish-gray only in deep shade (`S05`) | `#CFC7B6` (`R 0.81, G 0.78, B 0.71`), mortar `#B8B0A0`, `roughness = 0.78` | `S04, S05, S06-A` |
| **Storefront Rowlock Brick Sills** | Painted matte dark charcoal-slate rowlock brick (`distinct from black aluminum frame`) | `#2D3034` (`R 0.18, G 0.19, B 0.20`), `roughness = 0.72` | `S04, S05-C` |
| **1F Side/Rear Alley Masonry** | Smooth/painted warm buff-tan ochre masonry (`west of w = 2.35 m` on `E2`, plus `E0, E3`) | `#B9A184` (`R 0.73, G 0.63, B 0.52`), `roughness = 0.85` | `S05-C` |
| **2F/3F Horizontal Beveled Lap Siding** | Warm cream / soft ivory-beige (`5 in` = `0.125 m` courses), slightly warmer/lighter than brick | `#DDD4C1` (`R 0.87, G 0.83, B 0.76`), corner/eave trim `#ECE7DC`, `roughness = 0.62` | `S03, S05` |
| **Storefront Extruded Aluminum Frames** | Matte black / very dark bronze anodized aluminum (`frames, door stiles, window bands`) | `#1C1E21` (`R 0.11, G 0.12, B 0.13`), `metallic = 0.35`, `roughness = 0.42` | `S04, S05` |
| **Awning Fabric & Open Truss Frame** | Matte jet-black woven acrylic/vinyl skin w/ crisp white text; underside steel frame painted cream `#D6CCB8` | Fabric `#18191B` (`roughness = 0.82`); Truss `#D6CCB8` (`roughness = 0.55`) | `S04, S05` |
| **Upper Window Frames & AC Casing** | Clean white vinyl/painted wood window frames (`#F0EFEA`); off-white painted sheet-metal AC box (`#E3E2DC`) | `#F0EFEA` (`roughness = 0.45`) / AC `#E3E2DC` (`roughness = 0.50`) | `S05-B` |
| **Gable Architectural Asphalt Shingles** | Weathered medium warm gray-brown dimensional shingles w/ subtle granule variation | `#625E57` (`R 0.38, G 0.37, B 0.34`), `roughness = 0.88` | `S01, S03` |
| **Blade Sign Cabinet, Face & Crimson Bar** | Matte charcoal cabinet `#23262A`, translucent milk-white face `#EAECEF`, black text, brand crimson `#C82C2C` | Face `#EAECEF` (`roughness = 0.32`), Crimson `#C82C2C` (`S05-B, S06-D`) | `S05-B, S06-D` |
| **Storefront & Upper Clear Glazing** | Clear low-iron architectural glass (`transmission ~0.78, IOR 1.50, low roughness 0.05`) showing subtle salon interior | Clear principled glass (`#DCE6E8` tint, `roughness = 0.05`) | `S04, S05, S06` |

---

## 7. Exterior-Only Interior Evidence & Through-Glazing Rules (`Brief 1.6`, `S04, S06`)

- **Current Baseline Interior Status:** `none` (single solid/hollow outer shell mesh with opaque teal surface plates; `0` interior slabs, walls, or furniture).
- **Available Real Interior Evidence (`Noted Only per Brief 1.6 — Out of Scope for Full Interior Build`):** Official website photos (`S06-A` `croppedlounge.jpg`, `S06-B` `croppedlargeshelf.jpg`, `S06-C` archived `2011` `front2.gif`, plus `7` archived product/shelf close-ups in `cache/.../refs/wb_*`) document the complete ground-floor salon: honey-oak wood laminate flooring, off-white drywall walls & soffit bulkheads, acoustic ceiling (`Z ≈ 3.15 m`) with linear lighting & pendant cone lamps (`visible through glass in S04`), black leather waiting chairs + potted snake plant at the NE corner (`S06-A`), dark retail bottle shelving (`S06-B`), and two rows of `3` black styling stations leading back to shampoo bowls and a sunlit West rear window (`S06-C`). No 2nd-floor apartment interior photos exist publicly.
- **Required Minimum Glazing-Support Geometry (`Exterior Work under Brief 1.6`):** To ensure `sp_render.py` eye-level and oblique renders show realistic glass transmission/reflection with zero voids, black boxes, or slab-clipping:
  1. Place `1F` honey-oak floor slab at `Z = +0.02..+0.06 m`, `1F` off-white ceiling at `Z = +3.15 m`, and `2F` floor slab at **`Z = +3.85 m`** (cleanly hidden behind the `+3.20..+3.88 m` upper brick spandrel).
  2. Enclose the `1F` storefront room with off-white interior backing walls (`at least X = 466..474.2 m`) and simple low-poly silhouettes visible right behind the glass (`black lower window vinyl bands, hanging red/blue "OPEN" neon oval in Win E1_3, 2 pendant cone shades, NE corner plant/chairs, and dark retail shelf backing`), plus dark room backing/curtains `0.6–1.2 m` behind the `2F` and `3F` windows (`interior_status = placeholder`).

---

## 8. Explicit Gap & Conflict Register (`G01–G03`)

| Gap ID | Affected Face / Feature | Why Unresolved & Sources Tried | Resolution Strategy & Impact on Model |
| :---: | :--- | :--- | :--- |
| **`G01`** | **West Rear Gable Elevation (`E3`) — Upper 2F Windows & Unmodeled Parcel-Rear 1-Story Lean-To** | Rear service yard (`X < 462.4 m`) is landlocked inside private Chauncey block parcels with no public street-view corridor (`checked IGIO 2005–2023 orthos, 3DEP LiDAR, Wikimedia, e-Archives, official site & Wayback`). `S06-C` verifies `1` sunlit `1F` south-central rear window (`Win W1_SC`) & NW exit corridor; `S01–S03` verify the `~3.2 m` 1-story NW stair/vestibule outside `way/116427257`. | Keep structural footprint strictly on `way/116427257` (`no_footprint_regression`); model verified `Win W1_SC`, compact NW exit door `Door W1_NW`, and `2` plausible estimated `2F` sash windows (`tagged estimated`). Low visual impact (`rear gable only`). |
| **`G02`** | **Exact Construction Year & Assessor Property Card** | Tippecanoe County's interactive Beacon CAMA portal gates detailed building-sketch cards behind interactive web sessions; public `gisdata.in.gov` Parcel `79-07-19-286-008.000-026` (`S10`) supplies cadastral polygon & DLGF Class `429` without `year_built`, and `IDNR_Historic_Structures` (`SHAARD`) leaves this altered storefront unrated. | Zero geometric impact: physical dimensions, roof pitch (`29.2°`), ridge (`+9.22 m`), eaves (`+7.42 m`), and openings are directly measured/constrained by `S01–S06`. |
| **`G03`** | **Exact Mullion Subdivision of Centered 3F East Attic Peak Window (`Win E3_Attic`)** | `S05` crops just below the gable apex (`Z ≈ +7.5 m`), while `S03` (`2013` 3-inch slight-east oblique aerial) resolves the centered rectangular attic opening (`~0.60 × 0.80 m`) and white trim frame at `0.076 m/px` without resolving internal muntins. | Model `Win E3_Attic` (`0.60 × 0.80 m` at `Z = +7.35..+8.15 m`) as a clean white-framed 1-over-1 / louvered attic sash (`tagged estimated`). Minimal score impact (`< 0.5 m²` attic detail). |
