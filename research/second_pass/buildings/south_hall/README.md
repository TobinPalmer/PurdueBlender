# Rank 191: South Hall (`south_hall`) — Second-Pass Research Dossier

## 1. Building Identity & Authoritative Metadata
- **Official Name:** South Hall (planned as *Hillenbrand Residence Hall South*)
- **Purdue Building Code / GIS Record:** `BLDG_ABBR = SH`, Building `2209`, Purdue GIS Layer 0 `FID 528`, `Building_F = 4000-WHFS-2209`
- **Street Address:** 201 North MacArthur Drive, West Lafayette, IN 47906
- **Architect / General Contractor:** MSKTD & Associates / F.A. Wilhelm Construction
- **Opened / Scale:** August 2026 | **$149M** | **8 stories** (`NUM_LEVELS = 8`) | **~252,500 gross sq ft** | **~896 student beds**
- **Academic & Residential Mission:** Primary residential and academic hub for **The Data Mine** learning community and partner learning communities, directly connected via a 1-story glazed North Dining Link to **Hillenbrand Hall** and the expanded 800-seat **Hillenbrand Dining Court**.
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `south_hall`
  - `kind`: `detailed` (LOCAL coordinates around `(0, 0, 0)`)
  - `file`: `buildings/south_hall.blend`
  - `scene`: `Building_south_hall`
  - `collection`: `Asset_south_hall`
  - `root`: `AssetRoot_south_hall` at `(0.0, 0.0, 0.0)`
  - `placement_origin_xy_m`: `[-1091.6500244140625, -131.2249984741211]`
  - `local_bounds_m` baseline envelope: `X = [-73.5531, 51.3688]`, `Y = [-54.1268, 23.6303]`, `Z = [-0.03, 26.30]`

## 2. Exact GIS FID 528 Footprint & Vertical Elevations
Authoritative Purdue GIS Layer 0 (`FID 528`, `purdue_gis_south_hall_fid528.geojson`) records exact floor elevations in feet NAVD88 (USGS 3DEP EPQS ground elevation `189.11 m` / `620.4 ft`):

| Level | GIS Elev (ft) | Local Z (m) | Floor-to-Floor | Primary Program |
|---|---:|---:|---:|---|
| Level 1 (Ground Podium + N Dining Link) | 621.85 | `0.000` | `4.267 m` (14.0 ft) | Main Terrazzo Lobby, 24-Hr Front Desk, Automated 24/7 Smart Package Lockers, **Sushi Boss** Retail Dining, **The Data Mine** Corporate Partner Labs & Classrooms, Game/Esports Lounge, Community Kitchen, Central Laundry, ADA Restrooms, Glazed North Dining Link to Hillenbrand |
| Level 2 | 635.85 | `4.267` | `3.048 m` (10.0 ft) | Pod-style Student Rooms (Single/Double/Triple), Glazed Corner Floor Lounges, Study & Music Practice Rooms, Centralized Community & Private Restrooms |
| Level 3 | 645.85 | `7.315` | `3.048 m` (10.0 ft) | Residential Pod Floor |
| Level 4 | 655.85 | `10.363` | `3.048 m` (10.0 ft) | Residential Pod Floor |
| Level 5 | 665.85 | `13.411` | `3.048 m` (10.0 ft) | Residential Pod Floor |
| Level 6 | 675.85 | `16.459` | `3.048 m` (10.0 ft) | Residential Pod Floor |
| Level 7 | 685.85 | `19.507` | `3.048 m` (10.0 ft) | Residential Pod Floor |
| Level 8 | 695.85 | `22.555` | `3.048 m` (10.0 ft) | Top Residential Pod Floor |
| Main Roof Deck / Parapet | 705.85 | `25.603` / `26.32` | — | White TPO membrane roof, limestone parapet coping, low-profile rooftop AHUs & exhaust curbs |

