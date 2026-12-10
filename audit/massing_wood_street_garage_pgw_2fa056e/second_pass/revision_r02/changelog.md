# R144 Wood Street Parking Garage (PGW) — `revision_r02` Changelog

- **Asset:** `modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend`
- **Verified SHA-256:** `dfb9a3c1d2f0c614663c8ac321bb300647728320843e8e416ff6f8f68fc1aa66` (`1,405,471` bytes)
- **Builder:** `modular/buildings/build_massing_wood_street_garage_pgw_2fa056e_second_pass.py`
- **Audit & Renders:** `audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r02/` (`11` exterior + `14` interior/cutaway = `25` Cycles METAL GPU renders)
- **Contract Preserved:** `Scene=Building_massing_wood_street_garage_pgw_2fa056e`, sole `Collection=Asset_massing_wood_street_garage_pgw_2fa056e`, identity `AssetRoot_massing_wood_street_garage_pgw_2fa056e` (`100%` parented), `local_coordinates: true`, exact GIS `FID 254` bounds `X=[-19.3928, +19.4189]`, `Y=[-60.4469, +60.4567]`, `Z=[0.0000, +27.9500]`.

## Independent `review_r01` Findings Resolved (`F01`–`F05`)

1. **`F01` [Interior — Critical] Stairwell Monolithic Flights, Capped 3-Bar Guardrails & Wall-Bracketed Fire Standpipes:**
   - Replaced stacked discrete concrete step blocks with `add_monolithic_stair_flight()` — 1 watertight connected concrete monolith per flight with a razor-smooth sloped underside (`0` soffit sawtooth seams, `0` inverted closed shells, `0` step-to-waist SAT).
   - Upgraded all 3 glazed switchback stairwells (`T1`, `T2`, `T3`) to **3 continuous sloped dark-steel rails** (`+0.32, +0.62, +0.92 m`), vertical balusters strictly capped at the top rail underside (`0` protruding posts), continuous horizontal landing-turn connector bars across the center gap at both main and half-landings, and supporting newel posts (`int_03`, `int_07`, `int_08`, `int_10`).
   - Relocated all 3 red fire standpipes tightly onto solid shaft masonry walls (`T1` North return jamb, `T2` East wall, `T3` East flank pier) with dark-steel wall clamps at every story plus turned brass (`Mat_Metal_Brass`) 2.5" FD hose valves and red handwheels (`int_03`).

2. **`F02` [Interior — High] Bright, Evenly Lit Covered Decks (Levels 1–7) & Crown Crossovers:**
   - Brightened `Mat_Deck_Concrete` and `Mat_Soffit_Concrete` albedos, boosted `Mat_Light_DeckLED` (`em_str=9.0`), doubled physical double-tee ceiling LED luminaire spacing to every 2 stems (`4.88 m`), and expanded covered deck lighting to 8 broad soft camera-invisible `680 W` AREA lights per bay across Decks 3–7 (`k=1..5`), `620 W` crown crossover fill lights, AND 10 Ground Level 1 (`k=0`) covered bay AREA lights covering both the West ADA bay and East Exit bay (`int_01`, `int_02`, `int_04`, `int_05`, `int_12`, `ext_03`, `ext_11`).

3. **`F03` [Interior — High] Relocated ADA Stalls w/ Stencils & Signs + Protective `T2` Stair Guardrail:**
   - Relocated Ground Level 1 ADA stalls cleanly south of the `Bay W01` vehicular turning throat (`v = 47.2 & 42.0` and `10.0 & 4.8`) with `2.4 m` diagonal blue cross-hatched van-accessible loading aisles, crisp packed white-on-blue ISA wheelchair floor stencils, precast wheel stops, and grounded galvanized steel poles carrying `RESERVED PARKING ADA VAN ACCESSIBLE` signs (`int_12`, `int_cut_01`).
   - Added a protective white steel pipe guardrail + safety-yellow concrete curb along the `T2` ground stairwell edge plus high-visibility yellow pedestrian crosswalk stripes into the `T2` elevator lobby opening (`int_03`).

