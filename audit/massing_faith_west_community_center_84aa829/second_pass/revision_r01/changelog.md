# R196 Faith West Community Center (`massing_faith_west_community_center_84aa829`) — Second-Pass `revision_r01` Changelog

- **Asset:** `modular/buildings/massing_faith_west_community_center_84aa829.blend`
- **Builder:** `modular/buildings/build_massing_faith_west_community_center_84aa829_second_pass.py`
- **SHA-256:** `53178ee83f2395e4eb433111b2a88ff79623319037a3611892c07f826beabb00` (`2,451,685` bytes)
- **Blender Version:** Blender 5.3.1 (`6dba84d904e6`)
- **Primary Sources:** 23 geospatial + 4K architectural photography sources (`audit/massing_faith_west_community_center_84aa829/second_pass/sources/`, committed at `ec8ed4ae`) + 5-file dossier (`research/second_pass/buildings/massing_faith_west_community_center_84aa829/`).

## Summary of Second-Pass Rebuild (`revision_r01`)
Completely replaced the schematic first-pass massing with a museum-grade, OSM Way `743763888`-registered 4-zone exterior and complete 4-story furnished interior:

### Exterior Architectural Fidelity
1. **NW Café Literato Wing & Outdoor Patio (`u=0.0..19.32, v=63.50..82.32`):** 1-story russet-red brick wing with dark-bronze commercial storefront glazing, projecting pale-limestone entrance portal, white TPO roof with 2 curbed RTUs, concrete patio plaza, low brick/limestone perimeter seat wall, 6 orange patio umbrellas with round tables & 4-leg outdoor chairs, pedestrian light poles, and the iconic giant orange 3D stacked **`CA / FE`** sculpture seated on its concrete plinth.
2. **West-Central 2-Story Basketball Gymnasium (`u=14.95..36.00, v=42.56..63.50, Z=0..7.35 m`):** Full 2-story red-brick volume with prominent `7.78 m` pale-limestone NW corner entry tower, 5 square upper clerestory windows revealing exposed steel roof trusses, patio doors, gold 3D channel-letter **`FAITH WEST COMMUNITY CENTER`** frieze sign, and white TPO roof with 3 RTUs.
3. **SW Curved Fitness Center Wing (`u=16.40..36.00, v=28.25..42.56`):** Smooth 8-segment quarter-circle floor-to-ceiling white-mullioned storefront glazing revealing Matrix treadmills inside, curved red-brick upper spandrel with dark-bronze sign fascia & gold 3D **`FITNESS`** sign facing SW, white TPO roof with 2 RTUs, and continuous black-steel perimeter roof-terrace safety railing (`Z=4.48..5.48 m`).
4. **4-Story Student Housing & Community Podium (`Z=0.0..15.88 m`):** Layered limestone plinth, L1 russet-red brick, L2–L3 warm honey-tan lap siding, L4 cream lap siding, crisp white horizontal story belt bands, dark-bronze under-eave corbel brackets, curved East red-brick **`MAIN ENTRANCE`** rotunda with vertical white aluminum mullions & stainless double-door pulls, SE cream-gabled stairwell tower with **`PRESCHOOL`** entrance, SW 4-story red-brick stacked balcony tower, black-steel residential balconies, continuous hipped & cross-gabled charcoal asphalt shingle roof, recessed south mechanical court, and white-fenced SW Preschool Playground with mulch bed, green-canopied tower, yellow slide, and climbing ladder.

