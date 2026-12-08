# Alpha Gamma Rho — Purdue Delta Chapter (`massing_house_301841253_f0b3be3`) — Second-Pass `revision_r02` Changelog

- **Asset Path:** `modular/buildings/massing_house_301841253_f0b3be3.blend`
- **Asset SHA-256:** `e98119e79e0eddbb5ce42eb731e5962acbc27329c056d726dcfe426ca40d3578`
- **Builder Script:** `modular/buildings/build_massing_house_301841253_f0b3be3_second_pass.py`
- **Review Script:** `audit/massing_house_301841253_f0b3be3/second_pass/render_agr_review.py`
- **Coordinate / Scene Contract:** Strictly preserved (`Scene = Building_massing_house_301841253_f0b3be3`, `Collection = Asset_massing_house_301841253_f0b3be3`, `Root = AssetRoot_massing_house_301841253_f0b3be3` at `(0,0,0)`, `placement_origin_xy_m = [-280.37159729003906, 346.0006408691406]`, `coordinate_frame = "local; master placement marker supplies XY origin"`).

## Strict Reopened Audit (`renders/inspection.json`)
- **Objects:** `51` (`8` portable procedural PBR meshes [`97,164` polygons], `42` native invisible Cycles `AREA` lights, `1` root empty)
- **Hygiene:** `0` stray objects, `0` cameras, `0 / 42` bad visible lights (`visible_camera = visible_glossy = visible_transmission = False`), `6` self-contained packed RGBA textures (`AGR_Addr607_Tex`, `AGR_Composite_Tex`, `AGR_CornerSign_Tex`, `AGR_Cornerstone_Tex`, `AGR_CrestBanner_Tex`, `AGR_SuiteArt_Tex`), `0` unpacked images, `0` external libraries
- **Exact Sorted Sweep-Line 2D-Clipped SAT (`<= 5.0 mm`, `area >= 0.005 m²`):**
  - `coplanar_overlap_count` (diff-material): **`0`** (down from `1`)
  - `same_mat_overlap_count` (cross-object): **`0`**
- **Exterior Glazing Occlusion Check:** **`0 / 85`** blocked panes
- **Exact Bounds:** `X = [-16.980, 12.700]` (`29.680 m`), `Y = [-19.866, 20.000]` (`39.866 m`), `Z = [-3.050, 13.350]` (`16.400 m`)

## All 5 `review_r01` Findings Resolved (`#223`)

1. **`EXT-1` (Exterior Materials, Arched Glazed Dormers/Lunettes, Rear Paneled Doors, SE Corner Sign & SW Privacy Fence — `ext_01..ext_10`):**
   - Deepened `AGR_Green_Letter` to rich dark forest green `(0.004, 0.036, 0.011)` and `AGR_Navy_Fascia` to deep colonial navy-slate `(0.008, 0.018, 0.040)` matching April 2026 Street View (`sv_01..sv_04`).
   - Added glossy dark reflective `AGR_Attic_Glass` shader and upgraded all **11 white arched roof dormers**, the **SE brick gable lunette**, and the **East portico apex fanlight** from flat light-blue louvers to dark reflective arched glazing framed by crisp white arched casings, mullions, and radial spokes.
   - Added `is_paneled_door=True` framed raised-panel colonial exterior doors (upper clear glass vision lite, raised lower panel, brass kickplate, dark-bronze lever handle & deadbolt) inside both the **NE North porch** (`ext_09`) and **NW West rear porch** (`ext_06`, `ext_08`).
   - Upgraded `AGR_CornerSign_Tex` (`1024×224`, darker toned limestone + crisp anti-aliased Roman serif engraved `ALPHA GAMMA RHO`, `ext_04`).
   - Replaced the light tan SW utility panel with a weathered brown-gray vertical cedar picket privacy fence (`AGR_Cedar_Fence` + `AGR_Cedar_Post`), top cap rail, and perpendicular West return closing the SW corner cleanly to the SW brick screen wall (`ext_05`, `ext_06`).

