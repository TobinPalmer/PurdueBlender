# Exterior Discrepancy Checklist — Glenwood Cooperative (`massing_house_301841249_f827941`, Rank #64)

**Compared baseline asset:** `modular/buildings/massing_house_301841249_f827941.blend`  
**Verified SHA-256:** `d0b2fa56be3b5db1352eddc202b83204012cf18c21b3ce3db9866e793e0e6319` (1 mesh object `House_301841249`, 17,364 verts, 15,735 faces, built by `audit/glenwood_fid794/build_glenwood.py`, baseline renders in `audit/glenwood_fid794/fresh_open_*.png`).

Ranked by visual & rubric severity (`Windows & openings` 3.0 · `Signature architecture` 2.5 · `Proportions, massing & roof` 2.0 · `Materials & colour` 1.5 · `Consistency across views` 1.0):

## 1. Critical Compass Inversion (180° Flipped Front/Rear Architecture)
- **Baseline defect (`build_glenwood.py` L103–173, `fresh_open_exterior.png`, `fresh_open_top.png`):** All front windows, dormers, and the entrance portico were placed on **`ymax` (North, `Y ≈ 231.5 m`, facing the rear parking lot)**, extending out to `Y = 238.16 m` into the parking lot, while **`ymin` (South, `Y ≈ 221.0 m`, facing W. 5th Street) is a 100% blank windowless wall**!
- **Real-building truth (`GLEN-SV-S26`, `GLEN-SV-NE26`, `GLEN-ORT-23`):** The principal colonnaded/porticoed facade faces **South (`ymin`, W. 5th St, normal azimuth `181.7°`)**. The North (`ymax`) elevation faces the asphalt/gravel parking lot shared toward Alpha Xi Delta and has no portico.

## 2. Wrong Massing & Roof Form (Full-Height Extrusion + Gable Roof vs. Hip Roof + 1-Story East Sunroom)
- **Baseline defect (`build_glenwood.py` L78–96):** Extrudes all 8 GIS vertices (`v0..v7`, including the East wing) uniformly to 2 stories (`wall_h = 6.35 m`) under a single end-gabled roof (`ridge = 9.15 m`) with flat white gable triangles at West and East ends.
- **Real-building truth (`GLEN-LIDAR-18`, `GLEN-ORT-23`, `GLEN-SV-S26`, `GLEN-SV-NE26`):**
  1. **Main 2.5-story block (`v0–v1–v2–v3`, `25.910 m × 9.690 m`)** carries a **4-sided hipped roof** (`eave z = 6.49 m` at `0.42–0.55 m` overhang, `ridge z = 10.02 m` from `u = 5.0 m` to `21.0 m`, S/N slope `33.2°`, E/W hip slope `~31°`) — **no main gable ends**.
  2. **East stepped projection (`v4–v5–v6–v7`, `2.82 m E–W × 7.675 m N–S`)** is a **1-story hipped sunroom wing** (`eave z = 3.40 m`, sloping up on N, E, and S to `z = 4.40 m` against the 2F East wall), exposing the upper 2nd-story East main wall above it.

## 3. Wrong Front Entrance Portico Era, Scale, Position & Approach
- **Baseline defect (`build_glenwood.py` L147–173):** Models a giant **2-story-tall (`z = 0..7.55 m`, 5.65 m columns) centered portico** (`facade_x` midpoint) with a huge purple `Glenwood` billboard above the 2nd-floor windows and wide white steps projecting `6.7 m` outward.
- **Real-building truth (`GLEN-SV-S26`, `GLEN-PERMIT-24`, `GLEN-WEEBLY-S1/S2`):**
  - Positioned **off-center in the east half** of the South wall (`center u = 20.0 m` of `25.91 m`, columns at `u = 18.69 m` and `21.45 m`).
  - Strictly **1-story scale** (`concrete deck z ≈ 0.59 m`, round white Tuscan columns to `eave z ≈ 3.60 m`, `gable peak z ≈ 4.74 m`, projecting `~1.95 m` south of `v = 0`).
  - **Current post-Aug-2024 state (`GLEN-SV-S26`)** replaces the old curved sign canopy with a **shingled triangular gable roof over a curved barrel-arched white soffit ceiling** (with recessed center downlight, no purple sign plaque).
  - Recessed white **9-lite over 2-panel door** flanked by **half-glass paneled sidelights** and **3-part transom**, `5 0 3` vertical numbers on west pilaster, carriage lantern to left, black iron picket handrails.

## 4. Wrong Dormer Families & Missing North / West Dormers
- **Baseline defect (`build_glenwood.py` L133–145):** Places 3 identical pitched-top single-window dormers on the North slope and 0 dormers on South/West.
- **Real-building truth (`GLEN-SV-S26`, `GLEN-SV-NE26`, `AXD-SV-SW26/NW26`, `GLEN-LIDAR-18`, `GLEN-ORT-23`):**
  - **South roof slope (`3` dormers of `2` distinct types):**
    - **2 narrow barrel-arched eyebrow dormers** at `u = 7.25 m` and `u = 19.75 m` (`width ~1.45 m`, curved white arched crown molding, round-headed multi-pane upper sash over 1-light lower sash, no shutters, crest `z ≈ 8.75 m`).
    - **1 wide central shed/box dormer** at `u = 10.80..16.40 m` (`width 5.60 m`, front wall `v ≈ 0.25 m`, eave `z = 9.03 m`, **2 double-hung 1/1 windows each flanked by black shutters**).
  - **North roof slope:** **1 continuous `15.80 m` wide shed dormer** (`u = 5.20..21.00 m`, front wall `v ≈ 9.45 m`, eave `z = 8.89 m`, `13.6°` shed roof to `z = 10.02 m` ridge) with **6 unshuttered 1/1 windows in 3 pairs (`2 + 2 + 2`)**.
  - **West hip slope:** **1 hipped attic dormer** flush with the West wall (`u = 0.0 m, v = 2.6..6.7 m, eave z = 8.70 m`) serving the **black steel fire escape**.

