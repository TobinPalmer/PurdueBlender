# University Street Parking Garage (PGU) — Second-Pass Revision `revision_r02`

- **Building:** Rank 79 — University Street Parking Garage (`PGU`, 201 N. University St, West Lafayette, IN 47907)
- **Stable ID:** `massing_university_street_parking_garage_pgu_be81bec`
- **Asset Path:** `modular/buildings/massing_university_street_parking_garage_pgu_be81bec.blend`
- **Asset SHA-256:** `0ab2aa32de1b64339e40615ff9b1b8c3f5ad0078f71d91889a4b33e6899f315d`
- **Manifest Contract:** `local_coordinates: true`, centered at `(0, 0, 0)`, `placement_origin_xy_m = [-303.865845, -72.763426]`, exact `-1.5816°` 35-vertex GIS footprint, Scene `Building_massing_university_street_parking_garage_pgu_be81bec`, Export Collection `Asset_massing_university_street_parking_garage_pgu_be81bec`
- **Reopened Hygiene & Exact 2D-Clipped SAT Verification (`inspection.json`, matching `@verifier-2`'s exact Sutherland-Hodgman `<= 5 mm` / `>= 0.005 m²` test):**
  - `110` objects (`6` portable procedural PBR meshes [`75,224` verts / `54,475` faces], `104` native invisible Cycles `AREA` lights)
  - `32` procedural PBR materials, `6` self-contained packed RGBA textures (`PGU_Packed_Clearance_Bar`, `PGU_Packed_Elevator_Dir`, `PGU_Packed_Garage_Name`, `PGU_Packed_Sign_Enter`, `PGU_Packed_Sign_Exit`, `PGU_Packed_Wayfinding`)
  - `0` stray objects, `0` cameras, `0 / 104` bad visible/glossy/transmission lights, `0` external images/libraries
  - Exact local bounds: `min = [-42.5273, -49.9147, 0.0000]`, `max = [41.4220, 48.0008, 20.8700]` (`83.9493 × 97.9155 × 20.8700 m`)
  - **`sat_diff_material_overlaps: 0`**, **`sat_same_material_overlaps: 0`** (down from `122` / `7` in `review_r01`!)

---

## Resolution of All 4 `review_r01` Findings (`#174`)

### 1. `EXT-1` — Corner Tower Junctions, Entry Canopies, Glazing Transparency & Brick Masonry Relief
- **Zero vertical air slits flanking SE & SW 45° corner towers (`ext_01`, `ext_03`, `plan_01`, `plan_02`):** Added 4 full-height solid red-brown brick corner return wings (`SE East`, `SE South`, `SW South`, `SW West`, `Z=0.00..Z_S_PARAPET-0.02`, topped w/ limestone coping `Z_S_PARAPET-0.02..Z_S_PARAPET+0.11` clear of adjacent pier caps) seamlessly fusing both 45°-rotated corner towers into the adjacent South, East & West brick corner piers.
- **Bold cantilevered ground pedestrian entry canopies (`ext_01`, `ext_03`):** Enlarged and articulated the twin dark-bronze cantilevered entry canopies flanking both SE & SW towers (`0.96 m` projection, `0.52 m` fascia thickness) with recessed warm LED soffit strips (`led_warm`).
- **Crystal-clear smoky dark-bronze tower glazing (`ext_01`, `ext_03`, `int_05`):** Rebuilt `PGU_Glass_Tower` using clear smoky dark-bronze `Transparent BSDF` + Fresnel-weighted `Glossy BSDF` (replacing milky diffuse alpha), clearly revealing the interior switchback stairs and dark-bronze steel railings behind realistic sky reflections.
- **Crisp running-bond brick mortar relief (`ext_01..ext_07`, `int_01`, `int_05`, `int_06`):** Enhanced `PGU_Brick_Purdue` with stronger variegated kiln red-brown color contrast, sharper mortar grooves (`Scale=2.6`, `Mortar Size=0.013`), and stronger normal bump relief (`Strength=0.34`, `Distance=0.012`) so sunlit piers, mid-building cores, and North stair towers show crisp masonry depth with zero flat washout.

### 2. `INT-1` — SE/SW Corner Staircase Waist Soffits & Code-Compliant Dense Balusters
- **100% smooth continuous sloped stair waist soffits (`int_05_se_corner_glass_stair.png`):** Deepened `tramp` sloped concrete waist slabs on both lower and upper corner flights to `0.28 m` and raised individual step undersides (`zs - rise + 0.04`) strictly inside the sloped waist, completely eliminating all zig-zag sawtooth step undersides.
- **Dense code-compliant vertical balusters & unobstructed lobby (`int_04`, `int_05`):** Replaced wide sparse pickets with **26 dense vertical steel balusters (`<= 0.105 m` spacing)** + sloped bottom shoe rails along both flights, added a horizontal mid-landing open-edge guardrail with dense balusters, and confirmed `int_04_se_glazed_elevator_lobby.png` has a completely unobstructed framing of the twin brushed-stainless elevators, glowing hall lanterns, call station, and `PGU ELEVATOR LOBBY` directory plaque.

### 3. `INT-2` — NE/NW Brick Stairwell Walkability, Handrails, Joinery & Full-Shaft Lighting
- **Clean handrail joinery & code-compliant wall + center rails (`int_06_ne_brick_stairwell.png`):** Rebuilt `add_switchback_stair` with lengthened ~37° gentle stair runs (`v_f0 = v0 + 0.90`, `v_f1 = v1 - 0.90`), **22 dense vertical steel balusters (`<= 0.095 m` spacing)** terminating cleanly inside the sloped top handrails, flush solid turn-bridge caps joining Flight 1 & Flight 2 newel posts (zero protruding pickets, zero dark corner notches), continuous wall-mounted steel handrails with wall brackets along both outer brick walls, and a topmost-floor cross guardrail enclosing the unused Flight 1 well without blocking walkable intermediate flights.
- **Full-shaft warm brick illumination (`int_06_ne_brick_stairwell.png`):** Added physical LED wall sconces at BOTH mid-landings and upper-landings paired with full-height invisible native Cycles `AREA` lights spaced every `~1.5 m` (`Z=1.9..15.8 m`) in both NW & NE shafts, turning the former pitch-black pit into a brightly illuminated warm running-bond brick stairwell.

### 4. `TECH-1` — Exact 2D-Clipped SAT Overlaps Reduced `122 / 7 -> 0 / 0`
- Upgraded `audit/massing_university_street_parking_garage_pgu_be81bec/second_pass/render_pgu_review.py` to run `@verifier-2`'s exact Sutherland-Hodgman `poly_2d_clip_area` check (`abs(d1 - d2) <= 0.005`, `area >= 0.005 m²`).
- Resolved every horizontal and vertical coplanar overlap: dropped fluted precast and North concrete spandrel bottoms `20 mm` below slab soffits (`Z_S[li] - 0.30` drip lip); set `face_mats={"top": None}` on ceiling girders and double-tee ribs flush against slab soffits; raised corner terrazzo lobby tops to `z_fl + 0.010` (`10 mm` above structural deck); tucked brick expansion-joint cheek walls and corner return wings `20 mm` below adjacent pier limestone caps; inset the North L5/L6 roof step wall (`v = 8.92..43.92`, `Z_NE_PARAPET - 0.01`); offset stair upper landings (`zb + 0.022`), stair step undersides (`+28 mm`), and balusters clear of deck slab edges (`v = 44.20`); and bounded North roof parking stripes cleanly between the NW & NE stair towers (`u = -30.2..+28.8`).
- Verified `sat_diff_material_overlaps: 0` and `sat_same_material_overlaps: 0` on the final reopened `.blend`.

---

## Visual Inspection Summary (`revision_r02/renders/` — All 18 Cycles Views)
- **8 Exterior & Aerial Views (`ext_01..ext_08`):** Zero vertical air slits flanking SE or SW towers; clear dark-bronze smoky tower glazing revealing interior stairs; bold cantilevered entry canopies; rich running-bond brick mortar relief; clean fluted precast spandrels, `ENTER ↓ Clearance 7'-2"` / `EXIT` portals, mid-building brick expansion cores, 5/6-level stepped North dark elastomeric roof, and light-concrete South roof.
- **8 Native-Lit Interior & Roof Views (`int_01..int_08`):** Crisp South entry gates (`int_01`), L2 South & North parking aisles with double-tee soffits and LED fixtures (`int_02`, `int_07`), central dual vehicular ramps (`int_03`), unobstructed SE terrazzo elevator lobby (`int_04`), smooth-soffit SE glass corner stair with dense balusters (`int_05`), brightly lit walkable NE brick stairwell with flush handrails and wall-mounted descent rail (`int_06`), and eye-level L5/L6 roof deck with dual-head light poles (`int_08`).
- **2 Bisected Floor-Plan Cutaways (`plan_01`, `plan_02`):** Verified airtight corner tower returns, clean drive aisles, ADA bays, gate islands, central ramps, and stair/elevator circulation across L1 and L2.
