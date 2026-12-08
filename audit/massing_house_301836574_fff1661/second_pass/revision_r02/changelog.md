# Phi Mu Fraternity — Delta Epsilon Chapter (`massing_house_301836574_fff1661`) — Second Pass `revision_r02` Changelog

- **Address:** 201 Waldron St, West Lafayette, IN 47906 (Purdue GIS `FID = 772`, `BLDG_ABBR = SOFM`, founded at Purdue 1929)
- **Asset:** `modular/buildings/massing_house_301836574_fff1661.blend`
- **Final SHA-256:** `2a6fae960bd3490fed611629e1611ea1f81d6156950179b72149504a2563232d`
- **Builder Script:** `modular/buildings/build_massing_house_301836574_fff1661_second_pass.py`
- **Verification Script & Report:** `audit/massing_house_301836574_fff1661/second_pass/verify_phimu.py` -> `audit/massing_house_301836574_fff1661/second_pass/revision_r02/verify_r02.json`
- **Render Set (28 PNGs):** `renders_exterior/` (10 neutral-daylight views) + `renders_interior/` (15 native-lit eye-level views matching all `review_r01` probes + 3 orthographic floor-plan cutaways `plan_f1..f3`)

## Reopened Verification Summary (`verify_r02.json`)
- **Scene / Collection / Root Contract:** Scene `Building_massing_house_301836574_fff1661`, Collection `Asset_massing_house_301836574_fff1661`, Root Empty `AssetRoot_massing_house_301836574_fff1661` at `(0, 0, 0)` (Campus World Space, `identity`).
- **Counts:** `67` objects (`13` procedural PBR meshes [`100,226` verts / `83,427` faces], `53` native invisible Cycles `AREA`/`POINT` lights, `1` root empty), `0` stray/leaked objects outside collection, `0` cameras.
- **Exact World Bounds (m):** `X = [-403.134, -374.425]`, `Y = [-116.764, -74.641]`, `Z = [0.000, 12.060]`.
- **Coplanar / Z-Fighting Audit (`<= 5.5 mm`, `area >= 0.005 m²`):**
  - `true_2d_diff_mat_sat_total`: **`0`**
  - `same_facing_zfighting_total`: **`28`** (reduced from `169` in `r01`, `-83%`)
- **Strict 4-Quadrant `0.45 m` Blocked Exterior Glazing Raycast:** **`0 / 157`** (reduced from `11 / 159` in `r01`).
- **Portability & Native Lighting:** `0 / 53` bad visible lights (`visible_camera = visible_glossy = visible_transmission = False` on every luminaire), `3` self-contained packed RGBA PNGs (`0` unpacked external images, `0` external libraries/fonts).

## Complete Resolution of All 5 `review_r01` Findings (`#221`)

### 1. `EXT-1` — Eliminate All 11 Blocked Exterior Glazing Panes & Fix Glazing Placement
- Upgraded `verify_phimu.py` to match `@verifier-1`'s strict 4-quadrant `0.45 m` blocked-glazing raycast across all opaque non-glass meshes, confirming **`0 / 157` blocked exterior panes**.
- **All 3 2F East Portico Windows:** Opened the 2F Portico Study & TV Lounge cleanly across `v = -12.25 .. -4.35`, moved the media credenza + 65" TV onto the solid North Lounge wall (`v = -4.45`), and kept all F2 bedroom beds, desks, and wardrobes strictly on solid interior partition walls (`F2_W1`, `F2_E1`, `F2_W2`, `F2_E2`, `F2_E3`, `F2_SW`, `F2_SE`, and all 7 North Wing suites).
- **2F South Chimney Breast Window:** Flush-mounted the center 2F South window (`-0.85 .. 0.25, z = 4.18 .. 5.60`) cleanly in the projecting brick chimney breast (`V_MS - 0.42 .. VI_MS`) flanked by chimney piers, brick sill breast, and brick header spandrel — zero brick backing behind glass.
- **2F NW Community Bath & Main Bath Windows:** Kept bathroom subway-tile wainscot strictly below exterior window sills (`<= 0.62 m`) and punched around both West and South windows (`F2_Main` West window `-1.00..0.25`; `F2_North` West window `10.10..11.45` and South notch window `-9.50..-8.35`).
- **All 10 Roof Dormers (7 East gable, 2 West gable, 4-window West shed dormer):** Punched actual roof slope openings (`build_punched_roof_slope`) and interior plaster ceiling openings (`build_f3_liner_slope`) with airtight interior white plaster alcoves and oak window sills so every single roof dormer transmits real daylight into the 3F Cold Dorm.

### 2. `EXT-2` — Architectural Exterior Fidelity (`sv_07`, `sv_08`, `sv_03`, `sv_04`)
- **South Gable (`ext_05`, `ext_06`):** Added twin white-framed triangular slatted attic gable louver vents flanking the South chimney cleanly under the white rake cornice and strictly above both 3F attic windows (`gw1`, `gw2`), with `gw2` cleanly clearing the sloped chimney shoulder and interior ceiling slope.
- **West Service & Mechanical Facades (`ext_07`, `ext_08`, `ext_09`):** Replaced solid boxes with slatted red brick-wall mechanical vents on the North Wing West wall, slatted dark condenser fan grilles + piping on the West kitchen mini-splits, and a smooth concentric spun-stainless rooftop mushroom kitchen exhaust ventilator on the West Addition flat roof.
- **SE Courtyard Secondary Door (`ext_03`, `ext_04`):** Replaced the flat slab with a detailed 6-panel Georgian exterior door with recessed rails/stiles, brass lever handle, threshold, and concrete entry step.
- **Landscaping (`ext_01..ext_07`):** Upgraded sparse foundation shrubs into lush, continuous dark-evergreen trimmed foundation hedge runs along East, North-Wing, South, and Monument planters.
- **Same-Material Cleanup:** Eliminated `141` same-material coplanar overlaps (`169 -> 28`) across dormer trim, cornice fascias, roof valleys, and wall joints.

