# WALC Independent Visual Review — Round 1 (`review_r01`)

- **Building:** Thomas S. and Harvey D. Wilmeth Active Learning Center (`walc`, Rank 1)
- **Reviewed Asset:** `modular/buildings/walc.blend` (saved `2026-12-07 16:01`, 6,390,109 bytes)
- **Asset SHA-256:** `0a99506ef61a973a359e1375582d841c2b7105743e611a8152e85e850b98687d`
- **Note on Script Timestamp:** `modular/buildings/build_walc_second_pass.py` was modified `2026-12-08 14:48`, newer than the saved `walc.blend`. Per independent-review rules, this review grades the **exact saved `modular/buildings/walc.blend`** on disk.
- **Reviewer:** `walc-grader` (fresh-open in Blender 5.3.0, Cycles OPTIX, 30 exterior/interior/cutaway renders)
- **Acceptance Standard:** **10.0 / 10.0** on BOTH exterior and interior (`AGENT.md` Dec 6–7, 2026 standard)

## Scores Summary

| Track | Score | Target | Status |
|---|---:|---:|---|
| **Exterior** | **5.10 / 10.0** | 10.0 | **FAIL — Needs revision** |
| **Interior** | **3.60 / 10.0** | 10.0 | **FAIL — Needs revision** |

### Exterior Breakdown (5.10 / 10.0)
| Criterion | Awarded | Max | Key Deductions |
|---|---:|---:|---|
| Windows & openings | 1.20 | 3.0 | Opaque metallic-mirror glass (-0.35); reading-room 8×7 jail-bar upper grid & 50/50 split (-0.35); North facade missing NW corner small stacked windows & recessed stair slot (-0.35); South blank canted bay & wrong window rhythm (-0.35); East SE 1-1-1-1-1 instead of 1-3-1 + missing door under east canopy + missing glazed stair tower (-0.40) |
| Signature architecture | 1.40 | 2.5 | Opaque flat canopies without outrigger/tie-rod framing & indoor booths protruding into outdoor west arcade (-0.30); pale recessed reading-room frames instead of bold projecting dark olive-bronze shadow boxes (-0.25); brick battlement/crenellation teeth under NE/SE east eaves & broken SW canted bay parapet tab (-0.30); east canopy over blank solid brick wall (-0.25) |
| Proportions, wings & roof | 1.40 | 2.0 | Open dark triangular valley gaps where central west hip joins N/S hips (-0.25); featureless light-gray flat roof & monitor instead of dark EPDM + coping/crickets (-0.20); 10-polygon roof lacking ridge/hip caps & flashing (-0.15) |
| Materials, color & depth | 0.55 | 1.5 | Brick renders washed-out pastel pink due to overly bright/wide white mortar in packed PNGs (-0.35); terracotta roof reads pale dusty mauve-pink (-0.20); flat untextured single-color limestone (-0.15); opaque mirror glass/canopies & pale west frames (-0.25) |
| Whole-building consistency | 0.55 | 1.0 | Severe dropoff on N/S/E facades, roof valleys, and glazing consistency (-0.45) |

### Interior Breakdown (3.60 / 10.0)
| Criterion | Awarded | Max | Key Deductions |
|---|---:|---:|---|
| Floor levels & slabs | 1.30 | 3.0 | Floating disconnected octagonal atrium columns with ~30–50 cm air gaps between floors & column ending mid-air under stair (-0.75); L1 lounge booths clipping through exterior west glazing into outdoor arcade (-0.50); pole standing on Hiler Theater stage, brick bleeding through theater walls, floating East L1 tiered risers (-0.45) |
| Layout follows evidence | 1.40 | 3.0 | Missing elevator lobby (`turner_002.jpg`), restrooms, and framed interior doors (-0.45); missing continuous floor-to-ceiling interior glass curtain walls into L2 library stacks & L3 colorful classrooms + missing L2 atrium computer workstations (-0.50); missing `interior_layout.md` / `coverage_matrix.md` (-0.35); L1 West Commons mispositioned & missing heritage wall/cafe (-0.30) |
| Signature interior spaces | 0.45 | 2.0 | Central Atrium: giant brick-textured fake mural (`TEX_BRICK`), opaque solid gray guardrails, floating columns, opaque clerestory, bare L3 walkway (-0.55); Hiler Theater: pitch-dark, circular ceiling shadow artifact, 6-poly flat box curtain, pole on stage, no LED coffer ceiling/panels/podium (-0.45); Grand Reading Room: opaque black-mirror windows, crude L-slab chairs, flat 8-poly ceiling, blank painting (-0.30); L1 West Commons: missing wood-slat ceiling bays with track lights & sculpted red pod chairs (-0.25) |
| Materials, ceilings & lighting | 0.45 | 2.0 | 100% opaque `WALC_SP_Glass` & `WALC_SP_Rail_Glass` (-0.65); `TEX_BRICK` misused on Boilerhouse mural & bathroom-tile carpet (-0.35); missing ceiling grids/LED coffers/wood slats & dark theater (-0.30); exterior booth clipping & theater brick bleed (-0.25) |

