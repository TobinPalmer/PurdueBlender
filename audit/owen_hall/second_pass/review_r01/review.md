# Independent Visual Review — R149 Richard Owen Residence Hall (`owen_hall`) `r01`

- **Reviewer:** `v-1` (independent visual reviewer)
- **Reviewed Asset:** `modular/buildings/owen_hall.blend` (`5,841,374` bytes)
- **Verified Disk SHA-256:** `bb910cad65dd3f8132d29e221557e4256016f2fc57c1be5a05fd54606b65ca8f` (exact match to `r01/fresh_open_check.json` and builder report)
- **Render Freshness Check:** **26 / 26** PNG renders (`ext_01..10`, `plan_00..03`, `int_01..12`) strictly post-date the saved `.blend` (`dt = +522.1 s` to `+3217.6 s`, `0` older)
- **Scores:** **Exterior `8.85 / 10.0`** · **Interior `8.20 / 10.0`** · **Gates `6 / 7 PASS`** · **Verdict: `REVISE (r02 required)`**

## Strengths Verified
- **Spot-On Massing, Footprint & LiDAR Heights (`2.0 / 2.0`):** Exact Purdue GIS `OBJECTID 38` H-plan with **2 true open-air inner courtyards/lightwells**, **4 enclosed corridor bridges**, **6 proud projecting glazed limestone stairwell towers** (`10.42 m`), `10.14 m` 4-tier wings, `5.68 m` Central Commons + `6.75 m` South mechanical screen bar, `6.16 m` SE all-limestone entrance pavilion, and `4.22 m` North loading dock (`ext_10` vs `esri_z19_aerial_clean.png`).
- **Clean Technical Hygiene (`6/7` Gates PASS):** `0/0` strict 2D-clipped polygon SAT overlaps, `0/1,232` blocked exterior glazing, `0/489` bad visible lights, `0` stray objects/cameras/fonts, `6/6` packed RGBA textures, `26/26` fresh post-save renders.

## Concrete Findings to Fix for `r02` (10.0 / 10.0 Target)

### Exterior (`8.85 / 10.0`)
1. **`EXT-1` — Exterior Glazing Blowout + Inward Mirror Reflection + Material Calibration (`-0.95` across `windows_openings`, `materials_colour`, `consistency`):**
   - **Two-Sided `Backfacing` Architectural Glass:** Across `ext_01..07` and `ext_09`, dorm/stairwell/entrance windows blow out to milky white/beige from interior bounce/lights, while from inside (`int_02`, `int_10`, `int_12`) the same shader reflects the interior back like a mirror! Switch `OWEN_Glass_Exterior` to use `Geometry -> Backfacing` + `Light Path -> Is Shadow Ray`:
     - Outward-facing (`Backfacing == 0`): dark cool-tinted sky-reflective architectural glass (`Fresnel` sky reflection + low transmission so windows read dark/reflective against bright silver-aluminum awning sash bars, matching `official_owen_exterior_purdue.jpg`, `sv_04`, `sv_05`, `sv_12`).
     - Inward-facing (`Backfacing == 1`): near-clear glass (`~92%` transparent, minimal reflection) so `int_02`, `int_10`, and `int_12` look cleanly outdoors with zero interior mirror reflections.
   - **South Loggia Basement Mullions (`ext_02`):** Add horizontal silver-aluminum awning sash bars to the 7 lower-level basement windows (`sv_01`, `sv_11`) and dark-tinted glazing + crisp dark bronze/charcoal frames on the SE Limestone Entrance curtain wall (`sv_01`).
   - **Brick, Teal Spandrel, Limestone & Roof Calibration:** Deepen sunlit Purdue red brick (currently pale pinkish-salmon in `ext_05`/`ext_09`) while lifting shadow albedo/roughness variation so shaded brick (`ext_03`/`ext_04`/`ext_07`/`ext_08`) shows warm brick texture instead of flat near-black brown; deepen teal porcelain spandrel slightly under direct sun (`sv_04`/`sv_12`); warm the chalk-white Indiana limestone to buff-tan (`official_owen_exterior_purdue.jpg`); add weathered gravel/EPDM roof texture & curb detail in `ext_10` (`esri_z19_aerial_clean.png`).
