# Rank 121: FUSE (`720 Northwestern Ave`, West Lafayette, IN 47906)

- **Stable ID:** `massing_fuse_39cf4b5`
- **Asset Path:** `modular/buildings/massing_fuse_39cf4b5.blend`
- **Manifest Contract:**
  - `Scene`: `Building_massing_fuse_39cf4b5`
  - `Collection`: `Asset_massing_fuse_39cf4b5`
  - `placement_transform`: `identity; object coordinates retained in campus world space` (exact OSM Way `256639574` bounds `X ∈ [-107.048, -24.578]`, `Y ∈ [561.496, 643.799]`, centered `(-65.8130, 602.6474)`, rotated `+0.6145°` CCW; `81.71 × 81.88 m`).
- **Architect / Program:** Designed by **Shepley Bulfinch** (developed by CA Ventures, structural by Pierce Engineers, concrete by F.A. Wilhelm Construction, completed 2014–2015; ~420,000 sq ft, 489 beds). **7 total levels**: **2 below-grade heated parking levels (`B2`, `B1`)** + **1 tall ground-floor commercial retail, leasing & amenity podium (`L1`)** + **4 upper residential apartment floors (`L2–L5`)** surrounding **dual parallel N-S interior courtyards**.

---

## Primary Verified Evidence (`audit/massing_fuse_39cf4b5/second_pass/sources/`)

1. **Esri World Imagery z20 (`esri_z20_fuse.jpg`):**
   - Reveals that the first-pass single central square courtyard was completely incorrect: real FUSE is a **figure-8 plan with TWO parallel N-S interior courtyards** separated by a full-height central N-S residential bar:
     - **West Mechanical/Service Courtyard (`U ∈ [-20.0, -7.5]`, `V ∈ [-20.5, +24.5]`):** Podium deck at `Z = 5.75 m` housing twin white-roofed RTU/mechanical enclosures (`Z = 5.75..8.95 m`).
     - **East Landscaped Resident Amenity Courtyard (`U ∈ [+8.5, +21.5]`, `V ∈ [-20.5, +24.5]`):** Podium terrace at `Z = 5.75 m` featuring a curved North lounge banquette, pavers, green artificial turf lawn, fire pit seating, and an outdoor timber/steel shade cabana pavilion.
   - Confirms the **SE rooftop mechanical/elevator penthouse** immediately South of the East Courtyard and all **13 vertical perimeter facade notches** matching OSM Way `256639574`.
2. **Indiana 2018 3DEP 5-ft LiDAR NDHM (`ndhm_heights_2018.json`, tile `in2018_29951885_12_ndhm.tif`):**
   - Main 5F flat TPO roof deck: **`19.15–19.25 m`**; continuous perimeter parapet: **`~20.05 m`** (first-pass proxy of `16.0 m` was ~3.5–4.0 m too short).
   - Iconic SW Silver `FUSE` Corner Tower: **`20.6–21.1 m`** rising prominently above the main 5F parapet.
   - SE Rooftop Mechanical/Elevator Overrun Penthouse: **`24.65–24.74 m`**.
   - L2 Courtyard Podium Deck: **`5.75 m`** (confirming the soaring tall 1F commercial retail & leasing podium `0.00 -> 5.75 m`, followed by `3 × 3.30 m` brick apartment stories `5.75 / 9.05 / 12.35 m` and `3.55 m` 5F silver-panel attic story `15.65 -> 19.20 m`).
3. **14 Encircling March 2026 Leaf-Off Google Street View Panoramas (`sv_01..sv_14`) + Official Architectural Photo (`official_01_archilovers_ext.jpg`):**
   - **SW Corner (`sv_01`, `official_01` — Northwestern Ave & Evergreen St):** Projecting 5-story **silver-white architectural metal panel corner tower** with crisp dark panel joints, wraparound corner glazing on L2–L5, recessed corner glazed double retail entry, and **twin orange wireframe 3D cube logos + charcoal `FUSE` channel letters** on both West & South crown faces (the first-pass proxy placed `FUSE` signs on the wrong SE corner!).
   - **West Facade (`sv_02..sv_04` — Northwestern Ave):** Ground-floor storefronts (`university book store` in gold lettering, `720 NORTHWESTERN` white-framed double entry doors, **`♥ CVS pharmacy`** at NW corner colonnade on round tan concrete column), topped by a dark weathered charcoal-zinc fascia band, 3 stories (`L2–L4`) of warm dark red-brown brick bays separated by **recessed dark-brown fiber-cement vertical slots** (with horizontal slot windows & white 1F fascia headers), signature **full-height vertical white/silver metal window ribbons**, staggered modern 3-part & narrow slit windows, and a full-perimeter **light silver-gray metal-panel L5 attic story**.
   - **North Facade (`sv_05..sv_08` — Dodge St):** NW `CVS pharmacy` corner, glazed **FUSE Leasing Office & Resident Lounge** (`sv_06`), **`RESIDENTIAL PARKING`** underground heated garage entry ramp flanked by yellow bollards & twin gray roll-up loading doors (`sv_07`), and covered NE corner loading bay (`sv_08`).
   - **East Facade (`sv_08..sv_12` — Allen St):** Split-face tan architectural CMU base with stainless-steel cable green-wall trellises, **`Exit Only / Do Not Enter`** covered garage exit portal (`sv_09`), **`RETAIL PARKING`** sectional overhead door (`sv_10`) + green pad-mounted utility transformers & bollards, service door/louver (`sv_11`), and glazed SE corner fitness/amenity storefront (`sv_12`).
   - **South Facade (`sv_12..sv_14`, `sv_01` — Evergreen St):** Glazed SE corner Fitness Center, recessed glazed **FUSE Resident Entry Vestibule** in the SE slot, **`JIMMY JOHN'S`** and **`SUBWAY` (`720 Suite 2`)** commercial storefronts (`sv_13`), West-mid commercial retail storefronts with bike racks & manicured boxwood beds (`sv_14`), terminating at the iconic SW silver `FUSE` tower.

