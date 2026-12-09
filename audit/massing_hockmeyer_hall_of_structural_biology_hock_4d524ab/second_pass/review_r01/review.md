# Independent Visual Review — R153 Wayne T. and Mary T. Hockmeyer Hall of Structural Biology (`massing_hockmeyer_hall_of_structural_biology_hock_4d524ab`) `r01`

- **Reviewer:** `v-1` (independent visual reviewer)
- **Reviewed Asset:** `modular/buildings/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab.blend` (`2,438,204` bytes)
- **Verified Disk SHA-256:** `a085f7d5482d359587454ae1864b260e7cc1fdab7b68bd33216432bf661620f8` (exact match to `r01/fresh_open_check.json` and builder report)
- **Render Freshness Check:** **25 / 25** PNG renders (`ext_01..10`, `cutaway_l1..l3`, `int_01..12`) strictly post-date the saved `.blend` (`dt = +64.1 s` to `+552.6 s`, `0` older)
- **Scores:** **Exterior `8.95 / 10.0`** · **Interior `8.55 / 10.0`** · **Gates `6 / 7 PASS`** · **Verdict: `REVISE (r02 required)`**

## Strengths Verified
- **Sculptural Discovery Park Massing & Technical Hygiene:** Exact Purdue GIS `FID 669` footprint (`+7.40°`), surveyed 2018 3DEP LiDAR heights (`6.85 / 11.20 / 15.80 / 20.40 m`), sweeping concave 3-story West brick & ribbon-glass facade, cantilevered NW prow on 3 cylindrical columns, brushed-silver dimensional brick lettering (`ext_08`), circular stone courtyard + curved low brick seat-wall, stepped rooftop ACM penthouse w/ 6 cooling-tower fans & 3 louver grilles (`ext_09`, `ext_10`), `0/0` strict 6.2 mm SAT, `0/708` blocked glazing, `0/70` bad lights, `6/6` packed textures.
- **Strong Structural Biology Program (`cutaway_l1..l3`, `int_01..12`):** Monumental 2-story North Skylit Atrium w/ donor wall & oak-and-steel feature stair, 800 MHz NMR cryostat + gantry, fume hoods & double-sink lab island benches, collaboration spine & elevators, NW prow conference/boardrooms, ADA tiled restroom, and 3-story SW glazed stairwell.

## Concrete Findings to Fix for `r02` (`10.0 / 10.0` Target)
1. **`EXT-1` — Upper NE 2F/3F North Face Material (`ext_01`, `ext_07`, `ext_08`, `ext_09` vs `official_01`, `sv_05`):**
   - Replace the red brick + giant 2-story North glass window on the 2F/3F volume rising behind the 1-story NE brick wing with **solid pale silver-white ACM panels across both its North and West faces** (keeping red brick on the East flank), matching `official_01_purdue_courtyard_hero.jpg` and `sv_05_north_harrison_west.jpg` 1:1.
2. **`EXT-2` — Solid SE South Brick Wall (`ext_05`, `ext_06` vs `sv_07`, `sv_09`):**
   - Remove the 3 invented horizontal windows from the South-facing SE 3-story brick wall (right of the tall South-Central ACM tower); in `sv_07` & `sv_09`, this South wall is solid unbroken red brick (the 2-story recessed lab window bay is only on the East facade). Re-stage `int_10` in an East-windowed faculty office overlooking the genuine East lab glass.
3. **`EXT-3` — NW Prow Grid, West Ribbon Contrast & Aerial/Apron (`ext_02..04`, `ext_09`, `ext_10`):**
   - Add the pale seafoam-mint opaque spandrel framing around the 3×2 punched dark vision window bays on the NW cantilevered prow (`ext_02` vs `sv_02`); increase contrast between pale seafoam spandrel bands and darker sky-reflective vision glass on the curved West facade (`ext_03`/`ext_04` vs `sv_03`/`sv_04`); pull `ext_10` slightly higher/wider so the South edge is not clipped, and trim the oversized rectangular gray concrete ground slab over the curved West/South lawns (`sv_02..04`, `esri_z20_hock.jpg`).
4. **`INT-1` — Stairwell Seam, Brick Bleeds, Partition Gaps & Inward Glass Reflection (`int_02`, `int_03`, `int_04`, `int_07`, `int_08`, `int_10`, `int_11`, `int_12`):**
   - Seal the horizontal gray masonry floor-slab seam on the right wall of `int_12` and terminate the floating lower oak wall handrail tip onto a wall return bracket.
   - Clad the raw red exterior brick peeking indoors at the Atrium East curtain-wall corner (`int_07`) and inside lab vertical window jambs (`int_02`, `int_04`) cleanly in plaster/aluminum.
   - Seal the vertical sky/light corner slit at far-right of `int_08`/`int_11` and close the abrupt left partition gaps cleanly to the curtain-wall mullions in `int_03`, `int_08`, and `int_11`.
   - Use `Geometry -> Backfacing` so inward-facing exterior glass is near-clear (eliminating strong indoor mirror reflections in `int_07` and `int_10`).
5. **`INT-2` — Furniture, Instrumentation & Room Craft (`int_01..06`, `int_08..11`):**
   - Soften/bevel sharp-edged Atrium & Spine sofas (`int_01`, `int_06`), replace rigid cube throw pillows with rounded cushions, and dress the bare coffee table with books/journals.
   - Replace tall rigid 2-board split chair backs (`int_03`, `int_08`, `int_10`, `int_11`) with smooth unified contoured ergonomic backrests.
   - Detail the blank solid white bench cubes (`int_02`, `int_04`, `int_09`) into recognizable benchtop centrifuges/microscopes and upgrade the plain box Titan Krios Cryo-EM + NMR console housings (`int_02`) with recessed viewport glass, control monitors/keyboards & cryo lines/LN2 dewars.
   - Add a ceiling luminaire + soap/paper-towel/waste accessories in `int_05` ADA Restroom, and enrich the East-windowed Faculty Office (`int_10`) with a desk pedestal, keyboards/mice, task lamp, rug & credenza.
