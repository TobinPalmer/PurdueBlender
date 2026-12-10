# Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`) — Second-Pass Research Dossier

- **Manifest ID:** `winifred_parker_hall` (`kind = detailed`, LOCAL coordinates around `placement_origin_xy_m = [-544.25, 42.42499923706055]`)
- **Scene / Collection / Root:** `Building_winifred_parker_hall` / `Asset_winifred_parker_hall` / `AssetRoot_winifred_parker_hall` at `(0.0, 0.0, 0.0)`
- **Official Identity:** Winifred Parker Residence Hall (`PKRW`, formerly Third Street Suites / Griffin Residence Hall South `GRFS`), 1196 W. Third Street, West Lafayette, IN 47907
- **Architects / Opened:** Sasaki Associates (Design Architect) & Scholer Corporation (Architect of Record); Built 2012–2014, Occupied July 2014, Renamed Winifred Parker Hall 2020.
- **Purdue GIS FID:** `879` (`BLDG_ABBR = PKRW`, `BUILDING_1 = 1674`)
- **Primary Source Archive:** `audit/winifred_parker_hall/second_pass/sources/source_index.json` (**25 SHA-256-indexed primary files**)

## 1. Ground-Truth Footprint, Neighbor Clearance & Exact LiDAR Heights

### Exact GIS FID 879 Footprint (`pkrw_footprint_local.json`)
- **66-vertex CCW E-shaped / comb-shaped polygon** (`1,842.6 m²`):
  - **LOCAL bounds:** `X ∈ [-45.299, +6.191]` (`51.49 m`), `Y ∈ [-32.061, +47.171]` (`79.23 m`)
  - **WORLD bounds:** `X ∈ [-589.549, -538.059]`, `Y ∈ [10.364, 89.596]`
- **Neighbor Clearance (Critical Fix over Legacy R5):**
  - Legacy R5 placed `Parker_Quad_Lawn` east to `W_X = -492.0`, colliding straight through `frieda_parker_hall` (`W_X_min = -535.45`, `L_X_min = +8.80`) and `black_cultural_center`.
  - Our second-pass site envelope stays strictly within `L_X ∈ [-53.5, +8.30]` (`W_X ∈ [-597.75, -535.95]`, `>= 0.50 m` clear of Frieda Parker Hall, `>= 6.7 m` clear of Krach Leadership Center) and `L_Y ∈ [-40.0, +53.0]` (`>= 6.5 m` clear of Wiley Dining Court, `>= 25 m` clear of Windsor & Honors North) — **`0` manifest neighbor collisions!**

### Surveyed 2018 5-ft Indiana 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`, `12,395` roof pixels!)
Reconciles the R5 height ambiguity (`GIS F02..R` are measured in feet relative to Basement `B = -16.0 ft`, giving `(74.1 - 16.0) * 0.3048 = 17.71 m` roof deck — matching 2018 LiDAR `p50 = 17.88 m` within 17 cm and correcting legacy R5's `+2.2 m` height inflation!):
- **Floor 1 (Ground Retail / Starbucks / Market / Lobby):** `Z = 0.00 → 4.66 m` (`15.3 ft`)
- **Floor 2 (Residential Suites & Study Lounges):** `Z = 4.66 → 7.92 m` (`10.7 ft`)
- **Floor 3 (Residential Suites & Corner Glass Lounge):** `Z = 7.92 → 11.19 m` (`10.7 ft`)
- **Floor 4 (Residential Suites):** `Z = 11.19 → 14.45 m` (`10.7 ft`)
- **Floor 5 (Residential Suites):** `Z = 14.45 → 17.88 m` (`p50 = 17.88 m` flat light-gray TPO roof deck)
- **Limestone / Metal Parapet Coping:** `Z = 18.40 m` (`p95 = 18.38 m`, `p98 = 18.40 m`)
- **Two Rooftop Mechanical Penthouses (Middle Wing & North Wing):** `Z = 20.45 m` (North) & `21.15 m` (Middle/East elevator overrun; LiDAR `p98 = 20.42 m`, `max = 21.32 m`).

## 2. Verified Architectural & Programmatic Fidelity (`sv_01..07`, `purdue_vpsl_2021_hero.jpg`, `indiana_ortho_6in`)
- **Exterior Palette:** Multi-toned warm Purdue red-brown running-bond brick, continuous pale Indiana limestone horizontal stringcourse belt at `Z = 4.25..4.65 m`, matching pale limestone parapet coping (`18.00..18.40 m`), tall vertical silver-aluminum punched windows w/ white sills across Floors 2–5, **iconic 5-story pale-silver/limestone-framed chamfered SE glass curtain-wall corner tower (`sv_01`, `sv_03`)**, **4-story West glass lounge slot above cantilevered silver entry canopy (`sv_02`)**, dark-bronze ground-floor retail storefront across **Starbucks** (SW w/ green Siren emblem & outdoor orange/silver bistro patio), **Main Lobby Entry**, and **Third Street Market** (SE), plus brick/limestone `"WINIFRED PARKER HALL"` Third St. monument sign (`sv_03`), charcoal-paver promenade, hoop bike racks, Purdue black cast-iron streetlamps, and branching pure-leaf campus trees.
- **5-Floor Interior Program (100% Connected, Populated, Zero Raw Exterior Brick Indoors):**
  - **Level 1:** Full **Starbucks Café** (SW corner: walnut espresso bar, menu boards, Siren emblem, pastry display case, banquettes & bistro tables), **Third Street Market** (SE corner below glass tower: grab-and-go refrigerated coolers, checkout counter, grocery shelving aisles, Purdue snacks), **Main Lobby & Executive-in-Residence Commons** (central walnut reception desk, parcel lockers, brass Purdue seal, lounge seating, grand staircase + elevator core), **East Courtyard Multi-Purpose Learning Studio**, **Community Kitchen**, **4-wall Subway-Tiled 1F ADA Restroom**, and **North-Wing Fitness/Study Hub**.
  - **Level 2 & Level 3 (Full Representative Residential Floors + Uncropped Cutaways):** Double-loaded residential corridors connecting ALL 3 West wings + East Spine, **SE Chamfered 5-Story Corner Glass Study Lounge** (L2 & L3), **SW West-Slot Glass Lounge**, **Floor Community Kitchenettes**, and **complete semi-suite & 4-person student residential suites** (twin oak beds w/ headboards & Purdue gold/navy bedding, study desks w/ glowing laptops & brass lamps, wardrobes, shared suite living rooms w/ sofas/TVs, and private suite baths!).
  - **Levels 4 & 5:** Populated upper residential floor plates + glazing-visible suites & SE glass-tower lounges cleanly sealing all 5 stories up to the `17.88 m` flat TPO roof!
