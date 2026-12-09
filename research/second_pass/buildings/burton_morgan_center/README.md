# Rank 157: Burton D. Morgan Center for Entrepreneurship (`burton_morgan_center`) — Second-Pass Research Dossier

## 1. Building Identity & GIS / Manifest Contract

| Field | Value |
|---|---|
| **Rank** | 157 |
| **Building Name** | Burton D. Morgan Center for Entrepreneurship (`MRGN`) |
| **Asset ID** | `burton_morgan_center` |
| **Asset Kind** | `detailed` (`local_coordinates = True`) |
| **Asset File** | `modular/buildings/burton_morgan_center.blend` |
| **Manifest Scene** | `Scene` |
| **Manifest Collection** | `Asset_burton_morgan_center` |
| **Root Empty** | `AssetRoot_burton_morgan_center` at `(0.0, 0.0, 0.0)` |
| **Manifest Placement Origin (XY m)** | `[-775.751, -404.568]` |
| **Street Address** | 1201 Mitch Daniels Blvd., West Lafayette, IN 47907 (Discovery Park) |
| **Purdue GIS Feature** | ArcGIS `BuildingShapesZip4` FeatureServer Layer 0, `FID = 80`, `GlobalID = {C103E2E9-A417-4A37-BD4E-BD9786DA6F9E}` |
| **Architect** | Goody Clancy & Associates (Boston, MA) |
| **Completed / Dedicated** | Completed April 2004; Dedicated October 21, 2004 |
| **Architectural Recognition** | 2005 Boston Society of Architects (BSA) Design Excellence Honor Award; *American School & University* 2005 Architectural Portfolio |
| **Gross Area / Stories** | ~31,000 sq ft; **2 occupied stories** plus sculptural rooftop daylight clerestory monitor |
| **GIS Vertical Fields** | `F01 = 0 ft`, `F02 = 15 ft` (4.57 m), `R = 28 ft` (8.53 m), `Extrution = 38 ft` (11.58 m). (`NUM_LEVELS = 5` / `CountOfFLO = 5` in GIS reflects internal sub-level codes and conflicts with official 2-story architecture.) |
| **GIS Local Footprint Bounds** | `X: [-12.694, +12.695]` m (25.39 m wide), `Y: [-29.185, +29.185]` m (58.37 m long) |

### Dual-Axis Footprint Geometry (GIS FID 80)
The GIS 76-vertex footprint captures Goody Clancy's signature **dual-axis geometry**:
1. **Main North–South Axis (North/West Wing):** West facade runs true N–S along `X ≈ -11.74` m (with three protruding vertical window bays extending to `X ≈ -12.35` m), returning east at the stepped north end (`Y = 29.18` m and `Y = 24.48` m).
2. **Angled South Pavilion & Discovery Mall Axis (S-frame, `+6.912°` CCW):** The south pavilion (`P_SW = (-11.487, -29.185)` to `P_SE = (11.901, -26.350)`, length `23.56` m) and central atrium align with the Discovery Mall axial geometry.
3. **Angled East Wing Wall (E-frame):** Runs from `V8 = (12.695, -15.202)` to `V7 = (7.647, 24.731)` (length `40.25` m), angled slightly west-of-north to align with the curving Discovery Park access road visible in Esri aerial imagery.

---

## 2. Collected Primary Visual & Official Sources

All reference imagery and source records are archived in `audit/burton_morgan_center/second_pass/sources/`:

