# R149 Richard Owen Residence Hall (`owen_hall`) — Second-Pass Upgrade (`r02`)

- **Asset:** `modular/buildings/owen_hall.blend`
- **SHA-256:** `12676a5865dc050b895d0cb19e841b027ccd0b7ce87d209ed88093a5590eafa9`
- **Manifest Alignment:** Scene `Building_owen_hall`, Collection `Asset_owen_hall`, Root `AssetRoot_owen_hall`, `local_coordinates: true`, placement origin `[-591.1125, 537.6000]` m.
- **Bounds (local m):** `X [-51.279, 43.6661]`, `Y [-53.5274, 55.7141]`, `Z [-1.25, 11.0]` (100% GIS OBJECTID 38 & LiDAR parity).

## Strict Reopened Audit (`r02/fresh_open_check.json`)
- **Meshes / Lights:** `12` meshes, `511` native invisible Cycles AREA lights (`bad_visible_lights: 0`)
- **SAT Interpenetration Audit (492,887 polygons):**
  - `sat_polygon_diff_count`: **`0`**
  - `sat_polygon_same_count`: **`0`**
- **Glazing Audit:** `blocked_exterior_glazing: 0 / 616` (100% single-sheet mathematically outward-normal architectural glass quads)
- **Portability & Hygiene:** `6/6` packed RGBA textures, `0` unpacked external images, `0` linked libraries, `0` stray objects, `0` cameras, `0` fonts.

## All `review_r01` Findings Resolved (`EXT-1..2`, `INT-1..3`)

### Exterior (`EXT-1`, `EXT-2`)
1. **Two-Sided `Geometry -> Backfacing` Outward Architectural Glazing (`EXT-1`):** Replaced double-walled glass slabs across every dorm bay, stairwell tower, South Loggia, SE entrance, SW portal, North dock, and corridor link with single-sheet outward-normal quads (`add_glass_quad_outward`, post-verified in `finalize()`). `OWEN_Glass_Exterior` now renders dark cool sky-reflective glass from outside (`Backfacing == 0`, eliminating all milky-white daylight blowout in `ext_01..09`) and near-clear transparent glass from inside (`Backfacing == 1`, eliminating all interior mirror reflections in `int_02`, `int_10`, `int_12`), with `Is Shadow Ray` transparent bypass.
2. **South Loggia Basement Mullions & Material Calibration (`EXT-1`):** Added 2 horizontal silver-aluminum awning mullions + vertical center mullion to all 7 South Loggia basement windows (`ext_02`), dark-bronze frames + outward-dark glass on the SE Entrance curtain wall, calibrated `OWEN_Purdue_Red_Brick` (rich russet terracotta in sun with lifted warm texture in shadow), deeper slate-teal `OWEN_Teal_Porcelain_Spandrel`, warm buff-tan `OWEN_Indiana_Limestone`, and a weathered ballasted-gravel/EPDM roof membrane (`make_roof_gravel_mat`) with rooftop exhaust curbs (`ext_10`).
3. **Exterior Stairwell & North Dock Contrast (`EXT-2`):** Upgraded all 6 exterior stairwell steps/landings and the North dock platform to weathered medium-gray concrete (`OWEN_Concrete`) with darker brushed galvanized-steel dual handrails (`OWEN_Galv_Handrail_Steel`, `ext_06` vs `official_owen_exterior_purdue.jpg`), plus bold dark rubber vertical dock bumpers and silver-steel dock guardrails on the North Loading Dock (`ext_08`).

### Interior (`INT-1`, `INT-2`, `INT-3`)
4. **Stairwell Balustrades, Baseboards, Link Header & Basement Wall Finish (`INT-1`):**
   - Rebuilt all 6 glazed stairwell balustrades (`int_12`) with TRUE sloped bottom steel rails and brushed-aluminum top handrails strictly parallel to BOTH ascending and descending flights (eliminating the floating horizontal bottom rail overhang and adding full inner-well guardrails on every flight).
   - Closed the left-wall baseboard gap before the first doorway in residential corridors (`int_09`).
   - Extended the interior plaster soffit bulkhead + walnut portal head trim over all 4 corridor links cleanly down to `Z_LINK_CL` (eliminating the dark header gap in `int_03`).
   - Sealed the interior faces and reveals of the South Loggia lower-level basement wall and piers in interior plaster (eliminating raw exterior ashlar limestone bleed in `int_07`).
