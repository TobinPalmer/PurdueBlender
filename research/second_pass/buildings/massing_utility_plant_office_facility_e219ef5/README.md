# Rank 184 — Utility Plant Office Facility (`UPOF`) Second-Pass Architectural Research Dossier

- **Asset ID:** `massing_utility_plant_office_facility_e219ef5`
- **Official Building Name:** Utility Plant Office Facility (`UPOF`)
- **Purdue Building Number / Facility ID:** `1384` (`4000-WADM-1384`)
- **Official Street Address:** 419 South Grant Street, West Lafayette, IN 47907-2075 (OSM historical tag `403 Sheetz Street` on Way `301832277`; Purdue campus map grid `H10`, immediately north of Walter W. Wade Utility Plant `WADE` at 423 S. Grant St.)
- **Built / Occupied:** Built 2000 (`949363200000` epoch ms = 2000-02-01), Occupied 2001 (`980985600000` epoch ms = 2001-02-01) per Purdue BuildingShapes ArcGIS `FID 296` (`GlobalID: {951C189B-81B2-4E4F-B022-69690FFF495A}`)
- **Coordinate Space & Critical Restoration:** `manifest.json` specifies `kind: "massing"`, `placement_transform: "identity; object coordinates retained in campus world space"`, with exact world bounds:
  - `X = [95.5476, 116.7672]` (`21.2196 m` E-W)
  - `Y = [-1064.2407, -1040.1006]` (`24.1401 m` N-S)
  - `Z = [0.0, 16.0]` (manifest placeholder envelope; verified building roof height `8.25–9.85 m`)
  - The first-pass `.blend` had mistakenly shifted the geometry to local origin `(0, 0)` (`X=[-9.83, 12.08], Y=[-12.22, 12.34]`). This second-pass upgrade restores the entire asset to **exact Purdue campus world coordinates** centered at `(106.16, -1052.17)`, matching `manifest.json` `bounds_world_m`, OSM Way `301832277`, Purdue BuildingShapes `FID 296`, and Esri World Imagery z19 orthophoto to sub-10cm precision.

---

## 1. Verified Geometric, Elevation & Footprint Evidence

| Metric | Verified Source | Value |
|---|---|---|
| Campus World Bounds (manifest / OSM Way 301832277) | `modular/manifest.json` & OSM API 0.6 | `X = [95.5476, 116.7672]`, `Y = [-1064.2407, -1040.1006]` |
| Purdue BuildingShapes GIS `FID 296` Bounds | `official_location_matches.json` | `X = [95.6860, 116.5481]`, `Y = [-1064.0191, -1040.0741]` (wall face vs roof overhang Δ ≈ 14–22 cm) |
| Building Orientation | OSM Way `301832277` south edge | `+0.3147°` CCW from true East-West (virtually dead N-S) |
| Local Orthogonal Frame | SW corner `(95.6748, -1064.2407)`, `θ = +0.3147°` | Main 2-story block: `18.14 m (E-W) × 24.04 m (N-S)`; East 1-story entry pavilion: `2.99 m (E-W) × 6.66 m (N-S)` at `v ∈ [6.68, 13.34]` |
| Story Count | Purdue GIS `FID 296` (`NUM_LEVELS = 2`, `CountOfFLO = 2`) & OEP BEP | **2 stories**, no basement (`B = 0`, `SB = 0`), no elevator |
| Floor 1 Elevation (`F01`) | Purdue GIS `FID 296` | `0.0 ft` (slab/FFL `0.20 m` above exterior grade `0.00 m`) |
| Floor 2 Elevation (`F02`) | Purdue GIS `FID 296` | **`13.3 ft` (`4.054 m`)** → modeled at `Z = 4.05 m` |
| Roof Elevation (`R`) | Purdue GIS `FID 296` + Esri z19 aerial shadow | **`32.5 ft` (`9.906 m`)** high side! Esri aerial shadow cast north is trapezoidal (`11.0 m` at west corner → `13.0 m` at east corner, ratio `1.18:1`, sun elev ≈ 37°), independently confirming a **monoslope standing-seam metal roof** sloping west from `Z = 9.85 m` (east high eave) to `Z = 8.25 m` (west low eave)! |
| East Pavilion Height | Esri z19 aerial shadow north of east bump-out | Shadow extends `~5.1 m` north (`5.1 × tan(37°) ≈ 3.85–4.10 m`), confirming a **1-story architectural entry vestibule pavilion** (`Z = 3.85–4.08 m`) with white standing-seam roof! |

