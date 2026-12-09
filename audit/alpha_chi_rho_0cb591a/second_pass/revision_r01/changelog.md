# Second-Pass Rebuild Changelog — `revision_r01`
**Building:** Rank 107 — Alpha Chi Rho Fraternity, Alpha Phi Chapter ("The White House", 27 N. Russell St., SW corner of W. First St. & N. Russell St., West Lafayette, IN 47906; Purdue GIS `FID 775`, `BLDG_ABBR = SOACR`)
**Asset ID:** `massing_alpha_chi_rho_0cb591a`
**Asset Path:** `modular/buildings/massing_alpha_chi_rho_0cb591a.blend`
**Asset SHA-256:** `1214b5d594bdfd608fc92ac57e466ec4e3efbd2988802fea9155a338d7d0e66b`
**Builder Script:** `modular/buildings/build_massing_alpha_chi_rho_0cb591a_second_pass.py`
**Review Render & Audit Script:** `audit/massing_alpha_chi_rho_0cb591a/second_pass/render_axp_review.py`

---

## 1. Manifest & Reopen Audit Verification (`renders/inspection.json`)
- **Scene / Collection / Root Contract Preserved:** `Scene = Building_massing_alpha_chi_rho_0cb591a`, `Collection = Asset_massing_alpha_chi_rho_0cb591a`, `Root = AssetRoot_massing_alpha_chi_rho_0cb591a` at `(0, 0, 0)` in exact **campus world space (`identity`, meters)** aligned to the 14-vertex Purdue GIS `FID 775` footprint (`OX = -490.0, OY = -260.0, THETA = -0.006990 rad [-0.4005°]`).
- **Bounds:** `min = [-504.7248, -277.2256, -2.7500]`, `max = [-473.8804, -246.2279, 12.4600]` (`30.844 × 30.998 × 15.210 m`).
- **Objects & Geometry:** `48` total objects (`9` portable procedural PBR meshes [`57,201` polygons], `38` native invisible Cycles `AREA` lights, `1` root empty).
- **Zero Technical Defects:**
  - `stray_objects`: `0` (zero stray cameras or `Render_Setup` objects)
  - `bad_visible_lights`: `0 / 38` (`visible_camera = visible_glossy = visible_transmission = False`)
  - `unpacked_images`: `0` | `external_libraries`: `0`
  - `packed_images`: `6` self-contained RGBA graphics (`AXP_Addr27_Tex`, `AXP_BalconySign_Tex`, `AXP_Composite_Tex`, `AXP_CrestBanner_Tex`, `AXP_Monument_Tex`, `AXP_SuiteArt_Tex`)
  - **Exact 2D-Clipped Coplanar SAT (`<= 5.0 mm`, `>= 0.005 m²`, origin-centered):** **`0` diff-material overlaps**, **`0` cross-object same-material overlaps**
  - **4-Quadrant Exterior Glazing Audit:** **`0 / 81` blocked panes** (`100%` unobstructed views into/out of every window and glazed door)

---

