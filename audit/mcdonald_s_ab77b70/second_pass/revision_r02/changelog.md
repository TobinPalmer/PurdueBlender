# Second-Pass Revision r02 Changelog — Rank 101: McDonald's (`massing_mcdonald_s_ab77b70`)

- **Asset Path:** `modular/buildings/massing_mcdonald_s_ab77b70.blend`
- **Asset SHA-256:** `360a84ac5816ee0013fe552a93f85a9f27c2a272789c69502f46c9c0de208f51`
- **Automated Verification (`verify_report.json`):**
  - `34` objects (`6` meshes: `23,666` verts / `19,222` faces, `27` native invisible Cycles `AREA` lights, `1` root empty)
  - `0` stray objects, `0` cameras, `0 / 27` bad visible lights, `0` materialless meshes
  - `58` procedural PBR materials + **`10` self-contained packed RGBA display/signage textures** (`0` unpacked images, `0` external libraries)
  - **Strict `<= 6.0 mm` Shared-Basis SAT Coplanar Audit (NO bucket cap):** **`0` diff-material / `0` same-material** (down from `51 / 62` in `r01`!)
  - **Blocked Exterior Glazing:** **`0 / 64`**

## Resolutions to All 4 `review_r01` Findings (`#305`)

1. **`TECH-1` (SAT Coplanar Gate `51 / 62` -> `0 / 0` at `<= 6.0 mm`):**
   - Upgraded `render_mcdonalds_review.py` to match `@verifier-3`'s exact shared-basis center-relative triangle Sutherland-Hodgman SAT audit (`dist_tol = 6.0 mm`, `area_tol = 0.004 m²`, both diff-mat and same-mat, no bucket cap).
   - Built NW planter island as a hollow 4-sided yellow curbed border (`Z = 0.00..0.18`) surrounding a recessed dark mulch bed (`Z = 0.00..0.13`), with drive-thru canopy concrete pedestals starting cleanly on top (`Z = 0.135..0.22`).
   - Separated recessed downlight (`>= 10 mm`) and LED troffer (`>= 12 mm`) trim rings from LED diffuser lenses.
   - Shifted rooftop RTU #1 North (`V = 15.85`) cleanly clear of the Y-shaped roof walkway pads (`Z_ROOF_DECK + 0.014..0.028` vs RTU curbs `+0.004`).
   - Shifted kitchen troffer `LT_Kit_2` cleanly clear of the fry exhaust hood duct (`Z_CLG - 0.010`).
   - Made SE `2b` return jog, SE `2c` buff wall/pilasters/parapet caps, NW corrugated parapet fasciae, all interior partition T-junctions, restroom stall pilasters, front counter toe-kick, exterior service door jambs/thresholds, kitchen tile floor inlays (`Z_FLR + 0.008`), NW clearance gantry arm/upright, Golden Arches center cusps, and SE window bay dining tables (`tu = 5.00, 6.95, 8.90`) strictly disjoint -> **`0` diff-mat / `0` same-mat SAT at `<= 6.0 mm`**.

2. **`INT-1` (Ceiling Step-Back Holes, Floating Walk-In Cooler Shelves & Unframed Interior Doors):**
   - Sealed **BOTH** SE perimeter step-back interior corners (`U = 9.70..9.99, V = -1.62..-1.30` and `U = 15.92..16.21, V = 0.00..0.32`) with full `MCD_RoofTPO` / `MCD_ACTCeiling` slabs -> 100% airtight ceiling grid.
   - Grounded all 3 NW Walk-In Cooler/Freezer Metro shelving racks on **4 vertical stainless corner posts** (`Z_FLR + 0.015 .. 1.92`), stocked every shelf with varied commercial food crates/cartons, and added a ceiling-mounted commercial **stainless walk-in evaporator blower unit** with twin fan grilles & condensate line.
   - Added full **3-sided door jambs + dual-face overlap casings** to Men's & Women's Restrooms (eliminating the vertical hinge-side light crack in both `int_02` and restroom mirror reflections, plus stainless kickplates & dual-side chrome levers), Kitchen swing doors, Dry Storage/Office/Crew Break Room doorways, and Walk-In Cooler frames, plus continuous dark commercial cove baseboards throughout all back-of-house rooms.

3. **`INT-2` (Clear Acrylic Pastry Case, Articulated BOH Props & Dining TV/KVS/Sink/Drink Bar):**
   - Rebuilt the front-counter **McCafé Pastry Display Case** with crystal-clear low-roughness **`MCD_ClearAcrylic`** panes (`Roughness = 0.02`, `Transmission = 0.97`), chrome corner rails, 2 tiered stainless shelves, and visible domed golden muffins & chocolate-chip cookies.
   - Articulated **Crew Break Room** (4 lockers w/ recessed toe-kick, inset doors, top/bottom horizontal ventilation louvers, chrome handles & number plates; shaker-door break cabinet w/ solid-surface countertop; stainless commercial microwave w/ dark viewing glass, vertical chrome handle, keypad & glowing green LED clock) and **Manager's Office** (4-drawer filing cabinet w/ drawer fronts, chrome pulls & label frames; store drop safe w/ door plate, combination dial, lever & cash slot; aluminum-framed **`MCD_ScheduleBoard_Tex`** crew shift schedule whiteboard w/ marker tray).
   - Upgraded **`MCD_DiningTV_Tex`** to a styled Purdue Boilermaker Sports & Campus Weather broadcast graphic, added dedicated **`MCD_KVSOrder_Tex`** live order screen for the kitchen HLZ KVS monitor, rebuilt the **3-compartment commercial dish sink** with 3 real punched recessed stainless basins, drains & arched chrome gooseneck pre-rinse sprayer, added stainless drip-tray grates & dual cup/lid organizers to the **drink bar**, and replaced the blank cone with a folding A-frame **`CAUTION / WET FLOOR`** sign (`MCD_WetFloor_Tex`).

4. **`EXT-1` (Iconic McDonald's Golden Yellow, Articulated Service Doors & NW `9'-0"` Clearance Bar):**
   - Deepened and saturated `MCD_GoldArch`, `MCD_YellowAwning`, and `MCD_YellowCurb` under neutral AgX daylight (`bg = 0.16`) to rich iconic McDonald's Golden Yellow (eliminating pastel butter washout).
   - Articulated **BOTH** exterior utility/service doors (NE north step-back and SW drive-thru wall) with recessed 3-sided bronze frames, aluminum thresholds, embossed steel door panels, stainless kickplates, chrome levers/deadbolts, and overhead LED doorway wall-packs.
   - Mounted crisp packed **`MCD_ClearanceSign_Tex`** (`CLEARANCE 9'-0"` w/ black-yellow hazard chevrons) on both faces of the hanging NW drive-thru bumper bar suspended on chrome rods, and upgraded NW planter shrubs to higher-tessellation variegated evergreen clusters (`MCD_ShrubGreen` procedural leaf shading).
