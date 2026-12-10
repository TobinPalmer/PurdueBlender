# R134 Martin C. Jischke Hall of Biomedical Engineering (`MJIS`) — `revision_r02` Changelog

**Target Blend:** `modular/buildings/massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a.blend`  
**Verified SHA-256:** `875dead8d014f90447e3e8f8fe38f06a0c60e2753bfa1e4ad6a5ec6378e35a2d` (`13,010,887` bytes)  
**Audit Parity:** Exact verifier-parity suite (`revision_r02/verify_and_render.py`) matching `review_r01/inspect_and_render.py` verbatim on strict 3-category same-facing SAT (`4 mm` & `6 mm`, `dot >= 0.995`, `>= 0.1 cm²`), symmetric BFS floating (`18 mm` & `25 mm`, `ground_z = 0.12 m`), centroid-referenced inverted closed shells, non-manifold edges, mirrored UVs, forensic LED-vs-column/utility-drop collisions, blocked glazing, and direct sky leaks.

---

## Fresh-Open Technical Audit Comparison (`review_r01` -> `revision_r02`)

| Forensic Metric | `review_r01` | `revision_r02` | Status |
|---|---:|---:|---|
| Strict 3-Cat Same-Facing SAT (`4 mm`) | `4,900+` | **`0 / 0 / 0 (0)`** | PASS |
| Strict 3-Cat Same-Facing SAT (`6 mm`) | `5,103` | **`0 / 0 / 0 (0)`** | PASS |
| Symmetric BFS Floating (`18 mm`) | `26` | **`0`** | PASS |
| Symmetric BFS Floating (`25 mm`) | `2` | **`0`** | PASS |
| LED-vs-Column / Utility-Drop Collisions | `26` | **`0`** | PASS |
| Inverted Closed Shells | `0` | **`0`** | PASS |
| Non-Manifold Edges | `0` | **`0`** | PASS |
| Mirrored Signage / Artwork UVs | `0` | **`0`** | PASS |
| Blocked Exterior Glazing | `0` | **`0`** | PASS |
| Direct Sky Leaks | `0` | **`0`** | PASS |
| Packed RGBA Textures (portable paths) | `14 / 14` | **`15 / 15`** | PASS |
| Fresh Post-Save Cycles Metal Renders (`stale`) | `23` | **`29 (stale: 0)`** | PASS |

---

## Resolution of All 6 `review_r01` Findings (`R01-F01`–`R01-F06`)

1. **`R01-F01` [Critical — 4mm/6mm Coplanar SAT & Floating Monitors/Panels]:**
   - Eliminated **all `5,103` same-facing coplanar overlaps** (`sat_4mm = 0/0/0`, `sat_6mm = 0/0/0`) across wall corners, curtain wall junctions, partition T-junctions, slab/roof intersections, restroom fixtures, stair newels, faucets, signage, and curved-shell chairs.
   - Grounded **all `26` (`18 mm`) / `2` (`25 mm`) floating shells** (`floating_18mm = 0`, `floating_25mm = 0`): centered monitor stands strictly inside bezel footprints (`<= 4 mm` contact) across all offices, reception desk, wet-lab islands, and write-up bullpens; connected glazed stairwell push bars and curved-shell chair backrests via brushed-chrome rear spine brackets.

2. **`R01-F02` [Critical — All 4 Exterior Envelope Holes Sealed]:**
   - **West Main Entry Colonnade (`probe_ext_01_west_entry_sealed.png`):** Sealed the SW Pavilion North return solidly, added the full-height metal-panel/drywall South loggia enclosure wall (`(8.12, 17.15)->(12.20, 17.50)`), and extended the overhead West Entry soffit ceiling (`y = 17.16..23.95`) cleanly to eliminate both the gaping loggia hole and corner shadow pocket.
   - **NW Brick Blade Fin & Glass Box (`probe_ext_02_nw_blade_sealed.png`):** Routed `BLDG_ENVELOPE_XY` strictly inside the NW brick fin (`(8.18, 48.35) -> (4.35, 48.35)`), erasing all 4 protruding white floor-slab tabs; added the full-height NW SW corner closure pier (`x = 3.87..4.24, y = 48.368..48.92, Z = 0.00..17.54 m`) and extended the NW brick fin to `x = 6.98, y = 48.20` for a 100% airtight corner seam.
   - **South Expansion-Joint Slot (`probe_ext_03_se_wing_wide_windows.png`):** Added solid spandrel backing behind all 3 floor/roof slab zones (`Z = 4.38..5.08`, `8.68..10.34`, `13.98..15.62 m`), sealing the dark slab slits.
   - **East Wet-Lab Sky Slit (`probe_int_01_wetlab_leds_clear.png`):** Reduced `e_ne` `trim_a` from `0.38 m` to `0.01 m` and trimmed the adjacent `e_sl` step-out wall to butt cleanly against its interior face, sealing the vertical daylight crack with zero corner SAT.

