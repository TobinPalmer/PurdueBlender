# Rank 83: Alpha Gamma Rho Fraternity — Purdue Delta Chapter (`massing_house_301841253_f0b3be3`)

**Address:** 607 N. University Street, West Lafayette, IN 47906 (northwest corner of N. University St. & W. 6th St.)
**History & Renovation:** Rebuilt in **1982** (verified by limestone `1982` cornerstone on the SE corner in `sv_04_se_corner_oblique.jpg`) following a chapter fire; underwent a comprehensive **4-level, ~24,100 sq ft** architectural renovation by **KJG Architecture** (2018).

---

## 1. Coordinate Contract & Exact Footprint Verification

- **Scene:** `Building_massing_house_301841253_f0b3be3`
- **Exported Collection:** `Asset_massing_house_301841253_f0b3be3`
- **Root Empty:** `AssetRoot_massing_house_301841253_f0b3be3` at `(0, 0, 0)`
- **Coordinate Frame:** Local coordinates (`local_coordinates: true`, matching baseline `.blend` and `audit/alpha_gamma_rho/master_integration_2026-10-26.json`), with:
  - `scene["placement_origin_xy_m"] = [-280.37159729003906, 346.0006408691406]`
  - `scene["coordinate_frame"] = "local; master placement marker supplies XY origin"`
- **Footprint Polygon (20 vertices from OSM way `301841253`, verified against Esri z19 leaf-off aerial `esri_z19_footprint_overlay.jpg`):**
  - Local extents: `X ∈ [-15.3969, +9.6392] m` (`25.036 m` E–W) × `Y ∈ [-18.4104, +18.4104] m` (`36.821 m` N–S), area `687.06 m²`.
  - **CRITICAL CORRECTION vs. First-Pass Baseline:**
    1. `V13–V14–V15–V16` (`X = +6.07..+9.55, Y = -3.73..+4.23`) **IS the 1-story East Entry Portico itself** — the first-pass model erroneously projected a giant 3-story portico an additional `6.4 m` east to `X = +15.95`!
    2. `V6–V7–V8–V9` (`X = -5.47..-2.64, Y = -18.41..-17.47`) **IS the monumental 3-story stepped exterior South brick chimney** with staggered gold/brass `Α Γ Ρ` letters on F2!
    3. `V10–V11–V12` (`X = +6.08..+9.64, Y = -17.52..-8.72`) is a **2-story front-gabled SE wing** (lower eave `7.45 m`, E–W cross-gable ridge `11.75 m`, arched dark-slate lunette in the East brick gable peak, `1982` cornerstone on the SE corner).
    4. `V0–V1–V2` (`X = -15.40..-11.36, Y = +8.80..+18.37`) is a **3-story West-facing cross-gabled NW wing** with a 1-story hipped rear entry canopy at its SW corner (`sv_08_west_alley_north.jpg`).

---

## 2. Reconciled Elevations (2018 Indiana 5-ft QL2 3DEP LiDAR NDHM)

Measured directly from `in2018_29951885_12_ndhm.tif` (`ndhm_heights_2018.json`):

| Architectural Element | Elevation (m above grade) | Evidence |
|---|---|---|
| Basement Floor (`Z_BSMT`) | `-2.75 m` (below grade, 4 occupied levels total) | KJG 4-level / 24,100 sq ft renovation |
| First Floor (`Z_F1`) | `0.50 m` (raised above front porch steps) | `sv_01`, `sv_02`, `purdue_ag_article_house_2026.jpg` |
| Second Floor (`Z_F2`) | `3.85 m` | `sv_01`, `sv_05`, `kjg_agr_project_render.jpg` |
| Third Floor (`Z_F3`) | `7.05 m` | `sv_01`, `sv_05`, `kjg_agr_project_render.jpg` |
| Main Block Eave / Navy Dentil Cornice | `9.95 m` | LiDAR `east/west_eave_band` `9.92–9.94 m` |
| Main N–S Truncated-Hip / Gable Roof Ridge | `13.35 m` | LiDAR `main_ridge_center` `p95=13.31 m, max=13.39 m` |
| East 1-Story Gabled Portico (`V13–V16`) | Eave `4.05 m`, Peak `6.35 m` | LiDAR `4.04–6.40 m`, `sv_01`, `sv_02` |
| SE Projecting 2-Story Gabled Wing (`V10–V12`) | Eave `7.45 m`, Ridge `11.75 m` | LiDAR `max=12.12 m`, `sv_01`, `sv_04` |
| NW Projecting 3-Story Gabled Wing (`V0–V2`) | Eave `9.95 m`, Ridge `12.20 m` | LiDAR `max=12.25 m`, `sv_06`, `sv_08` |
| South Exterior Chimney Stack (`V6–V9`) | `12.40 m` (corbeled crown) | LiDAR `12.40 m`, `sv_05_south_6th_st.jpg` |
| North Chimneys (twin brick stacks) | `12.75 m` | LiDAR `12.76 m`, `esri_z19_agr_aerial.jpg` |

