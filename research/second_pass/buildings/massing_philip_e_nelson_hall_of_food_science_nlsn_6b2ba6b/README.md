# Rank 115 — Philip E. Nelson Hall of Food Science (`NLSN`)
**Stable Asset ID:** `massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b`  
**Address:** 745 Agriculture Mall Drive, West Lafayette, IN 47907  
**Purdue GIS Identity:** FID `250`, Building Code `NLSN`, Facility `4000-WADM-1348`, Owner `PURDUE`, Built `1996`, Occupied `1998`

---

## 1. Primary Visual & Spatial Sources
All primary evidence is archived under `audit/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b/second_pass/sources/` (indexed with SHA-256 hashes in `source_index.json`):

- **GIS Vector Footprint:** `footprint_gis_fid250.json` — exact 24-vertex Purdue GIS FID 250 polygon (`~55.78 m E–W × 65.60 m N–S`, ground area `3,407.26 m²`, EPSG:3857 `Shape__Area = 5,889.32 m²`).
- **High-Resolution Aerial Imagery:** `esri_z20_aerial_clean.png` and `esri_z20_fid250_overlay.png` (Esri World Imagery zoom 20) — confirms exact alignment of all 24 GIS vertices, stepped three-tier south roof massing, large north copper-terracotta standing-seam hipped penthouse, twin central lab fume-hood exhaust penthouses with dual cylindrical stacks, SE rooftop condenser unit + diagonal ductwork, and brick X-plaza / surrounding walkways.
- **360° Leaf-Off March 2026 Google Street View Rectilinear Suite (11 views, `gsv_shots_meta.json`):**
  - `gsv_north_center.jpg`, `gsv_north_west_oblique.jpg`, `gsv_north_east_oblique.jpg`
  - `gsv_east_north.jpg`, `gsv_east_mid.jpg`, `gsv_east_south.jpg`
  - `gsv_south_east_oblique.jpg`, `gsv_south_west_oblique.jpg`
  - `gsv_west_south.jpg`, `gsv_west_mid.jpg`, `gsv_west_north.jpg`
- **Official Purdue Building Photography:** `purdue_events_nlsn_north_entrance.jpg` (from `events.purdue.edu/philip_e_nelson_hall_of_food_science`).

---

## 2. Verified Dimensions, Datum & Massing

### Coordinate Frame & Contract
- **Placement Contract:** Identity world-space coordinates (`location = (0,0,0)`, `rotation = (0,0,0)`, `scale = (1,1,1)`), Scene `Building_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b`, Collection `Asset_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b`.
- **Best-Fit Orthogonal Building Axes:** Local origin `cx = -151.997340 m, cy = -647.596842 m`, rotated `theta = -1.3405°` from campus East/North axes. All exterior geometry aligns tightly to the 24 GIS vertices (`u ∈ [-28.02, +27.48] m`, `v ∈ [-32.25, +32.73] m`).