## 5. Wrong Window Schedules, Proportions & Shutter Distribution Across All 4 Faces
- **Baseline defect (`build_glenwood.py` L118–132):** Places a uniform `7 × 2` grid of square shuttered windows on North, `0` on South, and a `3 × 2` unshuttered grid on West and East (including on the 2-story extruded East wing).
- **Real-building truth:**
  - **South (`v = 0`):** **6 vertical bays** (`u ≈ 2.65, 7.73, 10.89, 15.48, 19.75, 23.49 m`). 2F has `1` paired sash (`S2-1`) + `5` single 1/1 sashes (`S2-2..S2-6`), all with black louvered shutters. 1F has `S1-1` shuttered unit + **4 wide tripartite `[1/1|1/1|1/1]` windows (`S1-2..S1-5`)** with black shutters (`S1-2` and `S1-3` shutters touch edge-to-edge) + entry bay at column 5 + 1 basement hopper window below `S1-5`.
  - **North (`v = 9.69 m`):** **Zero shutters** anywhere on North! 2F has `~6` single 1/1 windows; 1F has `2` wide tripartite windows at the east end (`N1-1, N1-2`), single windows westward, and `1` bracketed-canopy rear door (`u ≈ 9.8 m`).
  - **East (`u = 25.91 m` / `28.73 m`):** 1F sunroom has `1` shuttered 2-light window on South return, `2` wide multi-light bands on East face, `1` paired window on North return; 2F main East wall has **2 wide shuttered 1/1 windows** flanking the central brick chimney breast.
  - **West (`u = 0.0 m`):** No shutters visible; 2F north bay has `1` single 1/1 window; 3F dormer opens onto the **black steel external fire escape** (`X-braced balcony + stairs`).

## 6. Missing Dual Brick Chimneys, East Glenwood Crest & Site Appurtenances
- **Baseline defect:** Zero chimneys, zero East wall crest, zero West fire escape, roof color too blue (`(0.07, 0.075, 0.08)` rendered slate-blue under blue sky).
- **Real-building truth:**
  - **Chimney A (Interior Ridge):** Red-brown brick stack at `u ≈ 18.05 m, v ≈ 5.40 m`, rising to `z = 11.03 m`.
  - **Chimney B (East Wall):** Wide 2F red-brown brick chimney breast (`v ≈ 3.8..5.6 m` at `u = 25.91 m`) displaying the **white-bordered purple inverted-triangle Glenwood crest (`▼`)**, narrowing above the eave to a brick stack (`top z = 10.85 m`).
  - **Roof material:** Neutral weathered charcoal-brown asphalt shingles (avoid blue tint).
## 7. Interior Layout, Slab Elevations & Through-Glazing Discrepancies (`interior_layout.md`)
- **Baseline defect (`build_glenwood.py` L300–334):**
  - Places `Schematic_Ground_Floor` at `z = 0.22 m` (`0.40 m` below the real `z = 0.62 m` front entry threshold), `Schematic_Second_Floor` at `z = 3.28 m` **extruded into the 1-story East sunroom wing (`u = 25.91..28.73 m`, clipping its `3.40 m` eave!)**, **zero `3F` attic floor slab** (leaving hollow roof voids behind all 11 dormer windows), generic floating cube partitions/beds without ceilings or doors, and zero window curtains/blinds.
- **Real-building truth (`interior_layout.md`, `GLEN-WEEBLY-INT1..INT4`, `GLEN-DEBRIS-*`):**
  - **Floor slabs:** `1F` at **`z = +0.62 m`** (ceil `+3.22 m` main / `+3.15 m` sunroom), `2F` at **`z = +3.52 m`** (ceil `+6.18 m`, **main block `u = 0.00..25.91 m` only**), `3F` Cold-Air Dorm at **`z = +6.46 m`** (collar ceil `+8.82 m`), and **nothing below `Z = 0.00 m`** (`sp_render.py` ground constraint).
  - **Signature `1F` rooms:** East Formal Living Room (`u = 21.20..25.91 m`: Chimney B painted-brick fireplace, white fluted mantel, round wood clock, **symmetric twin white 15-lite French doors** into the East Sunroom with inlaid crest tile floor, dark walnut floor, dove-gray walls, white crown), Entrance Foyer & `~1.35 m` Colonial Staircase (`u = 17.60..21.20 m`: dark newel/rail, white square balusters), Communal Dining Hall (`u = 5.60..17.60 m` along `S1-2..S1-4`), and NW Commercial Kitchen (`stainless dish sink & sprayer`).
  - **Through-glazing details:** Parted white sheer curtains in `1F` tripartite & sunroom windows, clear foyer sightline through the 9-lite front door, and varied white horizontal blinds in `2F` study suites and `3F` Cold-Air Dorm windows.
