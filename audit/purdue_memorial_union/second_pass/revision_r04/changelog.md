# Purdue Memorial Union (`purdue_memorial_union`) — Second-Pass Revision `r04` Changelog

- **Building ID:** `purdue_memorial_union` (Rank 13, Purdue GIS FID 644)
- **Asset Path:** `modular/buildings/purdue_memorial_union.blend`
- **Asset SHA-256:** `f70e762d74659e10b90cb9e8cd413b1abb50e18377ddd315211859da9cd70861`
- **Scene / Collection / Root:** `Building_purdue_memorial_union` / `Asset_purdue_memorial_union` / `AssetRoot_purdue_memorial_union` at `(0, 0, 0)`
- **Verification Summary (`verify_r04.json`):**
  - Objects in collection: `179` (`125` meshes + `53` balanced native Cycles lights w/ `visible_camera=False`, `visible_glossy=False` + `1` root empty)
  - Objects outside collection: `0`, cameras: `0`, curve/font datablocks: `0`, external libraries: `0`, images: `0`
  - Geometry: `212,746` verts, `161,853` faces
  - Bounds (m): `[-41.75, -48.60, -0.20]` to `[60.45, 62.82, 20.88]`
  - GIS FID 644 alignment: `gis_mean_dist_m = 0.127 m`, `gis_max_dist_m = 2.344 m`
  - Same-facing different-material coplanar Z-fighting overlaps: **`0`**!

## All 5 Surgical Fixes from `review_r03` (#60)

1. **`EXT-R03-1` — Sealed all attic gable ends & South Tower NE roof junction:**
   - Added solid red-brick triangular attic gable infill walls closing every pitched slate roof end: 4-bay roof West & East ends, South-Central Gable North end, SW Terrace roof West & East ends, West Perimeter roof South/mid/NW ends, East Terrace roof West & East ends, and BOTH North & South triangular gable ends of the two central U-shaped ballroom slate ridges.
   - Added a continuous limestone roof parapet coping across `x=20.52..21.56, y=-26.78..-17.64` sealing the thin red-brick vertical sliver between the main flat roof and East Terrace lower flat roof next to the South Tower NE corner.
2. **`EXT-R03-2` — True curved arch-to-lintel spandrel fills (outside & inside):**
   - Implemented `arch_spandrel_y()` and `arch_spandrel_x()` marching 14–18 curved quadrilateral segments cleanly between the outer/inner arch ellipse and horizontal lintel on EVERY arched window (strictly offset outside/inside `cream_frame` so `0` Z-fighting overlaps!).
   - Eliminated all tiny dark triangular springline corner notches on East Terrace 1F, SE Gable, Grant St, SW Terrace, and North Ballroom windows, AND sealed the matching top-left/top-right interior spandrel pockets behind Room 320's 5-light Gothic arched window in smooth warm plaster.
3. **`INT-R03-1` — Main Lounge SW re-entrant corner pier & 4-bay ceiling soffit:**
   - Extended the F1 finished plaster ceiling soffit continuously across the 4-bay window bay (`x=-10.94..6.76, y=-41.34..-38.75, Z_F1_CEIL=7.80`), completely concealing the upper horizontal raw brick strip and sealing the top sky sliver.
   - Wrapped the entire SW re-entrant corner pier (`x=-11.54..-10.94, y=-41.34..-39.66`) in continuous quarter-sawn oak wainscoting (`Z_F1+0.015..Z_F1+1.55`) and smooth warm plaster (`Z_F1+1.55..Z_F1_CEIL-0.015`), eliminating both raw red brick and the vertical pitch-black slit.
4. **`INT-R03-2` — Great Hall upper eave sky seals & smooth curved 3D hanging flags:**
   - Raised interior Indiana limestone wall friezes along both West (`x=7.16..7.26`) and East (`x=21.02..21.12`) Great Hall arcade walls cleanly up to `Z_T_F3 - 0.18 = 12.72` AND added solid continuous walnut cove cornices along both upper eaves (`x=7.28..7.58` & `20.70..21.00`), sealing all upper ceiling-to-wall sky slivers 100% watertight.
   - Replaced the 6 stepped flag boards with `draped_flag_y()` — smooth continuous 14×6 wavy 3D silk cloth meshes hanging naturally beneath angled walnut/gold poles with matching wavy gold fringe hems.
5. **`INT-R03-3` — Brightly illuminated Marketplace stalls & inward-swinging Ground NW doors:**
   - Added 7 dedicated warm under-canopy native Cycles `AREA` task lights (`125 W`, `visible_camera=False`, `visible_glossy=False`) inside every Marketplace stall plus 2 aisle fill `AREA` lights (`160 W`), glowing under-canopy light strips, brightly backlit cream & gold digital menu screens (`PMU2_Menu_Screen_Lit` + `PMU2_Menu_Header_Gold`), glowing glass pastry/food display cases, stainless espresso/grill units, wall shelving, and POS terminals.
   - Added `swing_dir=-1.0` to `add_door_frame()` so all 4 Ground NW corridor West doors (`x=-25.20`) swing cleanly INTO Meeting Rooms G077, G083, G085 & NW Lounge, leaving the entire Ground NW hallway 100% clear and unobstructed.