2. **`INT-1` (Stairwell Structural Support, Code-Compliant Guardrails, F1 Alcoves & Sealed F3 Ceiling — `int_01`, `int_11`, `plan_01..plan_03`):**
   - Added **twin full-height structural support columns + walnut header beam** under every switchback stair mid-landing (`add_switchback_stair`) — zero floating landings or unsupported flights.
   - Split the F1 `Y = 4.40` partition cleanly around both switchback stairwells (`st1` and `st2`) with dedicated North/side stairwell alcove enclosures so the Grand Foyer staircase and its mid-landing structural supports stand 100% unobstructed (`int_01`, `plan_01`).
   - Added `add_guardrail_run(...)` (`<= 0.105 m` baluster spacing) enclosing ALL open stairwell floor cutouts (`st1` and `st2`) on **F1, F2, AND F3** (East, West, and North sides on all floors, plus South-left drop-off on F3 leaving only the `[xm..sx1]` arrival gate open, verified in `int_11_f3_stair_landing.png` matching `@verifier-2`'s `probe_04`).
   - Sealed the F3 ceiling continuously over both stairwells (`_add_ceiling_plate(z3c, include_se=False, cut_stairs=False)`) with warm flush ceiling drum lights directly above both F3 shafts — zero dark roof void (`int_11`).

3. **`INT-2` (2F & 3F Community Bathrooms — Clear West Windows, Relocated North-Wall Showers & 3D Recessed Sinks — `int_06`, `plan_02`, `plan_03`):**
   - Re-laid out `add_community_bathroom` on both 2F and 3F so the **West exterior window wall is 100% open & unobstructed** (level horizontal subway-tile wainscot stops strictly at `0.80 m` below the `0.88 m` window sills).
   - Relocated both **full-height subway-tiled glass-enclosed walk-in showers** cleanly onto the **solid North interior wall** (`X = x0+0.72..x0+2.94`) with wall-mounted chrome showerheads, mixing valves, floor drains, limestone curb, stainless header, and chrome door pulls.
   - Rebuilt the **3-basin Shaker oak vanity** (`X = x0+3.18..x1-0.24`) with a **punched granite countertop** around **3 true 3D hollow recessed porcelain sink basins** (`15 cm` deep bowls with recessed chrome drains, hot/cold handles, curved goosenecks & soap pumps), bronze-framed mirror, linear LED vanity light, and centered East door clear of both vanity and South toilet stalls.

4. **`INT-3` (Subdivided Furnished F2/F3 Chapter Suites & Fully Programmed Basement — `int_07`, `int_09`, `int_10`, `int_12`, `plan_00..plan_03`):**
   - Added `add_wardrobe_and_suite_decor(...)` (walnut/oak 2-door wardrobe w/ brass pulls, woven area rug, framed `AGR_SuiteArt_Mat` Purdue Bell Tower campus art) and new packed painterly texture `AGR_SuiteArt_Tex` (`512×384`).
   - Subdivided F2 South, SE, North & NW wings with interior partition walls and cased oak doors into **9 distinct furnished Chapter Suites** (each w/ bed, desk/laptop/lamp/swivel chair, wardrobe, rug, framed art & dedicated ceiling drum light, `int_07`, `plan_02`).
   - Subdivided F3 South, North & NW wings into **6 distinct furnished F3 Chapter Suites** flanking the 24-bed Cold-Air Bunk Dormitory and stacked 3F Community Bathroom (`plan_03`).
   - Programmed the **Basement North Commercial Laundry** (`int_12`, `plan_00`: 6 front-loading washers/dryers w/ stainless bezels & dark glass drums, 2 oak folding tables w/ linen stacks, 2 stainless rolling carts, 2 bright 480W troffers), enriched the **Billiards Rec Lounge** (`int_09`: woven Oriental rug unifying leather sofas + coffee table, wall-mounted walnut cue rack w/ 5 maple cues, framed Purdue art, walnut baseboards), and upgraded the **Chapter Ritual Hall** (`int_10`: warm balanced Oriental chapter carpet strictly inside `ix_e` with zero green ceiling tint, walnut baseboards, forward-shifted lectern cleanly below the raised Delta Crest banner).

5. **`INT-4 & TECH-1` (Parlor Lighting/Coffered Beams/Hearth, Commercial Kitchen 3D Sinks & Oven Doors, Pure-Python Anti-Aliased Roman Serif Typography & `0 / 0` SAT — `int_01`, `int_02`, `int_04`, `int_10`):**
   - Brightened the **1F Formal Parlor** (`2 × 820W/780W` neutral-warm chandeliers + `440W` West drum), calibrated `AGR_Rug_Persian` to balanced antique-walnut/garnet Oriental weave eliminating pink/red ceiling GI wash, elevated the hearth grate/logs/multi-sphere glowing embers (`Emission = 18.0`), and attached coffered white ceiling beams flush to the ceiling (cleanly segmented Y-beams -> zero gap & zero SAT).
   - Upgraded the **1F Commercial Kitchen** (`int_04`) with **true 3D punched recessed double stainless commercial sink basins** (`26 cm` deep hollow tubs w/ chrome drains), **4 under-sink stainless cabinet doors w/ dark-bronze pulls**, and **framed gas range oven doors w/ tubular horizontal stainless handles**.
   - Upgraded `PixelCanvas` with a **100% pure-Python anti-aliased vector Roman serif renderer** (`draw_seg_aa`, `draw_arc_aa`, `draw_serif_text`) across all 6 packed textures (zero blocky 5×7 pixels, zero external PIL/font dependencies).
   - Resolved the residual `AGR_Plaster_Cream <-> AGR_Epoxy_Kitchen` SAT overlap and verified **`coplanar_overlap_count: 0`**, **`same_mat_overlap_count: 0`**, and **`blocked_glazing_count: 0 / 85`**.
