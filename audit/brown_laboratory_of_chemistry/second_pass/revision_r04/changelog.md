# Herbert C. Brown Laboratory of Chemistry (`brown_laboratory_of_chemistry`, Rank 23) — Second-Pass Revision `r04` Changelog

- **Asset Path:** `modular/buildings/brown_laboratory_of_chemistry.blend`
- **Asset SHA-256:** `52313c58a0f869627760253585945fe07732b7f78a0d7ed25ae5a32d64c96b0c`
- **Scene / Collection:** `Building_brown_laboratory_of_chemistry` / `Asset_brown_laboratory_of_chemistry`
- **Objects:** 175 (`AssetRoot_brown_laboratory_of_chemistry` + 4 portable procedural PBR meshes [`459,560` verts, `306,816` faces] + 170 embedded native Cycles architectural area lights [`visible_camera=False`, `visible_glossy=False`]; 0 cameras/sun lights in asset, 0 external libraries, 0 unpacked images)
- **Bounds (Local meters, GIS FID 247 `+0.49207°` CCW):**
  - `bounds_min = [-56.1502, -19.7553, 0.0000]` (exact grade seating at `Z = 0.0000 m`)
  - `bounds_max = [+58.2663, +19.7068, +24.0800]` (`114.4165 x 39.4621 x 24.0800 m`)
- **Self-Audit Coplanar Check (`audit/brown_laboratory_of_chemistry/second_pass/self_audit_brwn.py`):** **`diff_material_coplanar_total = 0`** (down from `437` in `r03`!)

## Complete Resolution of ALL `review_r03` Verifier Findings (`EXT-1..EXT-3` & `INT-1..INT-5`)

1. **`EXT-1` — Wetherill Bridge Glazing Slots, Pier-Aligned Pilotis & Pale Precast Soffit:**
   - Rebuilt Wetherill Bridge Floors 2–4 to the exact symmetric `3 West + 8 Center + 3 East = 14` glazed dark-bronze vertical ribbon slots on BOTH North & South facades separated by slim precast concrete fins (`gsv_nw_oblique.jpg`, `gsv_west_bridge_up.jpg`).
   - Extended BOTH West & East sculpted precast concrete piers cleanly down to grade (`Z = 0.004 m`) as pier-aligned pilotis columns framing the open Ground breezeway.
   - Separated the pale `precast_light` underside breezeway soffit (`Z = 3.510..3.558 m`) strictly below the Floor 2 terrazzo slab (`Z = 3.578..3.850 m`), eliminating the coplanar pitch-black underside and replacing bright stickers with subtle bronze-trimmed warm recessed soffit downlights.
2. **`EXT-2` — North & South Entrance Porticos & Ground-Floor Brick Arcade Piers:**
   - Restored solid warm red-brown brick masonry piers behind BOTH the 3-slot West and 5-slot East precast concrete arcade screens on North & South facades, punching only individual narrow dark-bronze window openings aligned behind each arcade slot (zero gaping brickless lab hole!).
   - Removed unverified dark `"BROWN LAB"` 3D text from North & South portico lintels (blank clean pale precast concrete beams matching `gsv_north_entrance.jpg` & `purdue_chem_brown_ext.jpg`), balanced the 4 fluted entrance portico piers evenly (`[-0.15, +1.95, +4.05, +6.15]`), and added the authentic brick-framed side window inside the right portico bay.
3. **`EXT-3` — Pier-Flanking Recessed Glazing Slots & White Cylindrical LN2 Cryogen Tank:**
   - Punched and glazed full-height recessed dark-bronze vision/spandrel slots (`0.44 m` wide, `recess = 0.22 m`) tucked directly flanking BOTH sides of all 10 projecting precast concrete exhaust piers (5 North + 5 South), matching `brown_exterior_1999.jpg` & `gsv_north_crown_west.jpg`.
   - Replaced the rectangular grey box inside the NE brick cryogen enclosure with a smooth white horizontal cylindrical LN2 storage tank with rounded dished ends (`cyl_u`, `r = 0.94 m`), concrete support saddles, and stainless vent manifold rising cleanly above the brick wall coping (`gsv_east_wing_close.jpg`).
4. **`INT-1` — Solid Connected Ergonomic Swivel Chairs (Zero Floating Backrests):**
   - Rebuilt `add_ergo_chair` using an explicit local horizontal basis (`fwd, right, up`) with a solid bolted L-shaped steel backrest spine connecting the under-seat tilt mechanism directly into the contoured two-segment lumbar-to-shoulder backrest shell + cushion, waterfall seat cushion, and connected padded T-armrests across all Floors 1–5.