### Wing Decomposition (Extracted 1:1 from `baseline_footprint_local_xy.json`)
- **Level 1 Podium Polygon (`53` vertices, `3,434.52 m²`):** Full GIS FID 528 ground footprint including the **1-story glazed North Dining Link** (`Y = +5.00..+23.46`, `Z = 0.0..4.267 m`) connecting into Hillenbrand Hall & Dining Court.
- **Upper 7-Story Residential Brick Tower Polygon (`45` vertices, `3,180.97 m²`, `Z = 4.267..25.603 m`):**
  - **East MacArthur Drive Wing:** `X = +0.70..+48.25`, `Y = -53.78..-33.10` (`47.5 m × 19.2 m`), fronting MacArthur Dr on the East with the recessed glazed entry vestibule & cantilevered canopy + stacked limestone-framed corner glazed lounges.
  - **Central Spine & Core:** `X = -44.67..+16.29`, `Y = -38.75..-18.08`, featuring GIS-verified South architectural lounge/stair projections (`X = -32.36..-27.56` and `-4.82..-1.67`, `Y = -40.26`), North courtyard atrium bay (`X = +0.35..+6.78, Y = -15.06`), and North residential leg (`X = -26.46..-7.22, Y = -18.12..+5.00`).
  - **Angled SW Diagonal Wing:** Turns `-45.0°` SW from `(-53.17, -18.04)` / `(-44.67, -38.68)` out to `(-73.38, -38.18)` / `(-59.83, -51.78)`.

## 3. Ground-Truth Exterior & Interior Architectural Palette
Verified directly from `purdue_southhall_exterior_construction_2026.jpg`, `purdue_southhall_mainfloor_2026.jpg`, official Purdue Housing room layouts (`purdue_sh_room_single/double/triple.png`), and Esri z19 aerial (`esri_aerial_gis_fid528_overlay.png`):
- **Exterior:**
  - Variegated multi-tone **Purdue russet-brown running-bond brick** (`Floors 2–8`) with recessed mortar joints.
  - **Indiana limestone horizontal belt course** (`Z = 4.08..4.42 m`), **limestone vertical corner/bay surround piers & roof parapet cornice** (`Z = 25.60..26.32 m`), and projecting **limestone window sills** beneath every recessed residential window.
  - **Dark-bronze / anodized charcoal aluminum** ground-floor curtain-wall podium (`Z = 0.0..4.267 m`), stacked 7-story full-height limestone-framed corner glazed social lounge bays (`Floors 2–8`), narrow vertical stairwell slit windows, and 2-pane recessed residential windows (single-sheet Backfacing architectural glazing, zero opaque sticker overlays!).
  - **MacArthur Drive Main East Entrance** (`X = +48.25`, cantilevered bronze metal canopy, recessed double glazed vestibule doors, brushed-aluminum `SOUTH HALL • 201 N MACARTHUR DR` signage, concrete entry plaza, bike racks, lamp bollards, and dense multi-frond botanical hedges & organic deciduous trees).
  - **1-Story Glazed North Dining Link** (`Y = +5.0..+23.46, Z = 0.0..4.267 m`) w/ full-height bronze-mullioned curtain walls and dark standing-seam/TPO coping connecting toward Hillenbrand Dining Court.