## 2. Major Exterior Architecture Corrections Over First-Pass Massing
Grounded in **14 archived primary sources** (`audit/massing_alpha_chi_rho_0cb591a/second_pass/sources/`: `sv_01..sv_09` encircling rectilinear Street View photos including April 2026 leaf-off NE corner, `esri_z20_axp_aerial.jpg`, `esri_z20_footprint_overlay.jpg`, Purdue GIS `FID 775` JSON, Indiana LiDAR footprint `410090`, and 2018 5-ft 3DEP LiDAR NDHM `ndhm_heights_2018.json` from `in2018_29951885_12_ndhm.tif`):
1. **Corrected Full 3-Story + Basement Height & Massing (`9.75–10.35 m` eaves, `10.75–12.40 m` ridges):** Replaced the undersized 2-story (`6.2 m`) first-pass block with the verified 3-story Colonial Revival "White House" massing across all four architectural wings: Main E–W Colonial Block (`Z_eave = 9.85 m`, `Z_ridge = 11.65 m`), South 3-Story Wing (`Z_eave = 9.75 m`, `Z_ridge = 10.75 m`, hipped South end), 1-Story Flat-Roofed SW Courtyard Wing (`Z = 4.55 m`), and Raised West 3-Story Wing + Projecting Red-Brick Stair Tower (`Z_eave = 10.35 m`, `Z_ridge = 12.40 m` / tower gable `11.65 m`).
2. **Principal East Elevation (N. Russell St., `ext_01`, `ext_02`, `ext_03`, `ext_06`):**
   - Full-perimeter red-brown Purdue brick foundation water table (`Z = 0.00..0.65 m`) beneath crisp horizontal white clapboard siding (`AXP_Siding_White`).
   - Monumental 2-story 4-square-column white Colonial Revival East Portico (`Z_deck = 7.45 m`) with 1F white picket railings, 7-step concrete entry stair with wrought-iron handrails, brushed-silver `27` front door with sidelights, raised maroon `A X P` serif letters, deep Alpha Chi Rho garnet/maroon louvered shutters, full-width 3F rooftop balcony balustrade displaying the dark-garnet `ALPHA CHI RHO / EST. 1936` plaque, and triangular louvered apex attic vent.
   - South 3-Story Wing featuring 4 garnet-shuttered bays per floor, wrapping 2F/3F gray asphalt-shingled pent-eave overhang (`Z = 6.95 m`), authentic blank 1F South end wall + 2-bay F2/F3 South windows, and exterior black steel SW courtyard fire-escape staircase (`ext_07`).
3. **North Elevation (W. First St., `ext_03`, `ext_04`):**
   - NE red-brick & Indiana limestone `ALPHA CHI RHO` corner monument sign + continuous First St. low white retaining wall.
   - 1F 3-sided polygonal white bay window (plaster-lined inside the Formal Parlor) with basement glass-block window below, 1F gabled side entrance porch (twin white Tuscan columns, garnet door, concrete steps), stainless commercial kitchen make-up air/exhaust housing, and full-height stepped red-brick exterior North chimney (`Z = 12.15 m`) + main-ridge brick chimney.
4. **Iconic West Red-Brick Stair Tower & Recessed Corner Balconies (`ext_05`, `ext_07`, `ext_08`):**
   - Projecting 3-story variegated red-brown brick stair tower (`V00–V03`) accented by 4 horizontal Indiana limestone stringcourse bands, proud raised white **`☧` (Chi-Rho Labarum)** emblem, white pediment gable, and South rear grade exit door/steps with black iron railing.
   - Flanked on BOTH NW and SW corners by authentic open recessed 2F & 3F corner balconies with white corner structural posts, overhead boxed soffits, weathered cedar balustrades, and sliding glazed balcony doors.
   - Grounded organic evergreen foundation shrubs and white hydrangeas along the East portico and South wing foundation.

---

## 3. Complete 4-Level Walkable Furnished Interior (`int_01..int_12`, `plan_00..plan_03`)
100% illuminated by native invisible Cycles `AREA` lights (`0` external bounce hacks, `0` raw exterior brick exposed indoors, continuous wall baseboards, clear unobstructed windows):
- **Two Full-Height Code-Compliant Switchback Stairwells (`Basement -> 1F -> 2F -> 3F`):** Main Grand Stairwell (`st_main`) and West Brick Tower Stairwell (`st_west`), both featuring smooth monolithic sloped white-plaster waist soffits, oak treads, twin grounded mid-landing support columns, walnut/white guardrails, continuous cream plaster shaft lining (including the `Z = 0.326..0.644 m` foundation transition inside the West brick tower), and a **sealed continuous F3 plaster ceiling** (`int_09_f3_stair_landing.png`).
- **Basement (`Z = -2.45 m`, `int_10..int_12`, `plan_00_basement.png`):**
  - *Chapter Ritual Hall ("The Crow's Nest"):* Oriental runner rug, oak dais & walnut lectern, framed Alpha Chi Rho Crest Banner, 8 garnet-cushioned walnut chapter pews.
  - *Brother Billiards & Rec Lounge:* Deep emerald-felt pool table with pockets/balls, 3-shade billiard pendant, wall cue rack with 5 maple cues, framed Purdue Bell Tower art, and leather sectional lounge on an Oriental rug.
  - *West Commercial Laundry:* 6 front-loading commercial washers/dryers with recessed glass doors & control panels, twin oak folding tables with folded white & garnet linens.