---

## Complete Multi-Story Walkable Interior Program (`B2, B1, L1, L2, L3, L4, L5`)

- **Below-Grade Heated Parking Garage (`B2 = -6.30 m`, `B1 = -3.15 m`):** Full concrete decks, painted drive aisles, striped parking stalls, concrete structural columns, sloped drive ramps connecting to the North `RESIDENTIAL PARKING` & East `RETAIL PARKING` / `Exit Only` portals, and enclosed stair/elevator vestibules.
- **Level 1 Commercial Retail, Leasing & Amenity Podium (`Z = 0.00..5.75 m`):**
  - **North FUSE Main Leasing Lobby & Resident Clubhouse Lounge** (`Dodge St` storefronts): Reception desk w/ backlit `FUSE` wood-slat accent wall, leather/fabric lounge sofas, coffee tables, giant clubhouse media/projector wall, billiards/pool table, private glass-walled group study rooms, and mail/package hub.
  - **SE Corner 24-Hour Fitness Center & Yoga Studio** (`Evergreen & Allen` glazed corner): Rubber sport flooring, articulated treadmills, stationary bikes, weight benches, stocked dumbbell racks, wall mirrors, and adjoining hardwood yoga/dance studio.
  - **Ground-Floor Retail Suites (Furnished & Visible Through Clear Storefronts!):**
    - NW **CVS Pharmacy** (retail shelving aisles, pharmacy counter, checkout registers).
    - West-Mid **University Book Store** (Purdue apparel racks, display tables, checkout counter).
    - South **Subway** & **Jimmy John's** eateries (order counters, menu boards, dining booths/tables, warm pendant lighting).
    - SW Corner Market/Cafe under the silver `FUSE` tower.
- **Level 2 Landscaped East Amenity Courtyard & Showcase Furnished Apartments (`Z = 5.75..9.05 m`):**
  - **Open-Air East Resident Amenity Courtyard Terrace (`Z = 5.75 m`):** Paver walkways, manicured green turf lawn, timber-and-steel pergola cabana w/ lounge seating, circular stone fire pit w/ Adirondack/lounge chairs, North curved banquette lounge, and glass/metal overlook guards.
  - **2F Courtyard Resident Lounge & Study Commons** overlooking the East Amenity Terrace + double-loaded residential corridors (`L2–L5`) with accent carpet, numbered unit doors, and 4 enclosed code-compliant switchback stairwells (`B2 <-> L5`) + dual stainless elevator cores.
  - **Fully Furnished Showcase Student Apartment Suites (2-Bed/2-Bath & 4-Bed/4-Bath units on L2 & L5, incl. SW Silver Tower Corner Penthouse Suite):** Modern L-shaped kitchen with quartz island, stainless steel refrigerator/range/microwave/sink & bar stools; living room with sectional sofa, coffee table, mounted flat-screen TV & area rug; private bedrooms with beds, desks/chairs & wardrobes; en-suite tiled bathrooms with quartz vanities, true 3D recessed sinks, mirrors & walk-in glass showers.
- **Levels 3–5 Residential Apartment Floors (`Z = 9.05 / 12.35 / 15.65 m`):** Complete double-loaded loop + central bar corridors, furnished perimeter & corner showcase apartment suites (including the panoramic wraparound-glass **5F SW Silver Tower Corner Suite**), stairwell landings, elevator lobbies, and watertight 5F ceilings under the flat TPO roof (`19.20 m`) & SE penthouse (`24.65 m`).