3. **`R01-F03` [High — Exterior Foliage, Wide Paired 2×2 South Windows, Articulated NW Roll-Up Doors]:**
   - Replaced all faceted icosphere shrubs and cone spruces with `add_organic_bush` (grounded woody crowns + 18 smooth-shaded angled ruffled leaf-spray clusters in varied foliage greens) and `add_layered_spruce` (grounded bark trunk + 6 stacked radial needle-bough whorls + spire tip).
   - Widened all 7 bays of the 2006 South elevation to authentic `2.16 m` paired `2×2` punched windows (`Z = 6.35..9.05` / `11.20..13.90 m`) and the 2019 Innovation Wing South bays 1–3 to `2.10 m` paired `2×2` windows (+ `1.04 m` `1×2` bay 4) matching `COMMONS-2019-SW` (`probe_ext_03_se_wing_wide_windows.png`, `ext_01`, `ext_03`).
   - Articulated the twin NW loading-dock roll-up doors (`ext_05_nw_service_court.png`) with perimeter steel channel jambs & lintel headers, bottom rubber weather-seals, 7 ribbed horizontal sectional slats, dual vision-lite panes in panel #5, and sealed canopy parapet coping (`Z = 6.508..6.76 m`).

4. **`R01-F04` [Critical — Zero LED-vs-Column / Utility-Drop Collisions]:**
   - Reduced forensic collisions from **`26` -> `0`**: shifted the F1 SE Lobby linear LED north to `y = 9.75 m` (clear of structural columns at `y = 8.80 m`, `int_01`); routed twin parallel work-aisle LED bars flanking every F1–F3 Main Wing wet-lab island (`ly_lab ± 0.85 m`); and routed F2–F3 Innovation Wing wet-lab LED bars down open work aisles (`x = 59.8, 66.8, 74.0 m`, completely clear of ceiling utility drops at `63.0, 70.5, 77.5 m`, `probe_int_01_wetlab_leds_clear.png`, `int_08`).

5. **`R01-F05` [High — Stair Circulation & Safety, Enclosed MJIS 2001/3001, Lit/Furnished Cores, F1 SE Lobby Fidelity]:**
   - Shortened the F2 & F3 SW glazed feature stairwell North glass guardrail to `(21.85, 7.84)->(26.65, 7.84)` opening a full `1.75 m` unobstructed West walk-in entry, added full glass-and-stainless mid-landing safety guardrails on all 3 exposed landing edges, and added outer sloped handrails + mid safety rails on both flights (`probe_int_02_sw_stair_open_entry.png`, `int_09`).
   - Enclosed **MJIS 2001** (F2) and **MJIS 3001** (F3) with full-height honey-walnut & architectural glass corridor walls (`x = 13.60 m`) and North glazed partitions (`y = 15.00 m`) with open doorways (`int_12_f3_mjis3001_boardroom.png`).
   - Built out & brightly illuminated ALL previously dark/empty cores across all 3 floors (`int_cut_01..03`, `41` invisible Cycles AREA lights): **NW Bioinstrumentation Prototyping Shop** (steel workbenches, task chairs, LED bars), **NE Cryo-Freezer & Autoclave Support Core** (4 upright `-80°C` ultra-low freezers, autoclave bank, prep counter, LED bars), **2006 South Brick Fire Stairwell**, and **Courtyard Connector Commons** (navy carpet, twin round collaboration tables, curved shell chairs, LED bars).
   - Upgraded the F1 SE Lobby slate stairwell doorway (`x = 80.60, y = 8.0..9.4 m`) to a glazed brushed-aluminum exit door with push bar and added the potted architectural Sansevieria snake plant beside the slate wall matching `EDUSNAP-04` (`int_01_f1_se_lobby_vestibule.png`).

6. **`R01-F06` [High — Tiled Restrooms, Drywall Interior Window Jambs, Curved 4-Leg Chairs, Clustered Rosette Succulents]:**
   - Added 15th packed RGBA texture `restroom_tile.png` (`300×300 mm` warm-grey ceramic porcelain tile grid with mortar grout lines) across restroom floors and `1.35 m` tiled wainscot walls; upgraded restrooms (`probe_int_03_f2_restroom_tiled.png`, `int_10_f2_restroom_stalls.png`) with recessed `2×4` glowing ceiling troffers, curved chrome gooseneck faucets, wall-mounted soap dispensers, 3 commercial wall-hung contoured porcelain urinals with chrome Sloan flushometers & walnut privacy modesty screens, high-speed stainless hand dryer, recessed stainless paper-towel dispenser & waste bin, proud barrel hinges, vertical pulls, occupancy slide-bolt latches, 24-seg contoured toilets, and ADA grab bars.
   - Added warm-drywall interior window reveal liners (jambs, head, white interior windowsill) inside `add_punched_window` and warm-drywall interior faces on South piers, SE blade fin, and SW pylon (retaining the photo-authentic exposed red-brick East pier in F2/F3 SE Lounges).
   - Replaced blocky collaboration seating with `add_curved_shell_chair` (4 chrome legs, smooth convex seat cushion, curved 3-segment wrap-around white shell backrest with chrome rear spine bracket) and upgraded table succulent planters to tilted radiating botanical rosette clusters (`int_01`, `int_06`, `int_11`, `int_12`).