4. **`F04` [Exterior — Medium] True Clear Low-Roughness Ground Glazing, Sealed `T3` West Jamb & Articulated SE Cashier/Exit Booth:**
   - Added `direct_rough=True` in `add_pbr()` so `Mat_Glass_ClearLobby` (`Roughness=0.04`, clear dark-tinted architectural glass, `Transmission=0.88`) and `Mat_Glass_SmokedBronze` (`Roughness=0.05`) report true low roughness (`frosted_clear_glass: 0` — zero opaque white frosted doors!).
   - Articulated ground entrance doors (`T1`, `T2`, `T3`) with dark-bronze kickplates, side stiles, mid-rail push bars, clear glass above/below mid-rail, and brushed-stainless vertical pull handles anchored solidly to the door stiles, plus a `PGW1 — ACCESSIBLE ENTRANCE` header plaque above `T2`'s North lobby doors (`ext_01`, `ext_02`, `ext_10`).
   - Sealed the narrow vertical slit beside `T3`'s West curtainwall jamb with a full-height warm-buff precast concrete closure return (`ext_10`).
   - Rebuilt the freestanding SE Cashier/Exit Booth with hollow walls, corner & intermediate dark-bronze mullions, clear architectural glass, cantilevered brushed-stainless exterior transaction shelf, `WOOD STREET GARAGE • CASHIER / EXIT BOOTH` header plaque, East framed service access door with glass lite & lever, and a lit interior cashier counter, cash drawer, glowing POS monitor, and swivel stool (`ext_11`, `int_02`).

5. **`F05` [Interior — Medium] Detailed Elevator Lobby Hardware & Kiosk Faceplate Graphics:**
   - Generated 2 new 2×-supersampled antialiased TrueType RGBA texture sheets (`pgw_ada_and_kiosk.png` & `pgw_elevator_fixtures.png`, bringing total packed portable `//textures/<name>` images to `7/7`).
   - Added brushed-stainless Hall Call Stations (illuminated UP/DOWN call buttons + fire recall key switch), framed overhead Arrow Hall Lanterns (glowing green UP / red DOWN arrows + digital floor display), and safety-yellow beveled curb nosing strips across all `T2` elevator lobbies (`int_06`, `int_11`).
   - Upgraded South `ENTER` and `EXIT` ticket/pay kiosks with crisp packed Purdue Parking faceplate graphics (LCD display, card tap pad, ticket button/slot, intercom; `int_01`).

## Fresh-Open 21/21 Zero-Gate Audit Summary (`audit_report.json`)

| Gate | `revision_r02` Result | Status |
|---|---:|---|
| Exact Scene / Sole Collection / Identity `AssetRoot` / `100%` Parented | `0` unparented / `0` stray cams / `0` curves/fonts | **PASS** |
| Exact GIS `FID 254` Local Bounds & `min_z >= 0.00` | `X=[-19.3928, 19.4189]`, `Y=[-60.4469, 60.4567]`, `Z=[0.0000, 27.9500]` | **PASS** |
| Camera-Visible AREA Lights | `0 / 121` | **PASS** |
| Flat 2-Node / Object-Coord `TexBrick` / `TEX_WAVE` Wood / Frosted Clear Glass | `0 / 0 / 0 / 0` | **PASS** |
| Packed Portable RGBA Images (`//textures/<name>`) | `7 / 7` (`0` unpacked, `0` `/tmp` or host paths) | **PASS** |
| Non-Manifold Edges / Inverted Closed Shells / Mirrored Sign UVs | `0 / 0 / 0` | **PASS** |
| True AABB-Sweep Exact 2D-Clipped SAT (`4 mm`) | `0` diff-mesh / `0` cross-mat / `0` same-mat | **PASS** |
| True AABB-Sweep Exact 2D-Clipped SAT (`6 mm`) | `0` diff-mesh / `0` cross-mat / `0` same-mat | **PASS** |
| True Component-Graph BFS Floating (`> 18 mm`) | `0 / 4,043` components | **PASS** |
| Blocked Glazing (`403` glass faces checked) | `0 / 403` | **PASS** |