2. **`EXT-2` — Exterior Stairwell Entry & North Dock Contrast (`-0.25` in `signature_architecture`):**
   - Give all 6 exterior stairwell concrete steps/cheek walls weathered medium-gray concrete and exterior handrails darker brushed galvanized/charcoal steel (`ext_06` vs `official_owen_exterior_purdue.jpg`) so the top+mid rails and posts read cleanly against the stairs and white entry doors.
   - Enhance contrast on the North Loading Dock (`ext_08` vs `sv_08`): crisp dark rubber vertical dock bumpers, steel dock guardrails, and legible red-brick texture on the North facade.

### Interior (`8.20 / 10.0`)
3. **`INT-1` — Stairwell Balustrade Geometry Bug + Baseboard / Trim / Interior Wall Bleed (`-0.35` in `floor_levels_slabs`):**
   - **`int_12_glazed_stairwell_s2w.png`:** Fix the upper ascending stair balustrade whose dark bottom rail currently floats horizontally in mid-air and overhangs past the stair soffit corner—make both top and bottom rails slope parallel to the stair stringer with vertical balusters seated cleanly into the stringer, and add a continuous inner-well guardrail along the lower descending flight.
   - **`int_09_west_1f_corridor.png`:** Close the missing baseboard segment on the left wall before the first doorway.
   - **`int_03_lounge_piano_art.png`:** Cleanly trim the dark beam/soffit gap visible above the SW corridor link portal header.
   - **`int_07_rec_media_foosball.png`:** Replace the raw exterior ashlar limestone block bleeding onto the interior back-right basement wall around the window with clean interior painted drywall/trim.
4. **`INT-2` — Sparse / Under-Furnished Central Commons & Lower-Level Rooms (`-0.45` in `layout_evidence`, `-0.50` in `signature_spaces`):**
   - **Central Laundry (`int_08`, `plan_00`):** Break up the cavernous empty floor—add paired central folding islands/counters, a utility sink w/ gooseneck faucet, waiting bench, rolling laundry baskets/bins, trash/lint receptacles, crisp wall `"LAUNDRY"` signage, and balanced multi-troffer ceiling lighting.
   - **Hussar Club Rec Lounge (`int_06`, `int_07`, `plan_00`):** Add warm walnut wainscot paneling along the walls, structural columns, a Purdue/Hussar Club trophy & memorabilia display case, additional pub tables/stools/lounge seating + vending/board-game zone, and warm ceiling lighting so the hall feels authentically inhabited.
   - **Main Lobby (`int_01`) & Utility/Service Zones (`plan_00`, `plan_01`):** Add a brushed-aluminum resident mailbox bank & package room shelving, front-desk keyboards/lamps/brochure stand/staff chairs, warm ceiling soffit/architectural lighting, and plausible storage/mechanical equipment in the 1F North service core and Lower NE room.
5. **`INT-3` — Interior Prop, Fixture & Material Craft Polish (`-0.50` in `materials_lighting_glazing` + part of `signature_spaces`):**
   - **South Lounge (`int_02`, `int_03`):** Upgrade the upright piano (white+black keybed, music desk w/ sheet music, brass pedals, paneled front), soften/bevel sofa cushions + add throw pillows & tabletop books/plants/side lamps, and enrich the bare ceiling with evenly spaced architectural luminaires/coffers.
   - **Study Center (`int_04`):** Stock the right-wall bookshelf with colorful books/binders (currently an empty grooved beige box), add keyboards/mice/printer kiosk, frame a marker-equipped whiteboard + wall art, and add a borrowed-light glass partition/frame.
   - **Kitchenette (`int_05`):** Replace the solid dark-gray cube "coffee maker" (add real carafe/body) and empty white cylinder "fruit bowl" (add fruit!), model true recessed-panel Shaker cabinet doors (stiles + rails + recessed center panel), add a stainless range hood over the stove, and light/finish the visible rear room.
   - **Residential Corridor (`int_09`):** Add foreground ceiling troffers, a glowing `EXIT` sign, clearly readable engraved bronze room-number plaques, and realistic brass L-handle locksets/kickplates.
   - **Dorm Room (`int_10`):** Upgrade to full-length twin beds with plump pillows & folded throws, desks with drawer stacks & desk lamps, grounded 4-legged contoured chairs, pinned notes/posters on the bulletin board (not a blank teal rectangle), and warm dorm LVT/wood/carpet flooring (not stark white bathroom tile).
   - **Community Restroom (`int_11`):** Upgrade the sharp 90° blocky pipes to curved chrome gooseneck faucets, and re-angle the camera / widen the open stall view so both a 3D porcelain toilet and a tiled shower stall w/ chrome showerhead are clearly visible in the render!