### 3. `INT-1` — Open 3F Cold Dorm Dormers, Plastered South Gable & Smooth Stair Soffits
- **3F Cold Dorm (`int_11`, `int_15`, `plan_f3_cutaway`):**
  - Opened all 7 East gable dormers, 2 West gable dormers, and the continuous 4-window West shed dormer directly into the attic interior with airtight white plaster cheeks, ceilings, oak sills, and a sealed white-plaster lower apron beneath the West shed dormer.
  - Segmented both East and West knee walls (`z = 7.345` under sloped ceiling between dormers, `z = 7.21` under dormer oak sills) to completely eliminate all dark horizontal eave gaps, and pushed roof dormer cuts up-slope to `d_hi = 3.00` so zero dark shingle overhang ever intrudes into the dormer alcoves.
  - Added a punched warm-white interior plaster South gable liner cleanly framing both 3F South attic windows (`gw1`, `gw2`) with 4-sided white interior casings (zero raw brick indoors!).
- **Interior Window & Door Jambs:** Added complete 4-sided white interior window casings on every punched exterior window across all 3 levels so no raw red brick jambs are visible inside any room.
- **Stairwells (`int_01`, `int_10`):** Replaced sawtooth stepped undersides on both Main Georgian Switchback Staircase flights and North Fire Stair flights with continuous smooth sloped white plaster soffits.

### 4. `INT-2` — Complete Multi-Floor Program, Bathrooms & Door-Clear Suites
- **F1 SE Powder Room & Mudroom Vestibule (`int_13`, `plan_f1_cutaway`):** Partitioned and furnished the SE North-Wing quadrant (`u = 4.88..9.60`, `v = 7.92..11.72`) with ceramic tile floor, continuous subway-tile wainscot, twin white toilet stalls, double quartz vanity w/ brass pulls, polished-chrome gooseneck faucets, framed brass mirror, vanity light bar, and adjacent mudroom vestibule w/ coat bench & hooks.
- **F1 House Director Suite (`int_12`, `plan_f1_cutaway`):** Partitioned and furnished the NE North-Wing quadrant (`u = 4.88..UI_NE`, `v = 11.88..VI_NN`) with walnut executive desk, laptop, glowing emerald banker's lamp, twin guest chairs, rounded cream sofa w/ rose throw pillows, marble/brass coffee table, cream area rug, baseboards, and crown molding.
- **F2 Subdivided NE/SE East-Wing Suites (`int_14`, `plan_f2_cutaway`):** Subdivided the oversized East-Wing bowling alley at `v = 13.40` into two proportional 2-sister suites (`NW_SE` and `NW_NE`) with twin corridor doors.
- **F2 Sister Bedrooms (`int_09`, `int_14`, `plan_f2_cutaway`):** Furnished all 14 sister bedrooms with grounded 4-legged oak/blush/rose beds, nightstands w/ glowing lamps, desks w/ laptops & curved chairs, tall paneled wardrobes w/ brass pulls, framed `Φ M` quatrefoil wall art, brass door levers, and verified **100% clearance from every open door leaf swing and corridor doorway**.
- **F2 Bathrooms (`int_08`):** Upgraded with continuous subway-tile wainscot, glass-and-chrome shower enclosures w/ showerheads, valves, caddies & drains, double/triple vanities w/ curved chrome gooseneck faucets, brass framed mirrors, and LED light bars.

### 5. `INT-3` — Craftsmanship, Millwork & Commercial Kitchen Polish
- **Architectural Trim:** Added continuous white Georgian baseboards and F1 crown molding across public spaces, corridors, and suites.
- **Parlor & Lounge Furniture (`int_02`, `int_03`, `int_10`):** Rebuilt sofas with multi-ring smoothly beveled rounded cushions/armrests and square throw pillows; built a sweeping S-curve ebony **Baby Grand Piano** with propped lid, brass prop stick, gold cast-iron harp, music rack, bench, and 3-pedal lyre; rebuilt the Georgian fireplace with fluted pilasters, running-bond red-brick firebox, and brass-ball black-iron andirons.
- **Dining, Library & Chapter Hall (`int_04`, `int_06`, `int_07`):** Upgraded dining centerpieces to multi-stem pink carnation bouquets with green leaves; sculpted curved-back upholstered dining/chapter/study chairs; upgraded Study Library bookcases with vertical stiles, plinths, crown headers, and glowing arched emerald-glass banker's lamps.
- **Commercial Kitchen (`int_05`, `plan_f1_cutaway`):** Sealed the upper West-Addition South drywall gap up to `Z_WA_CLG = 3.63 m`; positioned the 6-burner stainless gas range, subway-tile backsplash, and canopy exhaust hood at `u = -9.32 .. -7.92` (cleanly clear of BOTH the North kitchen window `-9.45` AND the West-Main interior pier `-7.854`); upgraded West prep cabinets to framed recessed Shaker doors w/ dark toe-kick & brass bar pulls; upgraded the pre-rinse sink sprayer to a smooth curved polished-chrome gooseneck; upgraded the floor to commercial slip-resistant quarry epoxy tile.
