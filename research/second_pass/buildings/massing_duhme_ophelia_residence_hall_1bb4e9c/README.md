# Rank 133: Duhme (Ophelia) Residence Hall (`DUHM`) — Second-Pass Research Dossier

- **Building ID:** `massing_duhme_ophelia_residence_hall_1bb4e9c`
- **Target Asset:** `modular/buildings/massing_duhme_ophelia_residence_hall_1bb4e9c.blend`
- **Address:** 209 N. Russell Street (Windsor Residence Halls complex), West Lafayette, IN 47906
- **Architect / Era:** Walter Scholer & Associates (built 1934 as *Women's Residence Hall South*, renamed *Ophelia Duhme Hall* 1942); major historic interior restoration & modernization in 2008 by R&G Collaborative.
- **Historical Significance:** Purdue's oldest standing women's residence hall and the 1935–1937 on-campus home of aviation pioneer **Amelia Earhart** during her faculty tenure as Purdue's career counselor and aeronautical advisor.

---

## 1. Exact GIS Footprint & Coordinate Contract
- **Manifest Contract:** `Scene = Building_massing_duhme_ophelia_residence_hall_1bb4e9c`, `Collection = Asset_massing_duhme_ophelia_residence_hall_1bb4e9c`, `Root = AssetRoot_massing_duhme_ophelia_residence_hall_1bb4e9c` at `(0, 0, 0)`, **Identity campus world space (meters)**.
- **Source Footprint:** Purdue Libraries Maps & GIS `PuGeoDB.DBO.CampusBuilding`, `OBJECTID = 229` (`buildingidlong = 351`, `purdue_gis_fid229_duhme.json`), verified 1:1 against `esri_z20_duhme_aerial_overlay.jpg`.
- **Plan Geometry (52 outer vertices, `1,051.62 m²`):**
  - Bounds: `X = [-628.851, -561.516]` (`67.335 m`), `Y = [-219.112, -184.081]` (`35.031 m`).
  - **Symmetric 90° V-Plan (Butterfly / Chevron)** pointing South (`+0.29°` CCW axis):
    - **Central South Hero Core:** `12.997 m` wide (`42.6 ft`, matching historic record's `42 × 32 ft` central block) projecting `0.317 m` proudly ahead of `1.768 m` recessed flanking transition walls on both West and East.
    - **North Courtyard Core Face (`edge 7`):** `5.767 m` wide facing due North (`+Y`) straight along the central Windsor courtyard axis toward Shealy, Warren, and Vawter Halls.
    - **NW Diagonal Wing (`+135.29°`) & NE Diagonal Wing (`+45.31°`):** Each ~`34.5 m` long (`~113 ft`, matching historic `109 ft` wings) × `11.27 m` wide (`37 ft`), stepping in `0.863 m` on both sides at the outer `4.27 m` end pavilion (`9.55 m` wide).
    - **Projecting Architectural Bays Encoded in GIS:**
      - SW outer wing 1F polygonal bay window (`edges 37–41`, `1.22 × 1.96 × 1.22 m`) topped by standing-seam copper hip roof (`sv_02`, `sv_07`).
      - SE outer wing projecting polygonal/oriel bay (`edges 23–27`, `1.22 × 2.70 × 1.22 m`, `sv_08`).
      - Outer wing cross-gable projections (`0.546 m` / `0.317 m` projections along SW & SE facades).
      - Inner courtyard cross-gable stair/study projections (`0.863 m` × `3.047 m` at `edges 1–3` on NW wing and `edges 12–14` on NE wing).

---

## 2. Measured 2018 3DEP LiDAR Heights (`in2018_29951885_12_ndhm.tif`)
The first-pass model estimated a flat `15.84 m` maximum height and omitted all Tudor cross-gables, wall dormers, and stepped wing ends. Direct sampling of the Indiana 2018 5-ft 3DEP LiDAR NDHM (`ndhm_heights_2018.json`, `ndhm_duhme_2018.png`) yields exact vertical geometry:
- **Half-Basement Plinth / Water-Table Cap (`B1`):** `Z = 0.00` to `1.35 m` (below-grade slab at `Z = -1.40 m`; continuous Indiana limestone water-table band at `Z = 1.25..1.42 m`, with stone-trimmed basement windows at `Z = 0.25..0.95 m`).
- **Main Wall Eave Line:** `Z = 11.05 m` (LiDAR `p10` inside footprint = `11.79 m`, corresponding to `~0.75 m` up the steep `46°` roof slope from the wall eave).
- **Main V-Wing & Central South Gable Ridge:** **`Z = 17.00 m`** (`p90 = 16.87 m`, `p95 = 16.96 m`, South gable peak `17.00 m` -> steep authentic **~46° English Tudor slate pitch**!).
- **Stepped Wing-End Pavilion Ridges (NW & NE outer `4.27 m`):** **`Z = 16.05 m`** (clearly visible stepped ridge drop in `sv_07_nw_wing_2026_closeup.jpg` and `esri_z20_duhme_aerial.jpg`!).
- **North Courtyard Center Bay Peak (`edge 7`):** **`Z = 15.40 m`** (measured `15.4 m` at `Y = -207` in NDHM).
- **Masonry Tudor Chimneys:**
  - **South Core East Roof Chimney:** **`Z = 18.20 m`** (tall slender brick shaft w/ stepped limestone cap & clay chimney pots, `purdue_duhme_sq.jpg`, `sv_01`).
  - **NE Wing Outer Cross-Gable Chimney:** **`Z = 17.81 m`** (broad brick stack rising straight from cross-gable apex, `esri_z20_duhme_aerial.jpg`).
  - **NW Wing Outer Cross-Gable Chimney:** **`Z = 17.35 m`** (broad brick stack rising straight from cross-gable apex, `sv_07_nw_wing_2026_closeup.jpg`).

---

## 3. Exterior Architectural Fidelity Checklist (Upgrading Baseline `8.5` -> `10.0`)
1. **Rich English Tudor Brick & Staggered Limestone Quoining:** Replace the pale washed-out brick and erroneous continuous horizontal white belt courses of the first-pass model with deep variegated reddish-brown English brick (`sv_01`, `sv_07`, `sv_09`), a single continuous cream Indiana limestone water-table cap (`Z = 1.25..1.42 m`), and authentic **staggered limestone quoined surrounds** around every casement window.
2. **Hero South Gable (`purdue_duhme_sq.jpg`, `sv_01`, `sv_09`):**
   - Steep `46°` brick gable with sloped limestone coping rakes, left & right stone kneeler shoulders topped by carved **limestone ball finials**, and a sculpted **limestone owl finial** perched at the `17.00 m` apex.
   - **2-Story Cantilevered Polygonal Limestone Oriel Bay (F2–F3):** 4-tier stepped corbeled stone base, 3-sided bay (`2-light front + 1-light angled flanks`) with dark-bronze diamond-leaded casements, 4 carved limestone Tudor rose/shield spandrel panels between F2 and F3, crenellated/dentiled limestone parapet crest, and recessed dark horizontal-louvered attic vent in a limestone surround above.
   - **Tudor Pointed-Arch Limestone Entrance Portal:** Recessed Gothic pointed arch with blind-tracery spandrels, carved heraldic rosette keystone, arched dark-oak door with diamond-leaded upper glazing, brass **`DUHME HALL`** wall plaque (left), hanging **verdigris-copper Gothic lantern** (right), wide limestone entry stairs with 4 black wrought-iron handrails (flanks + center), and low stone-curbed evergreen juniper & lavender planting beds.
   - **Asymmetric Flanking South Fenestration:** Left stack (tall 1F transomed 2-light, F2 paired, F3 paired); right stack (lower F1 paired, F2 paired, F3 paired, small upper square attic casement); recessed `1.77 m` flanking transition bays (tall F1 transomed single, F2 single, F3 small square window beneath eave).
3. **Wing Cross-Gables, Wall Dormers, Stepped End Pavilions & Bays (`sv_02`, `sv_05`, `sv_07`, `sv_08`, `esri_z20`):**
   - **Multi-tone weathered dark-charcoal slate roof** with crisp ridge/hip caps and dark-bronze gutters/downspouts.
   - **Both Outer Diagonal Wings (SW & SE):** Full stepped outer end gable (`16.05 m`), narrow triangular wall dormer near end, grand **chimney-crowned Tudor cross-gable** w/ stone kneeler finials & attic vent, 2 middle triangular wall dormers breaking cleanly through the `11.05 m` eave, plus the **SW 1F limestone polygonal bay w/ standing-seam copper hipped roof** (`sv_02`, `sv_07`) and **SE 1F 4-light stone-mullioned Living Room window + upper corbeled stone bay gable** (`sv_08`).
   - **Inner Courtyard Facades (NE & NW wings + North Core):** Symmetric tall inner courtyard cross-gables (`edges 1–3`, `12–14`), central North projecting bay (`edge 7`, `15.40 m` peak) with Tudor arched courtyard exit portal, and regular stone-quoined courtyard residential windows.

---

## 4. Walkable 5-Level Interior Program (`B1`, `F1`, `F2`, `F3`, `F4`)
Grounded in Purdue historic records, Emergency Preparedness data, and R&G Collaborative's 2008 renovation (`rgcollaborative_image1.jpg`):
- **Level B1 (Half-Basement / Ground Level, `Z = -1.40..1.40 m`, ceiling `Z = 1.22 m`):**
  - Central Lobby/Stair/Elevator Core & **Windsor Underground Tunnel Portal** (`TO WINDSOR DINING & SHEALY HALL` signage).
  - **SE Wing Recreation & TV Lounge** (sectional sofas, black leather ottomans, sleek OLED TV, ping-pong/pool table, vending & snack kitchenette).
  - **SW Wing Commercial Laundry Room** (8 circular-glass front-load washers/dryers, utility sink, oak folding islands w/ folded linens) + **Music Practice Room** (upright ebony piano, bench, acoustic panels) + study nooks & tiled restroom.
- **Level F1 (Main Social & Historic Floor, `Z = 1.40..4.60 m`, ceiling `Z = 4.40 m`):**
  - **South Entry Vestibule & Grand Tudor Lobby:** Dark slate-flagstone flooring, restored dark-oak wainscoting & Tudor colonnade arches, reception desk, stained-glass friendship window transom, historic `DUHME HALL — EST. 1934` plaque, and straight North axial vista to the **Windsor Courtyard Archway**.
  - **SE Wing Main Living Room (`rgcollaborative_image1.jpg` faithful!):** Warm golden-tan walls, deep Purdue crimson accent wall, grand **arched red-brick Tudor fireplace** with glowing charred logs/embers, multi-mullioned transomed windows, acoustic ceiling cloud w/ modern brushed-chrome multi-arm chandeliers, patterned amber-gold carpet, floral-red & cream upholstered lounge sofas/armchairs with black leather ottomans!
  - **SW Wing Amelia Earhart Reading Room & Reception Parlor:** Custom **Amelia Earhart tribute wall** (framed historic portrait, `AMELIA EARHART — RESIDENT 1935–1937` brass plaque & aviation quotes), polygonal bay reading window seat, dark-oak bookcases stocked with books, grand reading tables with brass banker's lamps, and 1F wing residential rooms + 1F ADA restroom.
- **Levels F2 & F3 (Historic Residential Wings + Oriel Bay Study Lounges, `Z = 4.60..7.70 m` & `7.70..10.80 m`):**
  - **Central 2F & 3F South Cantilevered Oriel Bay Study Lounges:** Walk directly into the sculpted 3-sided limestone oriel bay window overlooking Russell St / Windsor Drive (built-in cushioned window bench, oak study tables, bookcases, brass floor lamps, framed Purdue Windsor art).
  - **Double-Loaded NW & NE Wing Corridors:** Warm cream plaster walls, continuous dark-oak baseboards, cased oak room doors, glowing `EXIT` signs, elevator portal w/ call buttons & amber floor indicator, central + wing-end enclosed switchback stairwells (grounded stringers, continuous guardrails & wall handrails).
  - **Furnished Single & Double Student Rooms:** Oak beds w/ folded duvets & pillows, 3-drawer oak study desks w/ laptops & chairs, built-in wardrobes, dressers, area rugs, framed wall art, and 4-sided white plaster interior window reveals (zero raw exterior brick indoors!).
  - **Community Kitchenettes & 4-Wall Tiled Community Bathrooms:** Subway-tile wainscot, true 3D hollow recessed porcelain vanity sinks w/ gooseneck faucets, reflective mirror, soap/towel dispensers, waste bin, grounded stalls w/ ajar door, and walk-in showers.
- **Level F4 (Steep Tudor Attic Dormer & Gable Study Level, `Z = 10.80..13.85 m`):**
  - Brightly illuminated attic elevator/stair lobby, South Gable Quiet Study Attic Lounge (exposed Tudor dark-oak collar beams under the steep roof, reading tables, sofas, stocked bookshelves), and gabled dormer student studios along the NW & NE wings.