1. **`purdue_dedication_image_2004.jpg`** — Official Purdue News Service photograph (David Umberger, 2004, `https://www.purdue.edu/uns/images/+2004/burton-morgan2213.jpg`). High-resolution SW oblique showing the 2-story SW glass pavilion with warm champagne-taupe composite frame, 7 deep vertical anodized aluminum west fins, south horizontal brise-soleil sunshades, SE red-brick volume with narrow vertical corner window, sloped pale-sage aluminum west wing with 3 protruding taupe window bays and cantilevered west canopy, low east–west red-brick garden screen wall with limestone cap, and battered ribbed-aluminum & glazed rooftop monitor.
2. **`purdue_official_centers_image_2026.jpg`** — Official Purdue Office of Research dusk photograph (`https://research.purdue.edu/about/institutes-and-centers/`). Confirms current exterior glazing, warm interior glow in the 2-story pavilion and rooftop clerestory monitor, and SW plaza context.
3. **`schooldesigns_511as193a-1.jpg`** — Goody Clancy / School Designs SW oblique dusk view showing the sloped sage-silver west wing, 3 vertical taupe bays, west canopy, brick garden wall, and illuminated glass pavilion.
4. **`schooldesigns_511as193b-1.jpg`** — Goody Clancy / School Designs East/SE dusk view showing the Purdue red-brick east wing facing Discovery Mall, recessed 2-story glazed east main entrance, cantilevered V-folded butterfly steel canopy, single punched windows adjacent to the entry, and two multi-bay 2-story ribbon window banks with dark grey spandrel bands.
5. **`schooldesigns_511as193c-1.jpg`** — Goody Clancy / School Designs West elevation closeup showing the pale-sage horizontal-scored west wing, brushed-silver horizontal-ribbed atrium tower with square upper monitor window, recessed double-door west atrium entry, concrete entry walkway, low red-brick wall running east–west on the north side of the walk, and the 7-bay deep-fin west curtain wall of the SW pavilion.
6. **`schooldesigns_511as193d-1.jpg`** — Goody Clancy / School Designs East main entrance closeup showing the recessed 2-story glazed curtain wall entry, V-folded asymmetrical butterfly canopy on a single teal/blue-gray steel column (sloping upward to the north), dark teal vertical scupper/rain-leader channel on the south brick pier, limestone dedication plaque on the north brick pier, and glowing glazed east lantern face of the rooftop monitor above.
7. **`purdue_interior_2006.jpg`** — Official Purdue News Service interior photograph (`https://www.purdue.edu/uns/images/+2006/morgan-entcenter-int2.jpg`). Shows the 2-story daylit atrium, 2F white-fascia mezzanine bridge with glass balustrades and blonde wood top rail, blonde maple/birch architectural wall panels with horizontal dark walnut reveal strips, stainless-steel stair rail, long north–south corridor, and floor-to-ceiling glass-fronted collaborative offices/suites with warm recessed/cove lighting.
8. **`esri_aerial_mrgn.jpg`** — Esri World Imagery high-resolution orthophoto centered on MRGN (`40.42376°N, 86.92284°W`). Confirms exact dual-axis roof geometry, bright light-grey/white roof membranes (clean sloped west roof + flat east wing roof with drain valleys + angled south pavilion roof + rooftop monitor), the east–west orientation of the west brick screen wall separating the parking lot from the SW patio, and curving east Discovery Park drive/walkways.
9. **`gis_feature_80_query_2026-10-25.json`** — Official Purdue ArcGIS FeatureServer FID 80 polygon and attribute record.
10. **`purdue_dedication_2004.html`**, **`schooldesigns_goody_clancy_project.html`**, **`purdue_research_centers.html`** — Official Purdue and architect project descriptions documenting the 31,000 sq ft program, 2-story layout, 72–80-seat tiered lecture hall (Room 121), conference/boardroom spaces, collaborative incubator suites, and Discovery Park gateway role.

---

## 3. Architectural Elevation & Material Breakdown

| Element | Real Photo / Aerial Evidence | Target Second-Pass Specification |
|---|---|---|
| **East Wing & SE Volume** | Deep russet-red Purdue running-bond brick; dark zinc parapet coping; 2 multi-bay 2-story ribbon windows with dark spandrel band + single punched windows; recessed 2-story glazed main entrance. | `MRGN_RedBrick` (procedural running-bond brick + bump, deep russet calibrated for AgX), `MRGN_DarkZinc` coping, `MRGN_Spandrel`, `MRGN_AnodizedAlum` mullions, single-sheet `MRGN_Glass_Ext` (Backfacing + Fresnel). |
| **East Entrance Butterfly Canopy** | Iconic V-folded cantilevered steel canopy on single teal/blue-gray steel column (`schooldesigns_511as193d-1.jpg`), tilting higher toward north; dark teal rain-leader scupper on south pier; limestone plaque on north pier. | Modeled V-folded dual-wing canopy w/ `MRGN_BlueSteel` column, `MRGN_AnodizedAlum` soffit/fascia, `MRGN_DarkZinc` top deck, soffit LED linear light, `MRGN_BlueSteel` scupper channel, and north-pier limestone dedication plaque. |
| **SW 2-Story Glass Pavilion** | Warm champagne-taupe composite aluminum frame; 7 tall narrow west curtain-wall bays with deep projecting silver fins; 6 broad south bays (two 3-bay groups) with projecting horizontal aluminum brise-soleil sunshades; recessed glazed door slot between pavilion and SE brick block. | `MRGN_TaupePanel` composite fascia/piers, 7 west bays w/ projecting `MRGN_AnodizedAlum` fins, 6 south bays w/ horizontal aluminum sunshades + dark brackets, translucent upper transom/spandrel rhythm, clear-to-interior glazing. |
| **West Sloped Wing** | Pale sage-silver horizontal-scored aluminum composite cladding sloping smoothly down from south (`Z = 10.65` m) to north (`Z = 8.35` m); 3 protruding warm-taupe vertical window bays with dark side returns; cantilevered west flat canopy on round column; north brick return block. | `MRGN_SageMetal` horizontal composite panels, 3 protruding `MRGN_TaupePanel` bays w/ recessed narrow 1F/2F windows & dark zinc side fins, cantilevered west canopy, north red-brick corner volume. |
| **West Garden Screen Wall** | Low red-brick wall with limestone coping extending east–west from just south of the west canopy, screening the parking lot from the SW plaza (`purdue_dedication_image_2004.jpg`, `schooldesigns_511as193c-1.jpg`, `esri_aerial_mrgn.jpg`). | East–west `MRGN_RedBrick` wall (`Z = 0..1.56` m) capped with `MRGN_Limestone` coping (`Z = 1.57..1.66` m) flanking the north side of the west atrium concrete entry walk. |
| **Rooftop Clerestory Monitor** | Battered brushed-silver horizontal-ribbed aluminum volume rising to `Z = 11.65` m (`38.2` ft = GIS `Extrution = 38`); square window on west ribbed face; long multi-bay south clerestory glazing; glowing east glazed lantern face. | `MRGN_MonitorMetal` ribbed aluminum cladding, 7-bay south clerestory + 3-bay east glazed lantern + west square window, gently pitched light-grey roof cap. |
| **Roof Decks (Esri Aerial)** | Bright light-grey/off-white clean TPO membrane on south pavilion and east wing, plus clean light-grey sloped west wing roof (minimal low-profile roof vents/hatch, no bulky dark fenced yard). | Light-grey weathered TPO membrane (`MRGN_RoofMembrane`, value ~0.58–0.65) matching `esri_aerial_mrgn.jpg`, clean sloped west roof deck, subtle roof drains, low-profile rooftop vents & roof hatch. |

