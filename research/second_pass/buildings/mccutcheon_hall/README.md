# R190 — John T. McCutcheon Residence Hall (`mccutcheon_hall`) Second-Pass Research Dossier

## 1. Identity, Coordinate Frame, and Manifest Contract
- **Official Name:** John T. McCutcheon Residence Hall (`BLDG_ABBR`: `MCUT`, Building #1116)
- **Address:** 400 McCutcheon Drive, West Lafayette, IN 47906
- **Opened / Architect:** Opened 1963 (originally Men's Residence Hall H-4; renamed 1965 for Purdue alumnus and Pulitzer Prize-winning *Chicago Tribune* editorial cartoonist John T. McCutcheon); designed by **Walter Scholer & Associates** in the iconic Purdue West-Campus 8-story H-plan modernist series (alongside Earhart 1964, Harrison 1966, and Shreve 1970).
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `mccutcheon_hall`
  - `kind`: `detailed` (`local_coordinates: true`)
  - `file`: `modular/buildings/mccutcheon_hall.blend`
  - `scene`: `Building_mccutcheon_hall`
  - `collection`: `Asset_mccutcheon_hall`
  - `root`: `AssetRoot_mccutcheon_hall` at `(0.0, 0.0, 0.0)`, unit scale `(1.0, 1.0, 1.0)`
  - `placement_origin_xy_m`: `[-1215.0, -260.0]` (campus local conversion: `X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`)

## 2. Footprint Geometry & Principal Orientation (Purdue GIS FID 57 + Esri z19 Aerial)
Transforming the 27-vertex Purdue GIS `FID=57` polygon into the local asset frame (`origin = [-1215.0, -260.0]`) yields an overall bounding box of `X = [-37.80, +31.56]` (`69.36 m` E–W) by `Y = [-43.86, +42.57]` (`86.43 m` N–S).

Fitting the structural tower walls gives an exact principal rotation of **`theta = +0.326°` CCW** about the tower-pair midpoint **`(cx, cy) = (-5.939, -0.651)`**. In this rotated building coordinate system `(u = East along towers, v = North)`, every massing volume snaps to crisp orthogonal symmetry within `<= 0.12 m` of GIS `FID=57`:

| Architectural Mass | `u` range (m) | `v` range (m) | Plan Size (m) | Primary Sources |
| --- | ---: | ---: | ---: | --- |
| **North Tower (8 floors)** | `-31.56` to `+31.48` | `+30.75` to `+43.04` | `63.04 × 12.29` | GIS FID 57, Esri z19, `sv_12..14` |
| **South Tower (8 floors)** | `-31.45` to `+31.64` | `-43.04` to `-30.76` | `63.09 × 12.28` | GIS FID 57, Esri z19, `sv_02..07` |
| **Central Commons Main Volume** | `-24.45` to `+13.35` | `-19.44` to `+19.41` | `37.80 × 38.85` | GIS FID 57, Esri z19, `sv_01, sv_18` |
| **NW Main Entrance Pavilion** | `-19.06` to `-9.80` | `+19.40` to `+30.75` | `9.26 × 11.35` | GIS FID 57, Esri z19, `sv_19` |
| **SW Main Entrance Pavilion** | `-19.08` to `-9.80` | `-30.75` to `-19.37` | `9.28 × 11.38` | GIS FID 57, Esri z19, `sv_20` |
| **North Open-Air Inner Courtyard** | `-9.80` to `+8.80` | `+19.40` to `+30.75` | `18.60 × 11.35` | Esri z19 aerial overlay (`esri_aerial_footprint_overlay.png`), `sv_19` |
| **South Open-Air Inner Courtyard** | `-9.80` to `+8.80` | `-30.75` to `-19.40` | `18.60 × 11.35` | Esri z19 aerial overlay, `sv_20` |
| **NE & SE Enclosed Corridor Bridges** | `+8.80` to `+13.35` | `±19.40` to `±30.75` | `4.55 × 11.35` | Esri z19 aerial overlay, GIS FID 57 |
| **East Service / Commons — NE Block** | `+13.30` to `+29.82` | `+9.20` to `+19.36` | `16.52 × 10.16` | GIS FID 57, `sv_11, sv_24` |
| **East Service / Commons — Mid-North** | `+13.30` to `+33.15` | `+3.22` to `+9.20` | `19.85 × 5.98` | GIS FID 57, `sv_23` |
| **East Service / Commons — Rear Entry** | `+13.30` to `+34.42` | `-6.11` to `+3.22` | `21.12 × 9.33` | GIS FID 57, `sv_23` |
| **East Service / Commons — SE Loading** | `+13.35` to `+37.38` | `-19.40` to `-6.11` | `24.03 × 13.29` | GIS FID 57, `sv_23` |

## 3. Verified Vertical Elevation Stack (4-Source Cross-Check)
The prior R4 model had an over-tall tower roof (`27.72 m`) and had deleted the rooftop mechanical penthouses because it misattributed the LiDAR `p95 = 25.93 m` to the tower roof instead of the penthouses. Cross-checking four independent primary sources resolves every vertical elevation to centimeter precision:

1. **Purdue GIS FID 57 floor elevation attributes** (feet -> meters): `G=0.0 ft (0.00 m)`, `F01=8.7 ft (2.65 m)`, `F02=17.4 ft (5.30 m)`, `F03=26.1 ft (7.96 m)`, `F04=34.8 ft (10.61 m)`, `F05=43.5 ft (13.26 m)`, `F06=52.2 ft (15.91 m)`, `F07=60.9 ft (18.56 m)`, `R=69.5 ft (21.18 m)`. Exact floor-to-floor height = **`2.652 m` (`8'-8.4"`)**.
2. **Purdue Housing room closet measurement photo (`purdue_mcut-closet-dimensions.jpg`):** Full floor-to-ceiling closet height = `98" = 2.49 m`, plus `0.16 m` reinforced-concrete structural slab = **`2.65 m` floor-to-floor**.
3. **USGS 3DEP 2017–2018 LiDAR (`mccutcheon_r4_lidar_height.json`):** Inside FID 57 above local ground (`189.10 m`), returns `>= 15 m` exhibit `p50 = 20.88 m` (tower roof membrane decks), and `p90–p99.9 = 25.88–26.09 m`, `max = 26.16 m` (rooftop mechanical penthouses, matching sibling Earhart Hall's `21.00 m` towers / `25.85 m` penthouses).
4. **2026 Street View Photogrammetry (`sv_01, sv_06, sv_18..21`):**
   - **Grade:** `Z = 0.00 m`
   - **Tower Floor 1 (Indiana Limestone Base):** `Z = 0.00` to `2.65 m` (interior finished floor `Z = 0.15 m`, ceiling `Z = 2.50 m`)
   - **Tower Floors 2–8 (7 Brick Floors):** `Z = 2.65` to `21.20 m` (each floor `2.65 m` slab-to-slab; `2.49 m` clear height)
   - **Tower Roof Deck / Parapet Coping:** Roof membrane `Z = 21.15 m`, perimeter brick parapet + Indiana limestone coping top = **`Z = 21.55 m`**
   - **Twin Tower 3-Part Rooftop Mechanical Penthouses:** `Z = 21.15` to **`Z = 25.95 m`** (`4.40 m` above parapet; west enclosed ribbed-metal house `u = [-21.5, -9.5]`, center 4-bay open structural-steel frame `u = [-9.5, +2.5]` enclosing RTUs, east enclosed ribbed-metal house `u = [+2.5, +6.5]`, N–S depth `5.4 m`)
   - **NW & SW Main Entrance Pavilions:** Floor slab `Z = 0.75 m` (reached by **5 concrete exterior steps** with double aluminum railings), roof fascia top = **`Z = 4.20 m`** (aligning mid-height of Tower Floor 2 window in `sv_19` & `sv_20`)
   - **Central Commons West Solar Screen Pavilion:** Base plinth `Z = 0.00–0.35 m`, 8-block-tall pierced precast screen `Z = 0.35–5.35 m`, projecting white precast roof fascia top = **`Z = 5.80 m`** (aligning with Tower Floor 3 sill in `sv_19, sv_20`)
   - **Central Commons Raised Mechanical Penthouse:** `u = [-4.0, +13.0]`, `v = [-8.0, +10.0]`, vertical ribbed silver-gray metal cladding rising from `Z = 5.65 m` to **`Z = 8.20 m`** (`sv_18`, `sv_23`, Esri aerial)
   - **East Service / Commons Wings:** NE & Mid-East brick blocks parapet **`Z = 5.45 m`**, SE Loading/Service wing parapet **`Z = 4.75 m`**, East Rear Entry Canopy **`Z = 3.55 m`**, low brick courtyard retaining/screen wall **`Z = 1.45 m`** (`sv_23`, `sv_24`).

## 4. Facade-by-Facade Fenestration & Architectural Schedule
### Twin Towers (North & South)
- **Outer Long Facades (North Tower North Face; South Tower South Face):**
  - **16 vertical continuous window-and-spandrel ribbons** across `63.05 m` (`u` centers evenly spaced at `3.90 m` pitch from `u = -29.25` to `+29.25`; ribbon width `1.36 m`, brick piers `2.54 m`, end brick corners `1.60 m`).
  - Each floor has a recessed **anodized aluminum 3-lite horizontal awning/hopper window** (2 horizontal muntins creating 3 equal horizontal glass panes per floor) separated vertically by **slate-blue / steel-blue porcelain-enamel spandrel panels** (`0.95 m` tall between `1.70 m` windows).
  - Floor 1 (limestone band `Z = 0.00–2.65 m`) continues all 16 ribbons down to a low limestone sill (`Z = 0.35 m`) with 2-lite windows.
  - Top of each tower is capped by a crisp continuous **light Indiana limestone roof coping band** (`0.30 m` tall).
- **Inner Courtyard-Facing Long Facades (North Tower South Face; South Tower North Face):**
  - Uses the same 16-bay `3.90 m` structural grid with architectural omissions verified in `sv_23, sv_25, sv_26`:
    - **Bays 0, 1 (West end):** Full 8-story vertical ribbons down to ground floor.
    - **Bay 2:** Solid brick stairwell wall (at ground level: tall limestone-framed double/single service-stair exit door with concrete stoop, `sv_19, sv_25`).
    - **Bays 3, 4, 5, 6:** 4 consecutive vertical ribbons rising from Floor 2 (`Z = 2.65 m`, above entrance/courtyard level) to Floor 8.
    - **Bays 7, 8 (Center):** Solid red-brick central core housing community restrooms & elevator shaft directly below the open-steel rooftop penthouse frame.
    - **Bays 9, 10, 11, 12:** 4 consecutive vertical ribbons rising from Floor 2 to Floor 8.
    - **Bay 13:** Solid brick stairwell wall.
    - **Bays 14, 15 (East end):** Full 8-story vertical ribbons down to ground floor.
- **Narrow End Walls (West & East Ends of Both Towers):**
  - **EXACTLY ONE (1) centered vertical window-and-blue-spandrel ribbon** (`1.36 m` wide, centered at the tower corridor centerline `v_rel = 0.0`, running full height from Ground Floor to coping), flanked by broad unbroken red-brick masonry planes (`~5.45 m` wide on each side).
  - On the **West end wall of BOTH towers** (inner/courtyard half facing McCutcheon Drive, at `Z = 3.75 m` above the limestone ground band): **raised brushed-aluminum capital lettering `MCCUTCHEON HALL`** (`purdue_mccutcheon_exterior_640x360.jpg`, `sv_01, sv_03, sv_25, sv_26`).

### Central Commons West Facade (Signature Mid-Century Solar Screen & Twin Entries)
- **8 Pierced Precast Concrete Solar Screen Panels** (`v = [-19.44, +19.41]`, `38.85 m` total):
  - Each panel is **`3.56 m` wide × `5.00 m` tall**, composed of an exact **`4 wide × 8 tall`** grid of square pierced precast concrete breeze-blocks (`0.89 m × 0.625 m`? Actually slightly taller-than-wide/near-square `0.86 m × 0.62 m` modules in `sv_18` with asymmetric mid-century nested-L / "h" openings casting crisp rhythmic shadows!).
  - Separated by **7 recessed red-brick piers** (`1.32 m` wide, set back `0.65 m` behind the solar screen plane) with full-height recessed dark-anodized glazing & mullions behind every solar screen panel!
  - North & South return walls of the projecting solar screen pavilion (`u = -24.45..-19.08`) are light warm limestone ashlar piers with a recessed upper clerestory ribbon (`sv_19, sv_20`).
  - Continuous projecting **white/light-limestone roof fascia & soffit** (`0.45 m` tall, `0.40 m` overhang) across the entire West pavilion.
- **NW & SW Symmetrical Main Entrance Pavilions** (`v = [+19.40, +30.75]` and `[-30.75, -19.37]` at `u = -19.08`):
  - Flanking solid **cut Indiana limestone ashlar wall piers** (`~2.4 m` wide on each side) framing a **3-bay full-height dark-bronze/charcoal aluminum storefront** (`~6.5 m` wide × `3.15 m` tall).
  - Central bay: **white anodized aluminum double glass doors** with push bars, wide sidelights, and tall clear glass transom; left and right side bays: clear floor-to-ceiling storefront glass looking directly into the interior lobby and out to the open-air courtyard behind!
  - Approached by **5 wide concrete steps** (`Z = 0.00` to `0.75 m`) with twin tubular silver aluminum handrails + ADA ramp / cheek curbs and neat foundation shrubs (`sv_19, sv_20`).

### Central Commons East Facade (Service, Rear Entry & Loading)
- **NE Brick Block (`v = +9.20..+19.36`):** Red brick with **3 tall recessed light-beige vertical louver/panel bays** on its north face (`sv_24`), limestone base & coping.
- **East Mid-Block Rear Entry (`v = -6.11..+9.20`):** Red brick with paired utility windows, **projecting flat roof canopy** over recessed glazed rear entrance doors, enclosed by a low red-brick perimeter screen/retaining wall (`1.45 m` tall) along the east bike-rack terrace (`sv_23`).
- **SE Loading & Mechanical Wing (`v = -19.40..-6.11`):** Red brick with tall recessed **sectional overhead service garage door**, paired small clerestory utility windows, limestone coping (`sv_23`).

## 5. Materials & Color Palette (Daylight-Calibrated)
- **Purdue Red-Orange Running-Bond Brick:** Warm medium-terracotta / russet red brick with subtle tonal brick-to-brick variation and warm gray mortar joints (`#8C4332`–`#A4523C`).
- **Indiana Limestone Ashlar Base, Entrance Piers & Coping:** Warm buff-cream cut limestone (`#CFC6B4`–`#D8D0C0`) with crisp horizontal & vertical ashlar joints.
- **Precast Concrete Solar Screen Breeze-Blocks:** Slightly cooler weathered buff-gray architectural precast concrete (`#B5AC9B`).
- **Porcelain-Enamel Tower Spandrel Panels:** Iconic 1960s mid-century **slate-blue / steel-blue** satin enamel (`#4B6882`–`#587692`).
- **Window Mullions & Door Frames:** Satin anodized silver-aluminum (`#C8CDD2`) on towers & entrance double doors; dark bronze-charcoal storefront frames (`#2A2C2E`) around entrance side glazing & behind solar screen.
- **Rooftop Mechanical Penthouse Cladding:** Bright light silver-gray vertical ribbed/fluted metal panels (`#C9CFD4`) paired with matte slate-gray structural steel open pergola frame (`#566370`).
- **Roof Membranes:** Weathered light-gray EPDM/gravel ballast roof deck (`#A5A8AA`).

## 6. Explicit Uncertainties & Evidence Limits
- **Inner Courtyard Interior Walls:** Seen vertically in Esri z19 aerial (`esri_aerial_footprint_overlay.png`) and partially through the NW/SW glass entrance vestibules (`sv_19, sv_20`), confirming paved courtyard surfaces, planters, and full-height glass walls on the west vestibule sides; detailed east-link courtyard windows are modeled consistently with Walter Scholer's brick/storefront vocabulary.
- **East Facade 2007 vs 2026:** The closest East parking-lot GSV panos date to 2007-09 (`sv_11, sv_15, sv_23, sv_24`), cross-checked against recent Esri z19 aerial photography which confirms unchanged footprint, canopy, and roof penthouses.
- **Interior Floor Plans:** Official Purdue Housing provides exact room dimensions (`11'-6" × 16'-2"`), room SVG layout, closet photo (`98" H × 45" D`), and full amenity inventory (front desk, main lobby, recreation room with game tables, pianos, Purdue IT computer lab, kitchenette, central laundry room, community bathrooms, mop sink rooms per floor); exact partition wall coordinates inside the Central Commons are reconstructed cleanly to real architectural standards matching all exterior doors, windows, solar screen, and courtyard lightwells.