## Gates
- `correct_identity`: **PASS**
- `saved_file_reopen`: **PASS** (Blender 5.3.0, 51 objects, 49 meshes, 89,312 polys)
- `expected_collection_export`: **PASS** (`Asset_walc`, `Building_walc`, `AssetRoot_walc` identity)
- `portable_dependencies`: **PASS** (0 linked libs, 0 missing/unpacked images; packed brick PNGs should have project-relative paths on rebuild)
- `no_footprint_scale_regression`: **PASS** (GIS FID906 & 2018 LiDAR heights verified)
- `adequate_reference_coverage`: **FAIL** (missing `coverage_matrix.md` & `interior_layout.md`)
- `no_unresolved_material_discrepancy`: **FAIL**

## Prioritized Fix List for `@walc-builder`

### Priority 1 — Critical Structural, Glazing & Material Overhaul (Both Exterior & Interior)
1. **Replace opaque mirror glass (`WALC_SP_Glass`, `WALC_SP_Rail_Glass`, `WALC_SP_Canopy_Verdigris`) with realistic architectural glass:**
   - Exterior glass: sky-reflective semi-transparent glass (Cycles glass/transparent mix with Fresnel, slight blue-gray tint, calibrated so interiors read subtly in daylight without ceiling-light blowout and daylight illuminates the Reading Room & Atrium!).
   - Interior glass & atrium guardrails (`WALC_SP_Rail_Glass`): clear/lightly fritted translucent glass with stainless steel top handrails — NO opaque solid gray walls!
   - Entrance canopies (`WALC_SP_Canopy_Verdigris`): translucent blue-green laminated architectural glass with dark steel outrigger brackets, purlins, and diagonal tension tie-rods bolted to the limestone frieze (`purdue_2026_entry.png`).
2. **Fix Brick, Roof Tile, Limestone, and Bronze Frame Materials:**
   - Regenerate packed `walc_brick_running.png` and `walc_brick_basketweave.png` with **deep rich variegated Purdue reddish-brown/russet brick** and **narrower warm-tan/medium-gray mortar** (eliminating the washed-out pastel pink cast in `cal_01`/`cal_02`), and set project-relative image paths before packing.
   - Deepen `WALC_SP_Roof_Tile` to rich warm burnt terracotta (`purdue_2017_day.jpg`) and add 3D hip/ridge caps, valley flashing, and roof valley closure.
   - Give `WALC_SP_Limestone` subtle honed ashlar block joints, warm cream-buff tonal variation, and fine bump (`purdue_2026_entry.png`).
   - Darken `WALC_SP_Frame_Bronze_Taupe` to deep olive-charcoal bronze and project the 7 reading-room shadow-box frames boldly forward (~0.4 m).
3. **Fix Interior Structural Clipping & Floating Columns:**
   - Rebuild all atrium columns as continuous, smooth-shaded (24–32 seg) full-height round architectural concrete columns cleanly connecting floor slabs from L1 to roof beams — **zero air gaps**, **zero collision with stairs**!
   - Pull L1 West Commons booths (`WALC_SP_Interior_fabric`) inside the building envelope (`X > -7.2`) so nothing protrudes through the west glazing into the outdoor arcade!
   - Remove the stray vertical pole on the Hiler Theater stage, eliminate exterior brick bleed through theater walls, and build solid stepped riser tiers under the East L1 tiered classroom!