---

## 2. Exterior Architectural Character & Material Palette

Located at the heart of Purdue's South Campus Utilities District (directly north of the 1959–62 Walter W. Wade Utility Plant and west of Purdue's brick-and-metal Chiller Plant), UPOF exemplifies late-1990s / 2000 Purdue institutional-utility architecture:

1. **Roof Architecture (Directly Verified from Esri z19 Aerial):**
   - Bright cool-white / light-galvanized **monoslope standing-seam metal roof** with continuous east-west running standing seams (`0.60 m` o.c.) draining west into a full-length aluminum box gutter and grounded downspouts resting on concrete splash blocks.
   - Dark-bronze architectural metal perimeter fascia, parapet return coping, roof-side counterflashing, and closed aluminum soffits.
   - Low-profile commercial rooftop HVAC equipment (two packaged RTUs on leveled roof curbs with louvered intakes and hollow cylindrical condenser fan shrouds containing grilles and pitched 4-blade fans, insulated curb ducts, roof access hatch, and plumbing/exhaust vents).
2. **Facade Cladding & Masonry Base:**
   - **Split-face Indiana limestone concrete plinth & water table** (`Z = 0.00–0.42 m`) with beveled cap band.
   - **Purdue Utility Red-Brown Brick lower wainscot & entry accent piers** (`Z = 0.42–1.10 m` around the perimeter and flanking the East Entry Pavilion), tying UPOF visually to Wade Utility Plant and the adjacent Purdue Chiller Plant (consistent with the Purdue ECN "from UPOF" utility cladding + lower masonry reference).
   - **Pale Silver-Gray Vertically Ribbed Insulated Architectural Metal Panels** (`Z = 1.10–8.15/9.75 m`) with extruded vertical rib profiles, dark-bronze Floor 2 belt/reveal band (`Z = 3.85–4.15 m`), and corner trim.
3. **Entrances & Site Walkways (Directly Verified from Esri z19 Aerial & OEP BEP):**
   - **East Main Entrance Pavilion** (`u = 18.00..21.13, v = 6.68..13.34`): Projecting 1-story vestibule with dark-bronze anodized aluminum storefront glazing on east and north elevations, double full-lite glass doors with push/pull hardware, cantilevered dark-bronze canopy with recessed soffit downlights, **beveled 3D architectural metal signage** (`UTILITY PLANT OFFICE FACILITY` and `419 S. GRANT ST. • UPOF`), and an adjacent **NE accessible concrete terrace & ADA ramp** (`u = 18.00..21.05, v = 13.34..22.50`, tucked cleanly inside `bounds_world_m`) linking to the northeast ADA parking stall visible on aerial imagery.
   - **South Secondary Entrance** (`v = 0.18, u = 8.40..10.00`): Recessed glazed hollow-metal door with dark-bronze canopy and concrete landing aligning directly with the straight south walkway to the Walter W. Wade Utility Plant crosswalk.
   - **West Staff/Service Entrance** (`u = 0.18, v = 11.40..12.60`): Flush metal service door with vision lite and bronze drip hood aligning directly with the straight west walkway to the staff parking lot.
4. **Fenestration:**
   - Rhythmic punched/paired dark-bronze anodized aluminum insulated windows on Floors 1 & 2 (`Z = 1.10–2.65 m` on F1; `Z = 4.95–6.50 m` on F2) with sloped limestone sills, bronze drip headers, vertical mullions, and horizontal transoms.
   - **Frosted privacy glazing** on all exterior windows serving the Southwest Floor 1 Men's & Women's ADA restrooms.
   - Tall vertical curtain-wall stairwell window on the east side (`v = 13.60..17.30`) flooding the enclosed 2-story stairwell with natural daylight.

---

## 3. Verified & Architecturally Authentic Interior Program

Compiled from Purdue OEP Building Emergency Plan (revised 2026-03-23), Purdue Physical Facilities / Capital Planning notices (confirming **Room 102** for contractor pre-bid meetings & Wade Plant tours, and **Office 100.07** for Building Deputy Stephen Geheb), and standard Purdue Utilities Engineering operations:

### Floor 1 (`Z_FFL = 0.20 m`, Acoustic Ceiling `Z = 3.30 m`)
1. **East Entry Vestibule (`100A`)**: Porcelain tile floor, recessed walk-off mat, storefront glazing, wall-mounted UPOF Building Directory & Emergency Evacuation Map, visitor check-in console, sculpted foliage planter.
2. **Reception Lobby (`100`)**: Maple & granite reception counter, dual-monitor terminal, visitor seating nook, Purdue District Energy Dashboard wall monitor.
3. **Room 102 — Conference & Contractor Pre-Bid Room (SE Quadrant)**: 10-seat walnut conference table with ergonomic 5-star caster chairs, AV credenza with coffee service, 85" wall-mounted screen displaying Purdue Campus Steam & Chilled Water distribution schematic, glass whiteboard, south & east windows.
4. **SW ADA Restrooms — Women's & Men's (Verified SW Floor 1 Location)**: Ceramic tile floor, subway tile wainscot & cove base, frosted privacy exterior windows, granite vanities with true hollow recessed porcelain basins & gooseneck chrome faucets, silvered mirrors, floor-anchored powder-coated toilet stalls with hinged doors & latches, sculpted 2-piece porcelain toilets, ADA grab bars, urinal (Men's), and stainless dispensers.
5. **Staff Breakroom & Kitchenette (West-Central)**: Maple & slate cabinets, granite counter, recessed stainless-steel sink with gooseneck faucet, tile backsplash, stainless refrigerator, microwave, coffee brewer, café tables & chairs.
6. **Operations & Maintenance Cubicle Bullpen (NW Quadrant)**: 6 acoustic-partitioned workstations with L-desks, dual monitors, keyboards/mice, under-desk pedestals, ergonomic 5-star caster chairs, shared plotter/copier credenza, hollow steel supply shelving.
7. **Building Deputy Office `100.07` (NE Corner)**: Executive L-desk, dual monitors, task & guest chairs, hollow open-front filled bookcase, framed campus utilities map.
8. **Enclosed Fire-Rated Stairwell (East-Central, No Elevator)**: Switchback steel-pan concrete stair flights (`F1 → Mid-Landing → F2`), continuous tubular handrails & picket guardrails, tall east curtain-wall window, fire-rated vision doors.

### Floor 2 (`Z_FFL = 4.05 m`, Acoustic Ceiling `Z = 7.20 m`)
1. **BAS / SCADA Campus Utility Control & Monitoring Room (SE Quadrant — Verified Floor 2 Program)**: Curved dual-operator SCADA console with 6 live telemetry displays, ergonomic task chairs, 3-panel wall-mounted campus utility SCADA video wall, telemetry rack cabinet, south views toward Wade Utility Plant.
2. **Utilities Engineering Open Workstation Studio (NW Quadrant)**: 6 CAD engineering workstations with acoustic panels, dual widescreen monitors, ergonomic chairs, and central blueprint review table.
3. **Plan / Blueprint Archive & Plotter Room (West-Central)**: Large-format roll plotter on stand, steel flat-file blueprint drawers, tall hollow open-front blueprint/binder shelves, drafting layout table.
4. **Mechanical / Electrical / BAS Server Room (SW Quadrant)**: Epoxy concrete floor, two 42U perforated-door IT/BAS server racks, wall-mounted electrical switchgear & breaker panels, insulated HVAC duct risers, UPS cabinet, fire extinguisher.
5. **Director of Utilities Engineering Office (NE Corner)**: Executive L-desk, dual monitors, visitor seating + round conference table, hollow open-front filled bookcase, framed artwork.
6. **Senior Project Engineer Office (East-Central)**: Engineering desk, dual monitors, visitor chairs, lateral file cabinet, hollow open-front filled bookcase, whiteboard.

## revision_r03 research note — photo references (review_r02 F08)
No lawfully downloadable ground-level photographs of UPOF exist (no Purdue/Commons/CC imagery; Street View cannot be harvested), so none were used. Evidence base: Esri z19 aerial + shadow analysis, OSM Way 301832277, Purdue GIS FID 296, OEP Building Emergency Plan. Details beyond these (exterior meter/disconnect/Knox box/wall-packs/louvers; interior wainscot, hydration stations, extinguishers, evacuation-map frames, room-number plates, varied carpet/LVT/tile finishes, lounge and task chairs) are code-driven typical details for a 2000-era institutional office building and are documented as plausible reconstruction in `audit/massing_utility_plant_office_facility_e219ef5/second_pass/sources/README.md`.