- **First Floor (`Z = 0.65 m`, `int_01..int_04`, `plan_01_f1.png`):**
  - *Grand East Entry Foyer:* Checkerboard marble entry floor, oak planks, brass chandelier, walnut welcome console table with brass lamp & botanical urn beneath the framed Alpha Chi Rho Crest Banner, framed Chapter Composite photo board, and open views into the Parlor, Kitchen, and Grand Staircase.
  - *NE Formal Parlor & Library Lounge:* Plaster-lined 3-sided North bay window, flush segmented coffered ceiling beams, carved Colonial white & walnut fireplace with glowing hearth embers & Crest Banner, deep oxblood-garnet and hunter-green Chesterfield sofas, walnut coffee table, and illuminated North side vestibule.
  - *South Wing Formal Dining Hall:* 3 walnut banquet tables with garnet runners, 18 dining chairs, porcelain place settings, twin brass chandeliers, and South walnut buffet sideboard beneath framed Purdue Bell Tower art.
  - *Commercial Fraternity Kitchen:* Epoxy floor, subway-tile backsplash cleanly trimmed clear of the West doorway, 6-burner stainless commercial range with cast-iron grates/red knobs/oven doors & exhaust hood, true 3D punched hollow recessed double stainless commercial sink with 4 under-sink doors & pre-rinse sprayer, prep island, and twin reach-in refrigerators.
  - *SW Courtyard Study & West 1F Brother Lounge:* Dual study desks with emerald banker's lamps, stocked oak bookcases, Oriental rug, navy sofa, and walnut coffee table.
- **Second Floor (`Z = 3.75 m`, `int_05..int_07`, `plan_02_f2.png`):**
  - *East Portico Study Lounge:* Framed by the 3 pairs of sunlit portico windows; deep oxblood armchairs, coffee table, twin study desks, and stocked bookcases.
  - *2F Tiled Community Bathroom:* Unobstructed South courtyard windows, continuous subway-tile wainscot, 3-station granite/oak vanity with 3 true 3D hollow recessed porcelain basins, faucets, framed mirror & vanity bar, 2 tiled walk-in glass showers, and 3 floor-pilastered toilet stalls (middle stall door ajar inward with stainless pull).
  - *6 Subdivided Furnished Brother Suites:* Full partitions clear of windows, twin oak beds with garnet/navy duvets, study desks with banker's lamps, wardrobes, area rugs, and framed suite art.
- **Third Floor (`Z = 6.85 m`, `int_08..int_09`, `plan_03_f3.png`):**
  - *20-Bed Cold-Air Bunk Dormitory:* 10 solid oak double bunk beds (20 beds with mattresses, pillows & alternating garnet/navy duvets) lining the South Wing under dual ceiling luminaires.
  - *3F Portico Balcony Lounge, Stacked Lit 3F Community Bathroom & 3 West/North Brother Suites:* Connected via garnet-runnered corridors with code-compliant stairwell guardrails and full sealed ceiling lighting.

---

## 4. Review Render Inventory (`25` PNGs)
- **Exterior (`renders/` — 9 PNGs):** `ext_01_east_front_match.png` through `ext_09_roof_aerial_ortho.png` + `inspection.json`.
- **Interior (`renders_interior/` — 12 Eye-Level + 4 Floor-Plan Cutaways = 16 PNGs):** `int_01_f1_grand_foyer.png` through `int_12_bsmt_laundry.png`, `plan_00_basement.png`, `plan_01_f1.png`, `plan_02_f2.png`, `plan_03_f3.png`.