- **Interior (Calibrated 1:1 to `purdue_southhall_mainfloor_2026.jpg` & Official Purdue Housing Specs):**
  - **Level 1 Grand Main Lobby & Circulation Spine:** Warm speckled beige/tan polished terrazzo floor, white square structural columns w/ dark stone plinths, recessed **warm natural-oak slatted wood ceiling bays** inside white acoustic grid ceilings, suspended linear LEDs & white drum pendants, sage-green modular lounge banquettes, and the signature **24-Hr Front Desk** (3D faceted sage-green tile lower base + dark white-veined marble waterfall counter + natural oak coffered back feature wall w/ mounted display TV + dropped beige soffit!).
  - **24/7 Automated Smart Package Locker Alcove:** Bank of Purdue's first automated 24/7 touchscreen parcel lockers directly off the main lobby serving South Hall & Hillenbrand.
  - **Sushi Boss Ground-Floor Retail Dining:** Deep forest-green glossy subway-tile accent wall w/ crisp white script **`Sushi Boss`** logo, dark-green ceiling fascia, warm oak counter front w/ light quartz counter, chilled glass sushi display/sneeze guard, POS register & café dining tables.
  - **The Data Mine Learning Community Hub:** Black-framed full-height interior glass storefront partitions enclosing **Data Mine Corporate Partner Labs & Classrooms** (collaborative pod tables w/ dual monitors/laptops, Purdue Data Mine branding wall, interactive whiteboard & podium, mentor huddle alcoves).
  - **Ground-Floor Student Amenities:** Game & Esports Lounge (billiards w/ pendant, ping-pong w/ thin mesh net, esports gaming PC stations & lounge seating), Community Kitchen (shaker cabinets w/ toe-kick & pulls, subway backsplash, range/hood, French-door fridge & island), Central First-Floor Laundry Room (circular-porthole front-load washers/dryers, folding counters, BoilerExpress kiosk & laundry baskets), ADA Restrooms (4-wall tile wainscot, 3D recessed sinks, mirrors, wide-open ADA stall w/ toilet & grab bars), and Glazed North Dining Link corridor.
  - **Upper Residential Pod Floors (Levels 2–8):** Fully partitioned floor plates matching official Purdue room layouts (`8'6" × 16'11"` Single, `11'6" × 16'11"` Double w/ twin flanking wardrobes, `18'0" × 18'1"` Triple), furnished representative pod rooms (oak loft/bunk beds, desks w/ open laptops & ergonomic chairs, dressers, Purdue rugs/art), sunlit **Limestone-Framed Corner Floor Social Lounges**, **Floor Study Rooms**, **Floor Music Practice Rooms** (upright piano & acoustic panels), and **Centralized Community & Private Restrooms** (frosted privacy glazing & open stalls).

## 4. Indexed Primary Sources (`audit/south_hall/second_pass/sources/`)
All 10 primary sources plus extracted local polygon are SHA-256 indexed in `source_index.json`:
1. `purdue_gis_south_hall_fid528.geojson` — Authoritative Purdue CampusBasemap Layer 0 FID 528 polygon & floor elevations (`F01..F08`, `R`).
2. `esri_aerial_south_hall_z19.jpg` & `esri_aerial_south_hall_z18_context.jpg` — High-resolution Esri World Imagery aerials of MacArthur Dr / Hillenbrand / Harrison corridor.
3. `esri_aerial_gis_fid528_overlay.png` — Exact GIS FID 528 footprint registered onto Esri z19 aerial.
4. `purdue_southhall_exterior_construction_2026.jpg` — Real 2026 exterior photograph of South Hall showing variegated russet brick, Indiana limestone belt course/piers/sills, recessed bedroom windows, narrow stairwell slits & stacked limestone-framed corner glazed lounges.
5. `purdue_southhall_mainfloor_2026.jpg` — Official MSKTD/Purdue Main Floor interior rendering showing terrazzo floor, faceted sage-green & dark-marble 24-Hr Front Desk, oak coffered wall, slatted oak ceiling panels, white columns, sage banquettes, Data Mine glass partitions, and green-tiled `Sushi Boss` counter.
6. `purdue_sh_room_single.png`, `purdue_sh_room_double.png`, `purdue_sh_room_triple.png` — Official Purdue University Residences dimensioned room floor plans (`8'6"×16'11"`, `11'6"×16'11"`, `18'×18'1"`).
7. `usgs_3dep_south_hall_elevation.json` — USGS 3DEP EPQS ground elevation (`189.11 m` NAVD88).
8. `baseline_footprint_local_xy.json` — Exact 53-vertex Level 1 & 45-vertex Floors 2–8 local XY rings extracted from `modular/buildings/south_hall.blend` for `<= 1 cm` master campus alignment.