---

## 3. Facade-by-Facade Architectural Verification (14 Verified Sources)

### Palette & Materials (Neutral Physical Daylight Calibrated)
- **Wall Masonry:** Warm tan-buff / golden-salmon variegated Colonial brick (NOT bright crimson!) with alternating **projecting brick corner quoins** on every external corner, vertical brick soldier-course window lintels, and pale buff Indiana limestone sills.
- **Trim & Cornice:** Deep slate-navy dentil eave cornice (`Z ≈ 9.60..9.95 m`) with carved dentil blocks, dark charcoal-slate architectural asphalt shingle roof, white-trimmed gabled dormers with dark arched-top louvered vents, and **steel-blue louvered window shutters** flanking warm-ivory double-hung sash windows.
- **Portico Signage & Branding:** White stucco tympanum with semicircular fanlight lunette, **3D forest-green `Α Γ Ρ` letters** on East portico, **staggered brass/gold `Α Γ Ρ` letters** on the South F2 chimney face, carved limestone `ALPHA GAMMA RHO` corner retaining-wall monument sign, and `1982` SE limestone cornerstone.

### Exterior Elements by Elevation
1. **East Front (N. University St., `sv_01`, `sv_02`, `sv_03`, `P1`, `P2`):**
   - **SE Wing (`Y = -17.52..-8.72`):** 2 shuttered window bays on F1 & F2, dark arched lunette in brick gable peak, 1 bay on North return wall (`Y = -8.72`), `1982` cornerstone at SE corner.
   - **South of Portico (`Y = -8.72..-3.73`):** Projecting polygonal F1 bay window w/ standing-seam dark-bronze hipped roof; 2 shuttered bays on F2 & F3.
   - **Central 1-Story East Portico (`Y = -3.73..+4.23`):** Raised concrete deck w/ steps & `"ALPHA GAMMA RHO"` inlay, 4 square fluted white columns, navy-blue fascia/rake, white gable tympanum w/ semicircular fanlight & raised green `Α Γ Ρ`, arched brick entry w/ double glass doors & `607` transom, twin glowing bronze lanterns, hanging wooden porch swings, flanked on front lawn by twin oversized **forest-green wooden fraternity Adirondack chairs** and black cast-iron lamp posts.
   - **Above Portico (F3):** Triple Palladian window cluster (narrow-wide-narrow) flanked by steel-blue shutters.
   - **North of Portico (`Y = +4.23..+10.46`) & Recessed NE Wing (`Y = +10.45..+18.41`):** 2 bays on F1/F2/F3 on main East wall + 2 bays on F1/F2/F3 on recessed NE East wall (`X = 3.40`).
   - **East Roof Slope:** **4 white gabled dormers** with arched dark-blue louvered windows.
2. **South Elevation (W. 6th St., `sv_04`, `sv_05`):**
   - Monumental 3-story stepped exterior brick chimney (`V6–V9`) with staggered brass/gold `Α Γ Ρ` letters at F2.
   - West of chimney: 1 shuttered bay on F1, F2, F3. East of chimney (main wall): 2 bays on F1, 1 bay on F2 (left), 3 bays on F3 + 1 centered white arched roof dormer. SE Wing South face: 1 bay on F1 & F2.
   - SW enclosed brick service courtyard wall + cedar privacy fence housing HVAC condensers, plus low brick retaining wall along W. 6th St. & N. University St.
