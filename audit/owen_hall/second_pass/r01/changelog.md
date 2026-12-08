# R149 Richard Owen Residence Hall (`owen_hall`) — Second-Pass Upgrade (`r01`)

- **Asset:** `modular/buildings/owen_hall.blend`
- **SHA-256:** `bb910cad65dd3f8132d29e221557e4256016f2fc57c1be5a05fd54606b65ca8f`
- **Manifest Alignment:** Scene `Building_owen_hall`, Collection `Asset_owen_hall`, Root `AssetRoot_owen_hall`, `local_coordinates: true`, placement origin `[-591.1125, 537.6000]` m.
- **Bounds (local m):** `X [-51.279, 43.666]`, `Y [-53.527, 55.714]`, `Z [-1.250, 11.000]` (matching GIS footprint & LiDAR height `11.0 m`).

## Fresh-Open Audit Summary (`r01/fresh_open_check.json`)
- **Meshes / Lights:** `12` meshes, `489` native invisible Cycles AREA lights (`bad_visible_lights: 0`)
- **SAT Interpenetration Audit (strict 2D-clipped polygon check):**
  - `sat_polygon_diff_count`: **`0`**
  - `sat_polygon_same_count`: **`0`**
- **Glazing Audit:** `blocked_exterior_glazing: 0 / 1,232`
- **Portability & Hygiene:** `6/6` packed RGBA textures (`owen_art_1.png`, `owen_art_2.png`, `owen_exit_sign.png`, `owen_ext_plaque.png`, `owen_hussar_crest.png`, `owen_lobby_sign.png`), `0` unpacked external images, `0` linked libraries, `0` stray objects, `0` cameras, `0` fonts.

## Architectural & Interior Upgrades (`build_owen_hall_second_pass.py`)

### Exterior Fidelity & Materials
- **Purdue Red Brick & Slate-Teal Spandrels:** Deepened `OWEN_Purdue_Red_Brick` (`Color1=(0.088, 0.017, 0.010)`, `Color2=(0.048, 0.009, 0.0055)`, warm weathered mortar) and `OWEN_Teal_Porcelain_Spandrel` (`(0.015, 0.092, 0.088)`, clearcoat `0.45`) to match Owen Hall's mid-century Purdue brick-and-porcelain palette under direct daylight.
- **Realistic Sky-Reflective Exterior Glazing:** Upgraded `OWEN_Glass_Exterior` with Fresnel-driven cool-sky reflection (`min_refl=0.10`, `max_refl=0.38`) and `Is Shadow Ray` transparent bypass so exterior windows show crisp reflections without white washout while letting full daylight into interiors.
- **North Loading Dock Facade (`ext_08` vs `sv_08`):** Split paired West awning windows with a true brick center pier and divided aluminum sash bars, added sash bars to the East awning window, detailed the overhead sectional freight door with horizontal panel ribs, added a glazed vision lite to the service door, and installed tubular steel dock safety guardrails alongside rubber dock bumpers.
- **Exterior Stairwell Handrails & Sculpted Landscape:** Added mid-rails along all 6 exterior stairwell entry railings (`official_owen_exterior_purdue.jpg`) and replaced blocky boxwood cubes with multi-mound sculpted evergreen foliage clusters.

### Interior Craft & Room-by-Room Polish
- **Main Lobby & South Lounge (`int_01`–`int_03`):** Upgraded potted lobby foliage to lush 14-frond 2-tier parlor palms, preserving the walnut reception wall, crisp `RICHARD OWEN RESIDENCE HALL` plaque, piano nook, mid-century seating islands, and courtyard views.
- **Study Center & Kitchenette (`int_04`–`int_05`):** Added 5 grounded 4-legged computer desk chairs, stocked right-wall bookshelf, and whiteboard marker tray in the Study Center; added paired upper Shaker cabinet doors above the Kitchenette sink, stainless barstool footrest rungs, cutting board, fruit bowl, and coffee maker on the island/counters.
- **Grand Central Staircase & Hussar Club Rec Lounge (`int_06`–`int_07`):** Added continuous sloped walnut-and-brass handrails descending the Grand Central Staircase; enriched the lower-level Hussar Club Rec Lounge with a wall-mounted pool cue rack + 5 cues, charcoal area rug under the pool table, high-top pub table + 2 barstools, ping-pong paddles & ball, tailored 3-cushion walnut-base media sofa with armrests & gold throw pillows, and bookshelf speakers beside the TV.
- **Central Laundry (`int_08`):** Replaced chunky colored cubes with open-top hollow slate laundry baskets holding folded white/gold towels, slim cylindrical detergent bottles with caps, a rolling chrome laundry cart, and a wall-mounted BoilerExpress card kiosk, framed to showcase both washer and dryer banks.
- **Residential Wings, Dorm Rooms, Restrooms & Glazed Stairwells (`int_09`–`int_12`):**
  - Added brass corridor room-number plaques along residential corridors (`int_09`).
  - Eliminated desk/bed overlap across all ~240 dorm rooms across Floors 1–3 (`int_10`), shifting beds strictly clear of wardrobes, desks, and end-wall windows while adding walnut headboards, open-screen laptops, grounded 4-legged desk chairs with backrests, and interior demising-wall pinboards.
  - Flipped the community restroom middle toilet stall door inward (`+48°`) to clearly show the porcelain fixture and upgraded vanity fixtures with curved chrome gooseneck faucets, soap pumps, and paper-towel/waste dispensers (`int_11`).
  - Verified full-height unobstructed glazed stairwell views with open tubular balustrades (`int_12`).

## Render Coverage (`audit/owen_hall/second_pass/r01/`)
- **10 Exterior Views:** `ext_01` through `ext_10` (`1080x720`, 20 samples Cycles CPU)
- **12 Interior Views:** `int_01` through `int_12` (`1080x720`, 20 samples Cycles CPU)
- **4 Floorplan Cutaways:** `plan_00_lower_level` through `plan_03_floor3_res` (`1080x720`, 16 samples Cycles CPU)