---

## 4. Interior Program & Finishes (2 Stories, ~31,000 sq ft)

Grounded in `purdue_interior_2006.jpg`, Purdue Office of Research directory, and Goody Clancy's project profile:
- **Central 2-Story Monitor-Lit Atrium (1F & 2F):** Terrazzo floor (`MRGN_Terrazzo`), monumental blue-steel & white-oak open-riser staircase, 2F white-fascia mezzanine bridge with frameless glass balustrades & oak handrail (matching `purdue_interior_2006.jpg`), blonde maple wall paneling with horizontal walnut reveal strips, reception/welcome desk, Burton D. Morgan architectural dedication plaque, illuminated building directory board, seating bench, and potted interior plants.
- **1F SW Glass Pavilion — Morgan Café & Collaboration Lounge:** Woven architectural rug, beveled modern sofas with accent pillows, walnut coffee table with books, espresso/café counter with quartz top, espresso machine, pastry display case, café menu board, and maple bistro tables with chairs.
- **1F SE Pitch Boardroom:** Walnut conference table with 10 executive chairs, wall-mounted Purdue Foundry Venture Review display screen, and walnut/quartz credenza.
- **1F Room 121 — 78-Seat Tiered Lecture Hall (Double-Height West Core):** 6 carpeted tiers with 13 navy upholstered auditorium seats per tier (`78` seats, matching Purdue's 72–80 seat specifications), maple writing tables with walnut modesty panels, raised oak stage with lectern/display, dual high-contrast Purdue Entrepreneurship presentation screens, and suspended maple acoustic ceiling clouds with integrated linear LEDs.
- **1F NW Innovation Realization Lab:** 4 maple prototyping workbenches with equipment/monitors and ochre stools, plus dry-erase venture roadmap whiteboard.
- **1F & 2F East Glass-Fronted Incubator / Foundry Office Suites:** 5 glass-fronted suites per floor (10 total) along the east ribbon-window corridor (matching `purdue_interior_2006.jpg`), each with maple desk, dual monitors, ergonomic office + guest chairs, and walnut bookcase.
- **2F SW Glass Pavilion — Discovery Park Venture Commons:** Lounge seating group on woven rug, collaborative maple conference table with teal chairs, and warm oak architectural ceiling baffles.
- **2F SE Purdue Foundry Executive Suite:** Walnut executive conference table with 8 navy chairs and presentation screen.
- **2F NW New Ventures Seminar Studio:** U-shaped maple seminar tables with 13 ochre chairs and presentation display.
- **1F & 2F Stacked ADA Multi-Stall Restrooms:** Ceramic tile floors, quartz multi-sink vanities with mirrors and brushed-steel faucets, partitioned toilet stalls (including open-door view for depth) with porcelain fixtures.

---

## 5. Technical Quality & Verification Gates

Every saved revision of `modular/buildings/burton_morgan_center.blend` must satisfy:
- **Manifest integrity:** Scene `"Scene"`, collection `"Asset_burton_morgan_center"`, root empty `"AssetRoot_burton_morgan_center"` at `(0, 0, 0)`, 0 cameras, 0 fonts, 0 external libraries, 0 unpacked images.
- **Lighting integrity:** 100% native Cycles invisible area lights (`visible_camera = False`, `visible_glossy = False`), 0 `bad_visible_lights`.
- **Geometry integrity:** `0` SAT different-material coplanar overlaps (`<= 6.0 mm`, `>= 0.005 m²`), `0` SAT same-material overlaps, `0` blocked exterior glazing panes.
- **Visual proof:** 10+ exterior renders (SW hero, W/N/E/S elevations, NW/NE/SE obliques, aerial, east entrance closeup) + 12 interior room views + 2 orthographic floor-plan cutaways, all rendered strictly AFTER the final `.blend` mtime and visually verified against the 8 archived reference photos/aerial.