5. **`INT-2` — Monolithic Smooth Sloped Concrete Stairwell Soffits & Safe Landing Lighting:**
   - Replaced individual boxed stair treads in all 3 open-shaft stairwells (`H, J, K`) with `mg.stair_flight` monolithic smooth-soffit concrete stair carriages sealed flush against CMU walls with dark non-slip step nosings (eliminating sawtooth underside notches and wall gaps).
   - Relocated all stairwell area lights strictly into the open North landing ceiling headspaces (`v1 - 0.60`), eliminating the glowing white 4th-step intersection sliver completely.
6. **`INT-3` — Bright Daylight Wetherill Bridge Glazing, Clean Kneewalls & Detailed Office/Conference Furniture:**
   - Upgraded `make_arch_glass_mat` to capped `LayerWeight.Facing` (`0.04..0.18`) with `Backfacing -> 100% Transparent` (eliminating grazing-angle Total Internal Reflection), and added clean painted plaster interior kneewalls + slim flush sills + rubber baseboards inside Wetherill Bridge rooms.
   - Replaced solid beige credenza blocks in Bridge Main Office `2100` with detailed paneled oak credenzas (`add_credenza_v`: toe-kick, overhanging dark-oak counter, recessed doors, brushed stainless pulls, & chemistry reference binders); upgraded all office desks with paneled drawer pedestals + pulls + realistic UI displays; upgraded Conference Room `4100` with chamfered oak table + AV power grommets + sleek tubular steel pedestals, whiteboard marker tray w/ colored markers & eraser, and sculpted multi-part oak lectern.
7. **`INT-4` — Chemistry Labs, Bruker NMR Facility & Simpson Laser Lab Realism:**
   - Detailed all chemistry island benches with recessed oak cabinet doors, 4-tier glassware drawer stacks, stainless pulls, knee spaces, recessed cup-sinks & curved gooseneck faucets, and translucent procedural borosilicate glassware (Erlenmeyer flasks, beakers, & amber/blue/green reagent bottles).
   - Upgraded labs with banks of 2–3 brightly lit vented fume hoods (double lower doors, pulls, hazard badges, white interior baffles, airflow UI, sliding glass sashes, bright interior task lights, & ducts), detailed yellow flammable & blue corrosive safety cabinets, green/yellow wall-mounted emergency safety shower & eyewash stations, and dual bay ceiling lights illuminating all back corners evenly.
   - Upgraded Floor 3 NMR Facility (`3154`) with procedural Bruker TopSpin scientific NMR spectrum monitors (`BRWN_NMR_Spectrum_UI`), authentic 4-icon red prohibition magnetic-field hazard placards, gracefully draped 8-segment catenary stanchion chains (`purdue_chem_facilities4.jpg`), & Bruker Avance RF console towers.
   - Upgraded Floor 3 Simpson Laser Lab (`3184`) with a procedural tapped-hole stainless optical breadboard table (`BRWN_Optical_Breadboard`), detailed Ti:Sapphire laser head, 8 precision kinematic mirror/lens post assemblies, glowing 532 nm emerald laser beam path, vacuum detector chamber w/ glass viewport, & 19-inch oscilloscope/power electronics rack.
8. **`INT-5` — Baseboards, 2×4 Acoustic Ceiling Grid, Sealed Lobby Doorway, Lit Alcoves & Zero Coplanar Overlaps:**
   - Added continuous dark rubber cove baseboards (`BRWN_Rubber_Baseboard`) along spine corridor, Lobby, Lab, and Bridge walls, and upgraded `BRWN_Acoustic_Ceiling` to a procedural 2×4 ft (`0.61 x 1.22 m`) recessed T-bar acoustic tile grid.
   - Sealed the 4 cm corridor wall gap at `u = +2.15..+2.35` (eliminating the vertical dark wall sliver inside the right edge of the Lobby bronze doorway frame) and upgraded the Herbert C. Brown 1979 Nobel Showcase with paneled oak trim, framed gold medal/citation portrait plaques, & translucent borosilicate flasks.
   - Added finished floors, ceiling troffers, and dedicated native area lights inside Freight Elevator G, Passenger Elevators E/F, and East Stairwell Lobby (zero dark unlit pockets in `cutaway_floor_1..5.png`).
   - Separated every exterior/interior wall, tile, baseboard, parapet, door frame, fume-hood duct, and NMR trim ring by `>= 4 mm`, achieving **`0` diff-material coplanar overlaps** across all `306,816` faces.