### Complete 4-Story Furnished Interiors
- **Level 1 Community Spaces (100% enclosed & furnished):**
  - **Café Literato:** L-shaped walnut/granite espresso & pizza service bar, commercial espresso machine, glass pastry case, glowing brick pizza oven (`Int_Oven_Brick`), readable `CAFE LITERATO` chalkboard menu, wood plank floor, and cafe dining sets.
  - **Full-Size Basketball Gymnasium:** Maple hardwood court with painted white boundaries, center jump circle, and navy keys; dual wall-anchored glass backboards, orange rims & navy safety pads; readable `FAITH WEST GYMNASIUM` electronic scoreboard; 3-tier bleachers; and exposed open-web steel roof trusses.
  - **Curved Fitness Center:** Athletic tile floor, 8 commercial Matrix treadmills arranged along the curved glazing, free-weight benches with barbells, wall TV, and overhead galvanized spiral HVAC ducts anchored to ceiling with steel hanger rods.
  - **Main Entrance Lobby & Curved Rotunda:** Espresso coffered ceiling beams, brass ring chandelier, modern saucer pendant, patterned blue/gray/white lobby carpet, reception desk, curved cream sofa + ottoman, dark leather wingbacks, tall planters, pop-art gallery prints, Lobby Directory, `PRESCHOOL` / `FITNESS CHILDCARE` interior signage, Fitness Childcare alcove, and Men's & Women's ceramic-tiled ADA Restrooms (vanities, faucets, mirrors, stall partitions, sculpted toilets, chrome grab bars).
  - **Student Study Lounge / Fireplace Great Room & PBF Multipurpose Room:** Espresso coffered ceiling, 4 brass Edison-bulb ring chandeliers, floor-to-ceiling mosaic-tile linear gas fireplace + wall TV flanked by columns, leather wingbacks, sofas, travertine coffee table, industrial study tables, and adjacent PBF Multipurpose Room with conference tables & presentation display.
  - **Faith West Preschool Suite:** 3 vibrant classrooms with purple/orange/cream checkerboard VCT tile, round & rectangular kid tables, purple child chairs, wooden cubbies with colorful storybooks, readable ABC charts, and SE Check-In Vestibule.
- **Levels 2, 3 & 4 Student Housing (33/33 furnished suites + 2 enclosed fire stairwells):**
  - 2 full-height 4-story switchback fire stairwells enclosed inside drywall fire shafts with cased vision fire doors on every floor (`L1`–`L4`).
  - Continuous warm-lit double-loaded carpeted corridors with oak apartment doors & ceiling-anchored illuminated `EXIT` signs.
  - **11/11 apartment suites furnished on EVERY residential floor (33 apartments total)** with sofas, dining sets, kitchens (fridges with standoff handles, walnut cabinets, granite counters, stainless sinks & faucets, ranges, subway tile backsplashes), beds with varied bedding, study desks/chairs, dressers, and baths.

## Fresh-Open Blender 5.3.1 Technical Audit (ALL GATES 100% PASS)
- **Scene / Collection / Root Contract:** `Building_massing_faith_west_community_center_84aa829` / `Asset_massing_faith_west_community_center_84aa829` / identity `AssetRoot_massing_faith_west_community_center_84aa829`; `0` unparented objects, `0` stray cameras/fonts/curves/external libs, `78` invisible native Cycles AREA lights (`0` camera-visible), `12/12` packed RGBA textures (`0` unpacked).
- **World Bounds (exact manifest preservation):** `X=[-701.7141, -634.4250]`, `Y=[2139.6301, 2225.8584]`, `Z=[0.0000, 15.8800]`.
- **SAT Coplanar Overlaps:** **0 / 0 / 0** at `4 mm` AND **0 / 0 / 0** at `6 mm`.
- **Inverted Closed Shells:** **0 / 14,277**.
- **Floating Islands (`>= 18 mm`):** **0 / 1,154**.
- **Blocked Exterior Glazing:** **0 / 617**.
- **Flat Untextured Shaders:** **0** (100% procedural PBR or packed RGBA).
- **Mirrored `Tex_*` UV Panels:** **0 / 66**.
- **Fresh Post-Save Renders (`stale = 0`):** 27 Cycles Metal GPU renders (`13` exterior + `11` interior + `3` floorplan cutaways) in `audit/massing_faith_west_community_center_84aa829/second_pass/revision_r01/`.
