# R144 Wood Street Parking Garage (`PGW`, `massing_wood_street_garage_pgw_2fa056e`) — Second Pass `revision_r01` Changelog

- **Building:** Wood Street Parking Garage (`PGW`, Purdue Building No. `1140`, `GIS_BID = BID0000793`, `FID 254`, `120 S Grant St`, West Lafayette, IN 47907)
- **Asset:** `modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend`
- **Verified Asset SHA-256:** `ca74db47741d008da369ff6e8e814d83ff697b1eb546c4358259e530ff078d6d` (`1,061,127` bytes)
- **Manifest / Hierarchy Contract:** `Scene=Building_massing_wood_street_garage_pgw_2fa056e`, sole `Collection=Asset_massing_wood_street_garage_pgw_2fa056e` (`Preview_Environment` purged), `Root=AssetRoot_massing_wood_street_garage_pgw_2fa056e` at `(0,0,0)` identity transform (`100%` parented — fixing baseline's missing `AssetRoot`), `local_coordinates: true`, exact 18-vertex GIS `FID 254` perimeter aligned to `179.52°` bearing (`X=[-19.3928, +19.4189]`, `Y=[-60.4469, +60.4567]`, `Z=[0.0000, +27.9500]`).
- **Counts:** `74` objects (`9` semantic meshes [`32,464` verts / `23,976` polys / `3,794` components], `64/64` camera/glossy/transmission-invisible native Cycles AREA lights, `1` root Empty), `27` multi-node PBR materials (`0` flat 2-node, `0` Object-coord `TexBrick`, `0` `TEX_WAVE` wood), `5/5` packed `2×`-supersampled antialiased TrueType RGBA signage textures (`0` external/temp paths).

---

## Resolution of All 8 Ranked Baseline Discrepancies (`D-01`–`D-08`) + Complete Multi-Deck Interior

- **`D-01` (Three Perimeter Glazed Circulation Towers `T1`, `T2`, `T3`):** Removed baseline's fictional interior boxes and constructed all three real GIS-projection perimeter towers with dark smoked-bronze curtainwalls, dark-bronze mullions, ground glazed lobby entrances, walkable switchback concrete stairs + steel handrails, and enclosed white elevator lobbies:
  - **`T2` NW Elevator & Stair Core (`+27.83 m` twin-panel overrun penthouse + `+0.12 m` bronze coping):** Proud NW elevator pier (`v03`–`v04`), `PGW1` ADA ground entrance, twin North smoked-bronze curtainwall slots with the iconic **`35°` raked eastern header (`+23.60 -> +21.80 m`)**, West Grant St return glass slot, full-height switchback stairs (`run_axis="u"`), and enclosed `Levels 1–8` elevator lobbies with twin brushed-stainless split doors, glowing lanterns, hall call station, and packed RGBA `ELEVATOR DIRECTORY` plaque (`ext_02`, `ext_03`, `ext_07`, `int_06`).
  - **`T1` Mid-West Glazed Elevator/Stair Tower (`+23.78 m` = exact GIS `R = 78 ft`):** Flanking `+23.00 m` warm-buff precast cheek piers, central 2-pane smoked-bronze West curtainwall + ground lobby door, full-height North/South return glass slots, and walkable switchback stairs (`ext_01`, `ext_02`, `ext_04`, `int_08`).
  - **`T3` SW Glazed Stair Tower (`+22.34 m`):** Corner-wrapping smoked-bronze curtainwall (`2` West × `2` South panes + ground SW exit door), central `+22.34 m` precast pier, recessed 1-pane East glass slot, `+21.90 m` East flank pier, and full-height walkable switchback stairs with red fire standpipe (`ext_01`, `ext_06`, `int_07`).
- **`D-02` (`3.33%` Antisymmetric Split-Sloped Double-Helix Decks & `G06`/`G09` 1-Story Parapet Steps):** Replaced flat pancake slabs with continuous `180°` point-symmetric split-sloped decks (`H_STORY = 3.048 m`), flat N/S turnarounds (`Deck 8` `+19.20 m`, parapet `+20.34 m`), `+20.72 m` central crown E–W crossover (`Bay 07`, parapet `+21.86 m`), and sharp 1-story parapet steps at **`G06` (`v=+10.97 m`, West `5 -> 6` spandrels)** and **`G09` (`v=-10.97 m`, East `6 -> 5` spandrels)** (`ext_04`, `ext_05`, `ext_09`, `int_cut_01..02`).
- **`D-03` & `D-04` (`1.35 m` Architectural Precast Spandrels & Exact `13 × 2` Clear-Span Column Grid):** Built `14` proud exterior columns (`G01`–`G14`, `24' + 4×32' + 3×24' + 4×32' + 24' = 376'-0"`) projecting `0.20 m` proud of recessed `1.35 m`-tall warm sand-buff precast spandrel panels and `0.22 m` proud above top roof parapet coping; strictly `2` clear-span bays (`~17.1 m` each) across North & South with flush vertical panel joints and zero extra columns (`ext_01`, `ext_04`–`ext_07`).
- **`D-05` (Four Verified Vehicular Portals, Ground Retaining Walls & White SE Exit Booth):** Removed fictional `-38 m` portal and floating `FONT` text; modeled South `ENTER` portal (single lane w/ yellow bollards, kiosk, red/white gate arm, hanging `MAX CLEARANCE 7'-2"` bar & `ENTER` header sign), South 2-lane `EXIT` portal (divided island w/ dual kiosks & gate arms + freestanding white rectangular exit booth at SE apron), West `Bay W01` Grant St portal (white pipe pedestrian guardrails, yellow bollards, `7'-2"` clearance bar, ADA blue stalls inside), West `Bay W08` lower-level ramp portal, smooth beveled street apron lips & Level 1 ramps (`z = 0.18 -> 0.912 m`), and solid SW precast retaining wall across `Bays W11–W13` (`int_01`–`int_03`, `ext_01`, `ext_06`).
- **`D-06` (Bare Light-Grey Concrete `Deck 8` Roof, Ramp Walls, Bollards, `~65°` Striping & `8` Light Poles):** Replaced black asphalt with weathered light-grey broom-finished concrete across all decks; added central `1.08 m` ramp divider shear wall + L-shaped `G06`/`G09` transverse ramp-pit guardwalls with pale coping caps, paired white steel pipe bollards, `4` rows of white `~65°` angled parking stalls + directional arrows + black expansion joints, and `8` tapered dark-bronze twin-head cutoff light poles along the central spine (`ext_08`, `ext_09`, `int_09`).
- **`D-07` & `D-08` (Clear-Span Double-Tee Ceilings, Wayfinding & Smoked-Bronze/Warm-Buff Palette):** Removed all mid-bay columns and narrow floating ramp plates; built clear-span transverse precast double-tee ceiling ribs, safety-yellow central spine column bumper guards, color-coded `LEVEL 2–8` column plaques, hanging Purdue black-and-gold `EXIT • ELEVATORS • STAIRS` signs, linear LED ceiling luminaires, precast wheel stops, and calibrated warm sand-buff precast concrete & smoked-bronze glass (`int_04`, `int_05`, `ext_01`–`ext_03`).

---

## Verifier-Parity Fresh-Open Audit Summary (`revision_r01/audit_report.json` & `metadata.json`)

| Gate | Status |
|---|---|
| Exact AABB-Sweep 2D-Clipped SAT `4 mm` (`diff / cross / same`) | **`0 / 0 / 0`** |
| Exact AABB-Sweep 2D-Clipped SAT `6 mm` (`diff / cross / same`) | **`0 / 0 / 0`** |
| Component-Graph BFS Floating `> 18 mm` (`3,794` components) | **`0`** |
| Inverted Closed Shells / Non-Manifold Edges | **`0 / 0`** |
| Blocked Glazing (`389` glass faces) / Mirrored Sign Faces | **`0 / 0`** |
| `min_z < 0` / Unparented / Stray Cameras / Curves / Fonts | **`0 / 0 / 0 / 0`** |
| Flat 2-Node Shaders / Object `TexBrick` / `TEX_WAVE` Wood | **`0 / 0 / 0`** |
| Packed 2× RGBA Images / Unpacked / `/tmp` Paths | **`5 / 0 / 0`** |
| Camera/Glossy/Transmission-Visible AREA Lights (`64` lights) | **`0`** |
