# University Lutheran Church (`massing_university_lutheran_church_20903f1`) — Second-Pass Revision `r01` Changelog

- **Building:** University Lutheran Church (ULu) & Fuël Coffee Shop, 460 Northwestern Avenue, West Lafayette, IN 47906 (Queue Rank 39)
- **Asset Path:** `modular/buildings/massing_university_lutheran_church_20903f1.blend`
- **Exported Collection / Scene:** `Asset_massing_university_lutheran_church_20903f1` / `Building_massing_university_lutheran_church_20903f1`
- **Asset Root & Coordinate Frame:** `AssetRoot_massing_university_lutheran_church_20903f1` at `(0, 0, 0)` (local meters matching exact manifest `placement_origin_xy_m = [223.3721466064453, 170.30205535888672]` and OSM way `301932784` orthogonal `-70.60°` SSE building frame)
- **Object & Portability Inventory:** `39` clean objects inside `Asset_massing_university_lutheran_church_20903f1` (`1` root empty + `20` procedural PBR mesh objects [`62,208` polys] + `18` calibrated native Cycles architectural area lights w/ `visible_camera=False`, `visible_glossy=False`, `visible_transmission=False`), `0` objects outside collection, `2` packed procedural canvas textures (`ULu_StainedGlass_Tex`, `ULu_Floral_Tex`), `0` external/unpacked images, `0` linked libraries.
- **Exact Local Bounds:**
  - `X`: `[-15.1943, +14.8714]` (`30.07 m`)
  - `Y`: `[-15.1432, +15.4660]` (`30.61 m`)
  - `Z`: `[-2.8400, +13.9400]` (`16.78 m`, exact manifest ridge peak `13.94 m`)
- **Final `r01` Asset SHA-256:** `327a177c3c228ab0acdacbca149a1442aae39467970c57eb710b92b9c5db5ae7`
- **Baseline Backup:** `audit/massing_university_lutheran_church_20903f1/second_pass/baseline/massing_university_lutheran_church_20903f1.blend` (`sha256: 0fce5502bd505fdaab11f5ca9c4b4506eacf54e8d21b29243aae06b46014cdc8`)

---

## Major Second-Pass Upgrades Over Baseline

### Exterior (Grounded in `ulu_full_building.jpg`, `fuelwest_entrance.jpg`, `ulu_visit_banner.jpg`, `aerial_wayback_2019..2022`)
1. **True Pitched Charcoal-Shingle Gable Roof:** Replaced the erroneous flat parapet roof of the baseline with the real continuous NNW–SSE pitched dark-charcoal architectural shingle gable roof (`ROOF_SLOPE = 0.258`, ridge `13.86 m`, dark-bronze ridge cap `13.94 m`) stepping cleanly over all 3 echelon Northwestern Ave bays, complete with dark-bronze eave fascias, gutters, raking gable coping, downspouts, watertight brick gable triangles, and flat-coped South End Wing (`Z = 11.75 m`).
2. **Authentic 3-Bay Stepped Northwestern Avenue Facade & Signage:**
   - Punched real recessed dark-bronze transparent glazing (`Transparent + Fresnel Glossy` passing daylight freely) across all 3 stepped bays: **6-pane Bay 1 (North)**, **5-pane Bay 2 (Center)**, and **4-pane Bay 3 (South)** with upper horizontal transom rails, projecting pale Indiana limestone lintels & sills, and **narrow 1-pane punched windows** in both step-back return walls (verified in `cc_lutheran_1.jpg` & `cc_lutheran_3.jpg`).
   - Moved `"UNIVERSITY LUTHERAN"` to its true Bay 1 spandrel position with the sculpted 3D **5-pipe organ/arch logo**, added crisp `"460"` entry transom numbers, moved the vertical `"fuël"` sign to its true Bay 3 South pier, added **twin sloped ribbed silver-aluminum entrance canopies on diagonal steel tie-rods** over all 3 ground bays, added the front black `"UNIVERSITY LUTHERAN"` monument sign & limestone patio apron, and added the 1-story NW corner brick wing.
