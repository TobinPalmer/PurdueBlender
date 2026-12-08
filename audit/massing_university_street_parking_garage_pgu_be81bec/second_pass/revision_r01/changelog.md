# Second-Pass Revision `revision_r01` Changelog — University Street Parking Garage (PGU)

- **Building:** University Street Parking Garage (PGU, 201 N. University St, West Lafayette, IN 47907)
- **Stable ID:** `massing_university_street_parking_garage_pgu_be81bec`
- **Asset Path:** `modular/buildings/massing_university_street_parking_garage_pgu_be81bec.blend`
- **Asset SHA-256:** `f5c8a22cce7673bd07723ae546226ad4ee72c755a2df0ac6c5be44c442dd2f38`
- **Scene / Export Collection:** `Building_massing_university_street_parking_garage_pgu_be81bec` / `Asset_massing_university_street_parking_garage_pgu_be81bec`
- **Coordinate System:** `local_coordinates = true` centered at `(0, 0, 0)` in local meters (exact building axis `-1.5816°`, `placement_origin_xy_m = [-303.865845, -72.763426]`).
- **Reopened Hygiene & Exact SAT Audit (`inspection.json`):**
  - `100` objects (`6` portable procedural PBR meshes [`69,264` verts / `50,135` faces] + `94` native invisible Cycles `AREA` lights)
  - `0` stray/leaked objects, `0` cameras, **`0` bad visible lights** (`visible_camera=visible_glossy=visible_transmission=False` on all `94`)
  - `6` self-contained packed RGBA signage graphics (`PGU_Packed_Clearance_Bar`, `PGU_Packed_Elevator_Dir`, `PGU_Packed_Garage_Name`, `PGU_Packed_Sign_Enter`, `PGU_Packed_Sign_Exit`, `PGU_Packed_Wayfinding`), `0` external images, `0` external libraries
  - Exact bounds: `X=[-42.5273, 41.4220]`, `Y=[-49.9147, 48.0008]`, `Z=[0.0000, 20.8700]` m (`83.95 × 97.92 × 20.87 m`)
  - **`0` true-2D diff-material AND `0` same-material SAT coplanar overlaps** (`sat_diff_material_overlaps: 0, sat_same_material_overlaps: 0` at `area >= 0.005 m²`, `dot >= 0.998`, `dist <= 0.004 m`, `eps = 0.006 m`).

---

## Key Architectural & Interior Deliverables (`revision_r01`)

### 1. Faithful Two-Phase Exterior (Reconciled w/ 16 Street View Photos + Indiana GIO 6-in Orthophoto)
- **South Half (`v = -46.20..+2.35`, 5 levels L1–L5 light-concrete open roof at `Z = 12.20 m`, parapet `13.36 m`):** 6 equal bays on South (2nd St) + 3 bays each on East (University St) & West (Russell St) divided by full-height Purdue red-brown brick structural piers w/ buff Indiana limestone pier caps, spanning **4 horizontal warm sand-beige precast concrete spandrel bands** with modeled **upper vertical fluted frieze grooves** (`sv_01..sv_06`, `sv_16`).
- **Mid-Building Brick Expansion-Joint Cores (`sv_07`, `sv_15`):** Recessed full-height solid red-brown brick masonry cores on East (`v = 2.24..8.86`) and West (`v = 2.36..8.88`) bridging the South and North garage phases.
- **North Half (`v = +8.88..+44.25`, 5-to-6 split-level decks w/ dark charcoal elastomeric roof):** Matches the exact stepped silhouette in `sv_08`, `sv_09`, `sv_13` & `indiana_current_ortho_pgu.jpg` — NW roof at `Z = 12.20 m` (4 spandrel bands) stepping up 1 full tier to the NE roof at `Z = 14.95 m` (5 spandrel bands, parapet `16.05 m`), flanked on 3rd Street by **two tall solid rectangular red-brown brick stair towers** (`NW` `16.40 m` & `NE` `17.85 m`) framing **9 bays of raw exposed buff-gray structural precast concrete columns and spandrels** (`sv_09..sv_12`).
- **SE & SW 45°-Rotated Glazed Brick Corner Stair/Elevator Towers (`sv_01`, `sv_04`, `sv_05`):** Project diagonally at 45° with 45°-chamfered garage slabs cleanly clear of the 3-bay full-height smoky dark-bronze glass curtain wall, solid brick flanking piers, dark-bronze pyramidal rooftop penthouse caps (`Z = 17.65 m`), twin cantilevered ground entry canopies, and low polygonal red-brick corner planters w/ limestone copings and layered organic foliage tufts.
- **Verified Vehicular Portals & Signage (`sv_02`, `sv_08`, `sv_14`):** Illuminated `ENTER ↓ CLEARANCE 7'-2"` & `EXIT` packed signage, hanging black-and-yellow `CLEARANCE 7'-2"` overhead bars, and Purdue `UNIVERSITY ST. GARAGE (PGU)` monument plaque across South (2nd St), East (University St), and West (Russell St) portals.

### 2. Complete Walkable & Driveable Multi-Level Parking Interior (`100% Native Illumination`)
- **All 5 South Decks + 5/6 North Split-Level Decks:** Linked by continuous twin side-by-side sloped concrete vehicular ramps (UP & DOWN separated by concrete median w/ wall-mounted LED strips) plus the L5 NW → L6 NE roof transfer ramp (`int_03`, `plan_01`, `plan_02`).
- **Structural Ceiling & Column Craft (`int_02`, `int_07`):** Ribbed precast double-tee concrete ceilings, deep inverted-T concrete girders, structural columns with painted safety-yellow protective lower bases, Purdue `LEVEL 2 // PGU` column wayfinding plaques, and overhead vapor-tight linear LED strip fixtures.
- **Traffic Markings & Entry Gate Infrastructure (`int_01`, `int_02`, `plan_01..02`):** Crisp angled white parking stalls & blue-and-white ADA accessible stalls near elevator lobbies (`+6 mm` offset, zero Z-fighting), precast concrete wheel stops, white directional drive-aisle arrows, concrete gate islands, yellow safety bollards, automated Purdue Gold permit/ticket kiosks, and striped red/white barrier gate arms at all 3 vehicular portals.
- **Glazed SE & SW Elevator Lobbies + 4 Switchback Concrete Stairwells (`int_04`, `int_05`, `int_06`):** Walkable terrazzo elevator lobbies on all 5 levels with twin brushed-stainless steel elevators, glowing hall lanterns, call buttons, packed `PGU ELEVATOR LOBBY` directory plaques, smooth sloped-soffit concrete corner staircases with dark rubber anti-slip nosings & continuous steel guardrails, plus full-height enclosed switchback concrete staircases inside the NE & NW brick towers.
- **Open-Air Top Parking Decks (`ext_08`, `int_08`):** Exact 1:1 match to `indiana_current_ortho_pgu.jpg` with light concrete South deck, dark charcoal elastomeric North + mid-core decks, E-W concrete barrier divider islands, twin-head dark-bronze parking-deck light poles on concrete pedestals, angled stall striping, and 4 rooftop stair/elevator penthouses.