3. **West Rear (Alley/Parking Lot, `sv_06`, `sv_07`, `sv_08`):**
   - Main West wall (`V2–V3`): 6 shuttered window bays on F2 & F3 + 2 white gabled arched dormers; recessed SW wing (`V4–V5`): 2 bays on F2 & F3 + 1 white gabled arched dormer + arched F1 openings behind the brick courtyard wall.
   - NW Projecting Gabled Wing (`V0–V2`): 3-story West-facing gable with 1-story hipped rear entry canopy at SW corner, 2 shuttered window bays on F2 & F3, corner brick quoins.
4. **North Elevation (`sv_03`, `sv_08`, `sv_09`, `A1`):**
   - 1-story hipped-roof NE side entry porch with white square columns, 5 shuttered window bays across F1/F2/F3 (NE recessed bay + NW wing), **2 white gabled arched dormers** on North hipped slope, and twin brick chimneys.

---

## 4. Planned 4-Level Walkable Interior Program (Grounded in KJG 2018 Renovation `P2`)

1. **Lower Level / Basement (`Z = -2.75 m`):** Chapter Meeting & Formal Ritual Hall (dais, lectern, `Α Γ Ρ` crest banner, rows of chapter seating), Brother Recreation & Billiards Lounge (regulation pool table w/ 3D sphere balls, foosball/ping-pong, plush leather sectional, big-screen TV), Commercial Laundry & Mechanical/Boiler Room.
2. **First Floor (`Z = 0.50 m`):**
   - **Grand Entry Foyer & Curved Wooden Staircase:** Directly behind the arched `607` East doors — checkered marble/hardwood foyer, signature **curved oak staircase** rising along the north/west wall (directly matching `kjg_agr_project_render.jpg`!), composite wall, and dark-green/gold AGR heritage crest display.
   - **Formal Living Parlor & Fireplace Lounge (SW/South):** Centered on the real South exterior brick chimney fireplace (carved wood mantel, iron grate, stacked split logs & embers, framed `Α Γ Ρ` Delta Chapter crest), plush crimson/red upholstered sofas & armchairs, hardwood floor + woven Persian rug, bay-window reading nook.
   - **Formal Dining Hall (North/NE Wing):** Long walnut banquet dining tables with forest-green/gold runners, place settings, contoured wooden dining chairs, wood wainscot & brass chandeliers.
   - **Commercial Fraternity Kitchen (NW Wing):** 6-burner gas range w/ cast-iron grates, red knobs, stockpot & ducted stainless exhaust hood, recessed double stainless sink + gooseneck sprayer, subway-tile backsplash, stainless prep island, twin commercial stainless refrigerators & pantry.
   - **SE Wing 1F Study Room:** Desks with ergonomic 5-star chairs, laptops, lamps & stocked oak bookcases (`kjg_agr_project_render.jpg`).
   - **F1 Powder/Guest Restroom & Rear Egress Stairwell.**
3. **Second Floor (`Z = 3.85 m`):**
   - Double-loaded residential corridor with cased walnut doors, continuous baseboards & 3-sided stairwell safety balustrades.
   - **2F Brother Collaboration & Study Lounge (Center/East):** Bright crimson armchairs, coffee table, study desks with 5-star swivel chairs & open wood wardrobe closets (directly matching `kjg_agr_project_render.jpg`!).
   - **Furnished 2-Man Study/Sleeping Suites** around perimeter (desks, ergonomic chairs, monitors/lamps, twin beds w/ forest-green/gold bedding & rounded pillows, built-in wardrobes).
   - **2F Tiled Community Bathroom:** Glazed horizontal subway-tile wainscot, square ceramic floor tile, 3-basin recessed oval porcelain Shaker vanity w/ curved gooseneck faucets & framed mirror, floor-pilastered toilet stalls w/ continuous stainless headrail & sculpted toilets, and glass-enclosed tiled showers.
4. **Third Floor (`Z = 7.05 m`):**
   - **Signature Cold-Air Sleeping Dormitory (East/Center Wing):** Authentic rows of solid oak double bunk beds with ladders, guardrails, quilted navy/green bedding & soft rounded pillows directly matching `kjg_agr_project_render.jpg`!
   - **3F Study Suites & Quiet Study Lounge** (West/NW/South wings) + **3F Tiled Community Bathroom** stacked cleanly above 2F!