### Verified Vertical Datum (Purdue GIS `query.json` + Photo Proportions)
Purdue GIS records `NUM_LEVELS = 5` with explicit floor elevations in feet above grade: `B = -16.0`, `F01 = 0.0`, `F02 = 16.0`, `F03 = 31.3`, `R = 46.6` (confirming **3 tall laboratory stories above grade** plus basement and roof, correcting the first-pass model's erroneous 5-band exterior!).

| Architectural Element | Elevation (`z`, m) | Evidence |
|---|---|---|
| Grade / Site Datum | `0.00` | GIS datum & Street View |
| 1st Floor Finish Slab (`F01`) | `0.25` | GIS `F01 = 0 ft` + plinth |
| 1-Story SW Wing & SE Loading Canopy Parapet | `5.25` (roof `4.55`) | `gsv_west_south`, `gsv_east_south` |
| 2nd Floor Slab (`F02`) | `4.88` | GIS `F02 = 16.0 ft` |
| 3rd Floor Slab (`F03`) | `9.54` | GIS `F03 = 31.3 ft` |
| South 2-Story High-Bay Pilot Plant Parapet | `10.60` (roof `9.75`) | `gsv_south_west_oblique`, `gsv_south_east_oblique` |
| Main 3-Story Roof Deck (`R`) | `14.20` | GIS `R = 46.6 ft` |
| Main 3-Story Parapet & Limestone Coping | `15.20` | `gsv_north_center`, `gsv_west_mid` |
| East & West Entrance Pediment Peaks | `17.30` | `gsv_east_north`, `gsv_west_north` |
| North Main Entrance Pediment Peak | `17.50` | `gsv_north_center` |
| Terracotta/Copper Hipped Penthouse Ridge | `18.60` (eaves `16.30`) | `esri_z20_aerial_clean` |
| Twin Central Lab Fume-Hood Exhaust Stack Tops | `20.80` (housings `16.80`) | `esri_z20_aerial_clean` shadows |

---

## 3. Verified Exterior Architectural Details
- **Masonry & Limestone Articulation:** Warm multi-tone red-brown Purdue running-bond brick (`#8f4030`) paired with continuous proud horizontal **split-face Indiana limestone belt courses** (`#c9c2b4`) forming a precast base plinth (`0.00–0.75 m`), double belt bands between Floors 1–2 and Floors 2–3, a continuous Floor-3 lintel cornice, limestone parapet coping, and **smooth pale limestone infill piers** between Floor-3 ribbon windows across North, East, and West facades.
- **North Main Entrance Facade:**
  - Projecting `12.6 m` center pavilion with stepped triangular brick pediment, 2-story recessed loggia (`2.5 m` deep), **two tall round red-brick columns on limestone plinth bases**, silver-anodized 3-bay aluminum storefront doors on Floor 1, recessed 3-bay curtain wall on Floor 2, and 5-unit ribbon window on Floor 3.
  - Symmetric West and East flanking wings: Floor 1 (`4` large `2×2` dark-bronze-framed windows with light silver inner mullions), Floor 2 (`1` narrow `1×2` + `5` square `2×2` windows), Floor 3 (`1` narrow + `5` wide 3-pane ribbon windows with smooth limestone piers).
  - Pin-mounted brushed silver lettering **`PHILIP E. NELSON HALL OF FOOD SCIENCE`** on the brick spandrel of the North-West wing between Floors 1 and 2; brick-base Purdue monument sign near the NW corner.
- **West Facade (Agriculture Mall Dr.):**
  - North wing (`9.0 m`): solid brick Floor 1, `3` windows on Floor 2 & Floor 3.
  - Projecting `10.86 m` West Entrance Pavilion with stepped gable pediment, 2-story loggia, **two square brick piers**, recessed aluminum doors on Floor 1, 3-bay glazing on Floor 2, 5-unit ribbon on Floor 3.
  - Main West 3-story wall south of pavilion: `8` window bays across all 3 floors (`2×2` on Floors 1–2, 3-pane ribbon with limestone piers on Floor 3), transitioning to the recessed SW secondary door tucked beneath the 1-story SW brick skirt (`z = 5.25 m`).
- **East Facade:**
  - North wing (`9.1 m`): solid brick Floor 1, `3` windows on Floors 2–3.
  - Projecting `10.97 m` East Entrance Pavilion with stepped gable pediment, 2-story loggia, **two square brick piers**, wide concrete access steps with cheek walls & pipe railings, recessed doors/glazing.
  - Main East 3-story wall south of pavilion: `5` glazed bays across all 3 floors followed by an `8 m` solid brick masonry bay stepping down to the **SE 1-story covered loading dock / service porte-cochere** (`3` square brick piers on tall concrete pedestals, recessed service doors, concrete ramp & steps) with `2` Floor-3 overlook windows above.
- **South Facade (High-Bay Pilot Plant Wing):**
  - 2-story red brick volume (`z = 10.60 m`) with continuous split-face limestone belt courses, a high Floor-2 clerestory row of **`11` square dark-framed windows**, **`1` large dark metal mechanical intake louver** at the SE end, and grounded evergreen foundation planting along the south perimeter.
- **Roofscape:**
  - White TPO tapered membrane with drainage valleys and parapet flashing; large **`42.5 × 10.2 m` copper-terracotta standing-seam hipped mechanical penthouse** along the north zone; **two symmetric central lab exhaust penthouses** each topped by twin cylindrical high-plume fume-hood exhaust stacks; third condenser AHU + diagonal ductwork east of center; roof access hatch and vents.

---

## 4. Walkable Interior Program (Floors 1–3 + High-Bay Pilot Plant)
Designed faithfully to Purdue Department of Food Science spaces inside Nelson Hall (`NLSN`):

- **Floor 1 (`z = 0.25 m`, ceiling `4.45 m`, high-bay Pilot Plant ceiling `9.25 m`):**
  - **Double-Height North Main Atrium & Lobby:** Terrazzo flooring, curved maple/stone reception desk, bronze-and-limestone dedication wall (`Dr. Philip E. Nelson — 2007 World Food Prize Laureate`), open monumental steel-and-oak staircase with glass balustrades rising to Floor 2 gallery, lounge seating, and dual elevator bank.
  - **High-Bay Food Science Pilot Plant (South Wing, `z = 0.25 .. 9.25 m`):** Sealed gray epoxy floor with stainless steel trench drains, overhead stainless steel process piping & utility drops, jacketed stainless aseptic processing tanks & kettle vessels, HTST pasteurizer skid, stainless steel work tables, conveyor/bottling line, overhead bridge crane beam, and observation windows from the Floor-2 gallery!
  - **Skidmore Food Product Development Laboratory (SW/West Zone):** Commercial-grade test kitchen with stainless steel islands, induction/gas ranges, exhaust canopy hood, convection ovens, commercial mixers, blast chiller, and demonstration counter.
  - **Room 1215 Tiered Lecture Hall (East Zone):** Sloped/tiered wood-and-fabric auditorium seating (`6` tiers), acoustic wood-slat side walls, wide podium & projection screen.
  - **Room 1195 Seminar & Tasting Conference Room (NE Zone):** Long conference table, credenza, display wall, and AV screen.
  - **Floor-1 ADA Men's & Women's Restrooms** (recessed rectangular porcelain undermount sinks, articulated cabinets, enclosed stalls, glossy mirrors), **East & West Enclosed Fire-Rated Stairwells**, and **SE Receiving / Cold-Storage Loading Vestibule**.
- **Floor 2 (`z = 4.88 m`, ceiling `9.15 m`):**
  - **Atrium Overlook Gallery & Student Study Lounge** overlooking the Floor-1 main lobby & Pilot Plant observation glass corridor!
  - **Sensory Evaluation Laboratory (West Zone):** Partitioned individual sensory testing booths with sliding pass-through hatches, neutral lighting, sample preparation kitchen behind the booths, and panelist waiting bench.
  - **Food Microbiology & Food Chemistry Teaching Laboratories (NW & NE Zones):** Black epoxy island lab benches, reagent shelves, dual-sash chemical fume hoods, biosafety cabinets, analytical balances, lab sinks, and stools.
  - **Departmental Administration & Faculty Offices (East Zone):** Glazed sidelight office partitions, desks, bookshelves, guest chairs, and conference alcove.
  - **Floor-2 ADA Restrooms, Elevator Lobby, & Enclosed Stairwells.**
- **Floor 3 (`z = 9.54 m`, ceiling `13.80 m`):**
  - **Advanced Food Processing, Carbohydrate & Lipid Research Laboratories (North, West, & East Research Suites):** Continuous Floor-3 ribbon daylighting, epoxy lab islands, fume hoods, HPLC/GC analytical instrument benches, walk-in cold room doors, and write-up carrels.
  - **Graduate Student Collaboration Commons & Conference Room (Center North)** + **Faculty Research Offices** + **Floor-3 ADA Restrooms, Elevator Lobby, & Enclosed Stairwells.**