3. **Authentic North Parking-Lot Entrance Portico & Office Vestibule (`fuelwest_entrance.jpg`):**
   - Built the 1-story flat-roofed brick North Entrance Portico w/ pale coping, `"UNIVERSITY LUTHERAN"` + 5-pipe logo on its fascia, flat pale soffit, recessed glazed doors, plus the adjacent recessed Office/Worship entry vestibule w/ pale lintel, dark storefront door, concrete threshold, and `"ULu OFFICE"` & `"The EXPONENT"` plaques.
4. **East Rear Lawn & South End Elevations:** Warm mottled Purdue red-brown brick, 3 continuous pale limestone belt courses, punched dark-bronze windows with 4-sided interior drywall reveals, rear service door, and 3 ground-level East lawn HVAC condensers (`aerial_wayback_2019`).

### Complete 4-Level Walkable Interior (100% Native Lighting, Grounded in `cc_lutheran_1..5.jpg` & `ulu_communion.jpg`)
5. **Level 3 — Vaulted Sanctuary (`Z = 7.45..13.5 m`):**
   - Sweeping curved natural ledgestone apse wall rising into vaulted cream plaster sealed into the curved **38-slat dark-walnut barrel-vault ceiling canopy**, vertical glowing cylindrical tube pendants, soaring suspended honey-oak cross, raised curved chancel dais w/ split dark-walnut communion rails & kneelers, sculpted honey-oak trapezoidal altar w/ crimson runner & open Bible, twin tapered oak floor candlesticks, matching oak pulpit w/ dark walnut cross & crimson stoles, processional cross, **backlit packed-texture stained-glass art mural** on East chancel-left wall, 3 spotlit carved honey-oak cross-relief plaques, dark-walnut organ console, octagonal carved limestone baptismal font, angled rows of dark-walnut linking sanctuary chairs w/ under-seat hymnals, dark-walnut baseboards, sloped cream Narthex partition, restrooms, elevator, and stair.
6. **Level 1 — Fuël Coffee Shop & Student Commons (`Z = 0.00..3.80 m`):**
   - Rich dark-walnut hardwood plank floor, **embossed metallic silver-tin ceiling tile inlay strips** w/ rows of conical white pendant shades, continuous blonde-maple window bar counters & black bar stools across all 3 stepped bays, mustard-yellow & cream modern lounge sofas/armchairs w/ dark backrests & black steel loop armrests around maple square coffee tables, round white high-top & bistro tables, **linear stone fireplace** w/ glowing ember bed, blonde mantel & packed botanical floral canvas painting, **Fuël Coffee espresso bar** w/ maple cabinetry, stainless espresso machine, glass pastry case & black overhead pendant beam, glazed aluminum North entry vestibule, church offices, restrooms, elevator, and stair.
7. **Level 2 — Campus Ministry Student Center & Offices (`Z = 3.80..7.45 m`):**
   - 3 East Pastor & Ministry Staff offices (maple desks, ergonomic 5-star caster chairs, monitors, tall bookshelves), Bay 1 Bible-study conference room, Bay 2/3 student lounges & study tables, central ministry hub & library shelf, restrooms, elevator lobby, and stair.
8. **Basement — ULu Fellowship Hall & Commercial Kitchen (`Z = -2.60..0.00 m`):**
   - Open Fellowship Dining Hall (banquet tables & chairs), stainless-steel Commercial Fellowship Kitchen (serving pass-through, prep island, commercial range & exhaust hood, double reach-in fridge), South Wing Student Rec Lounge (ping-pong table), restrooms, elevator, and **monolithic smooth-soffit closed-riser switchback concrete stairwell** connecting all 4 levels cleanly with zero raw exterior brick anywhere indoors.