### Priority 2 — Exterior Architectural Accuracy (All 4 Facades + Roof)
4. **West Reading-Room Window Divisions (`bsa_exterior.webp`, `purdue_2026_entry.png`):** Replace the 8×7 upper prison lattice and 50/50 split with the real ~65% lower / ~35% upper proportions: 4 tall lower lights (thick central mullion + 1 low sill muntin) and clean 2×4 upper panes.
5. **North Elevation (`purdue_2018_facade.jpg` V02):** Replace the uniform 7-bay strip pattern with the real composition: NW brick corner bay with 2 small stacked single windows (L2/L3), recessed dark vertical stair slot, then 4 tall 2-story vertical window bays + NE corner brick bay.
6. **South Elevation (`gallery_southeast_dean_2021.png` V09):** Glaze the SW chamfered/canted bay with multi-face tall curtain-wall glazing + brick piers/spandrels; replace the invented alternating wide/narrow south rhythm with the real 6 narrow vertical windows + SE paired corner windows and stepped retaining wall/plaza interface.
7. **East Elevation (`gallery_southeast_dean_2021.png` V09):** Fix SE east face to real 1-3-1 window grouping, build a real recessed ground-floor glazed entrance door + steps directly under the canopy (never a canopy on blank brick!), add the 3-story glazed stair tower return, and **delete the brick battlement/crenellation teeth** sticking up under the NE & SE east eaves (and the stray tab on top of the SW canted bay).
8. **Roof Geometry (`aerial_world_imagery.png` V10, `purdue_2017_day.jpg` V03):** Close the open triangular valley gaps where the West reading-room hip meets the North & South hips; make the central flat roof dark charcoal EPDM membrane with perimeter coping, drainage crickets, and detailed clerestory monitor cap/mullions; add hip/ridge caps to the terracotta roof.

### Priority 3 — Signature Interior Spaces & Documentation (Matching `turner_002..005.jpg`)
9. **Central 3-Story Clerestory Atrium (`turner_002.jpg`, `turner_004.jpg`):**
   - Replace the brick-textured mural with a realistic historic Boilerhouse sepia photographic/procedural mural image (packed into `.blend`).
   - Open the atrium east walls with continuous floor-to-ceiling dark-framed interior glass curtain walls revealing the L2 library stacks and L3 colorful orange/lime active-learning classrooms.
   - Rebuild monumental stairs with solid landings, stringers, treads, and translucent fritted glass balustrades with stainless handrails; add L2 atrium computer workstations (white tables, monitors, keyboards, ergonomic chairs); add the elevator lobby at the end of the atrium and restrooms on L1–L3; furnish the L3 walkway (`turner_004.jpg`) with glass-walled study rooms, diagonal steel braces, and cafe lounge tables/chairs.
10. **Grand Reading Room (`purdue_2026_entry.png`, Google Maps thumbnails):**
    - Replace crude L-slab chairs with proper 3D wooden/upholstered reading chairs (legs, backrest, seat), upgrade table lamps & hanging pendants, model real 3D wood-slat acoustic ceiling coffers + detailed steel roof trusses, and add a framed historic mural/painting on the end wall.
11. **Hiler Theater (`turner_005.jpg`):**
    - Model pleated/draped golden-amber stage curtain, recessed black ceiling coffers with bright linear white LED strip fixtures and ceiling projectors, acoustic beige/charcoal wall panels, wooden lectern/podium, curved tiered aisles with wood-end theater seats, and properly balanced theater lighting.
12. **Level 1 West Commons (`turner_003.jpg`):**
    - Add modular wood-slat acoustic ceiling panels with track spotlights, sculpted red curved acoustic pod chairs along the west windows, modular banquette booths cleanly inside the glass, striped gray/teal/chartreuse commercial carpet (no bathroom-tile brick node!), and wood-paneled heritage display wall.
13. **Documentation & Coverage:** Add `audit/walc/second_pass/coverage_matrix.md` and `audit/walc/second_pass/interior_layout.md` (explicitly labeling verified vs estimated areas and documenting basement Z=-5.0 m scope).