5. **Richly Furnished Common Spaces (`INT-2`):**
   - **Central Laundry (`int_08`, `plan_00`):** Expanded to 16 washers/dryers (8+8), added TWO parallel stainless central folding islands with hollow open-top towel baskets & detergent jugs, a South-wall commercial utility sink w/ faucet, framed wall signage, oak-and-steel waiting bench, 4 stainless lint/trash receptacles, 2 rolling chrome carts, and 4 balanced ceiling troffers.
   - **Hussar Club Rec Lounge (`int_06`, `int_07`, `plan_00`):** Added warm walnut wainscot paneling + oak chair rail, 4 architectural walnut-base structural columns, a glass-style Purdue/Hussar Club Trophy & Memorabilia Display Case stocked with brass trophies, dual snack/beverage vending machines, 2 high-top pub tables w/ stools, and 2 round game/card tables w/ chairs.
   - **Main Lobby & Utility Cores (`int_01`, `plan_00`, `plan_01`):** Added desk keyboards, brass reception task lamps, welcome brochure rack, tall staff chair backs, a gridded brushed-brass/aluminum resident mailbox bank & visible package locker bank, evenly spaced architectural lighting, and furnished Lower NE study chairs + HVAC boiler units.
6. **Prop, Fixture & Material Craft Polish (`INT-3`):**
   - **South Lounge (`int_02`, `int_03`):** Detailed upright walnut piano (paneled front, angled music desk w/ white sheet music, ivory keybed + 30 raised black sharp/flat keys, 3 brass pedals, padded bench), softly multi-beveled sofas w/ contrasting throw pillows, stacked art books & ceramic table planters, and denser architectural drum ceiling fixtures.
   - **Study Center (`int_04`):** Rebuilt the South bookshelf as a true open-front walnut bookcase stocked with 50+ colorful visible upright books/binders, added keyboards/mice at all 5 computer stations, a multi-tray Purdue ITaP Print/Copy Kiosk, colored whiteboard markers, and framed wall art.
   - **Kitchenette (`int_05`):** Modeled true recessed-panel Shaker cabinet doors (proud stiles/rails + recessed oak center panels + chrome pulls), a sculpted stainless chimney range hood, a detailed drip coffee brewer w/ glass carafe & warming base, a ceramic fruit bowl filled with apples/lemons/pears, and brighter lighting in the visible rear room.
   - **Corridors (`int_09`):** Added foreground ceiling troffers, ceiling-hung glowing red `EXIT` signs, high-contrast dark-bronze/brass corridor room-number plaques, brass door kickplates, and brass L-levers w/ rose escutcheons.
   - **Dorm Rooms (`int_10`):** Warm wood LVT flooring (`OWEN_Dorm_LVT_Floor`), full-length 1.92 m twin-XL beds w/ double pillows & folded foot throws, 3-drawer desks w/ brass pulls & brass task lamps, contoured oak-back 4-legged study chairs, and cork bulletin boards populated with colorful pinned flyers/postcards.
   - **Community Restrooms (`int_11`):** Multi-segment curved chrome gooseneck faucets, open tiled walk-in shower stall w/ chrome showerhead, mixing valve & bunched curtain, wide-open (+72° inward) middle toilet stall clearly revealing the sculpted porcelain toilet, and improved framing showing vanity + toilet + shower together.

## Render Coverage (`audit/owen_hall/second_pass/r02/`)
- **26/26 Fresh Post-Save Cycles CPU Views (`1080x720`, 20 samples):** `ext_01..10`, `int_01..12`, `plan_00..03` (all rendered strictly AFTER final `r02` `.blend` save).
