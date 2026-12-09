# Second-Pass Revision `r01` Changelog — FarmHouse Fraternity, Purdue Chapter (`massing_farmhouse_fraternity_purdue_chapter_0b8908b`)

- **Rank / Address:** Rank 109 — 1028 Mitch Daniels Blvd. (formerly 1028 W. State St., NW corner of Mitch Daniels Blvd. & S. Russell St.), West Lafayette, IN 47906
- **Asset Path:** `modular/buildings/massing_farmhouse_fraternity_purdue_chapter_0b8908b.blend`
- **Asset SHA-256:** `3887fdf5283833593c30768a5304163dd6a66f83d32b1c7d382c3af392aff1cb`
- **Manifest Contract:**
  - Scene: `Building_massing_farmhouse_fraternity_purdue_chapter_0b8908b`
  - Collection: `Asset_massing_farmhouse_fraternity_purdue_chapter_0b8908b`
  - Root Empty: `AssetRoot_massing_farmhouse_fraternity_purdue_chapter_0b8908b` at `(0, 0, 0)`
  - Coordinate Frame: Identity campus world space (meters) matching OSM Way `301923755` (`17` vertices, `+0.55°` CCW around `(-492.66, -319.39)` — exact 2016 KJG/Shiel Sexton rebuilt chapter house footprint)
  - Bounds (world m): `X [-508.3884, -477.5363]`, `Y [-339.0478, -299.7442]`, `Z [-3.2500, 16.1800]` (`30.8521 × 39.3036 × 19.4300 m`)

## Strict Reopened Audit (`self_audit.json`)
- **Objects in Collection:** `68` (`4` semantic procedural PBR meshes [`76,090` verts / `56,144` faces], `63` invisible native Cycles `AREA` lights, `1` root empty)
- **Bad Visible Lights:** `0 / 63` (all `visible_camera = visible_glossy = visible_transmission = False`)
- **Leaked / Stray Objects:** `0` | **Stray Cameras:** `0` | **External Libraries:** `0`
- **Packed Self-Contained RGBA Textures:** `10` (`FH_Monument_Sign.png`, `FH_Belt_FarmHouse.png`, `FH_Portico_Pediment.png`, `FH_Crest_Shield.png`, `FH_Flag_GreenWhite.png`, `FH_Court_Surface.png`, `FH_Chapter_Banner.png`, `FH_Composite_Frame.png`, `FH_Landscape_Art.png`, `FH_Exit_Sign.png`)
- **Exact 2D-Clipped Polygon SAT Coplanar Overlaps (`<= 5.2 mm`):** `0` diff-material | `0` same-material
- **Blocked Exterior Glazing:** `0 / 588` panes

## Exterior Architecture (Matched to 17 Primary Sources: 7 Encircling Street View, 5 KJG Portfolio, 2 Purdue FarmHouse, 3 Aerials)
- **4-Story Georgian Revival Red-Brick Massing + Limestone Rusticated Plinth, Belt Courses & Quoins:** True-punched running-bond red brick over split-face limestone base, continuous limestone water table & 1F/3F belt courses, alternating limestone corner quoins on all projecting cross-gable bays, white multi-pane sash windows w/ recessed sills/lintels/casings, and projecting cross-gables w/ circular limestone medallions & center arched attic dormer.
- **Iconic 45° SE Chamfered Entry Corner & Wrap-Around Porch:** Pedimented `FH / 1028` triangular entry gable, grand mahogany recessed-panel entry door w/ twin arched-glass sidelights & 3-pane leaded transom, proud brushed-silver FarmHouse Coat-of-Arms crest tucked cleanly beneath the hipped eave (`z = 10.12..12.26 m`), tapered white square columns on brick piers, green & red hanging porch swings, `FarmHouse Fraternity / Purdue Chapter / 1952` limestone-and-brick monument sign, and green/white `FH` flag.
- **East Russell St. Facade:** Projecting South-Center (`FARMHOUSE` carved limestone belt course) and NE cross-gable bays framing the recessed Mid-East bay w/ 1F 3-bay white colonnade & iconic 2F classical white balustrade balcony, plus NE 1F commercial kitchen exhaust louver.
- **NW Courtyard, Covered 1F Arcade & Full-Size `FH` Basketball Court:** L-shaped wrap-around 1F covered courtyard walkway (`ext_nw_courtyard_arcade_kjg.jpg`) overlooking the sunken custom forest-green & gold `FH` center-court basketball court w/ dual acrylic-backboard hoops, North rear glazed service entry under hipped canopy, and West full-brick gable end w/ basement window wells.
- **Interlocking Charcoal Architectural Shingle Roof System:** Main L-shaped hipped & gabled roof (`Z_EAVE = 12.42 m`, `Z_RIDGE = 16.18 m`) cleanly clearing the 4F interior ceiling (`Z_C4 = 12.14 m`) with zero interior soffit dip or exterior parapet stubs.

## Complete 5-Level Walkable Furnished Interior (`B1 / F1 / F2 / F3 / F4`, 100% Native Illumination)
- **Zero Raw Exterior Brick Indoors:** Warm-white plaster interior reveals & window casings across all rectilinear facades, step-back walls, and the 45° SE chamfer wall (`int_08_f2_se_study_room.png`).
- **Two Full-Height Enclosed Switchback Stairwells (`B1 <-> F4`) + Stainless Elevator Shaft:** Fire-rated plaster shafts w/ cased ajar oak doors, oak treads over concrete steps, smooth continuous sloped white-plaster waist soffits, black-steel stringers & dense balusters, top-landing drop-off guardrails, and airtight 4F ceilings (`int_11`, `int_12`).
- **Level B1 (`cutaway_b1`, `int_05`, `int_06`):** Chapter Ritual Hall (desaturated hunter-green carpet, walnut dais & oak lectern, framed `FARMHOUSE FRATERNITY / PURDUE CHAPTER` banner, 20 chairs), Billiards Rec Lounge (pool table w/ colored balls, 3-shade hanging billiard pendant, wall cue rack, sofas, elevator), and Commercial Laundry Room (6 washers/dryers + folding table).
- **Level F1 (`cutaway_f1`, `int_01`..`int_04`):**
  - *SE Grand Parlor & Trophy Commons (photo-matched to `int_f1_parlor_lounge_kjg.jpg`):* Coffered ACT ceiling w/ twin 2-tier circular black-iron candle-ring chandeliers, twin open-fronted illuminated walnut glass trophy cases displaying gleaming gold & silver Purdue trophies, solid plastered TV alcove w/ paneled walnut credenza & brass pulls, plush sofas on Oriental rug, framed brother composite & Indiana countryside art, and glowing `EXIT` sign over courtyard French doors.
  - *Grand Dining Hall (photo-matched to `int_f1_dining_hall_kjg.jpg`):* 4 bronze-and-globe drum chandeliers down coffered ceiling, 9 dark-walnut dining tables & 54 ladder-back chairs over warm ceramic plank tile, walnut-framed centered kitchen serving pass-through, left recessed beverage/cereal/ice alcove, and right dish-return window.
  - *Articulated Commercial Kitchen (`int_03`):* White subway-tile North backsplash, illuminated stainless exhaust hood, 6-burner gas range w/ cast-iron grates, red knobs & double ovens, open-leg NSF stainless prep island w/ lower shelf, twin-door reach-in cooler, punched double-basin recessed stainless dish sink w/ curved pre-rinse sprayer, and quarry-tile floor.
  - *SW Study Library, House Director's Office & 1F ADA Restroom (`int_04`):* Open-fronted walnut bookcase stocked w/ 18 slender height-varied books per shelf, study table & chairs, cased doorway into House Director's Office, and tiled 1F restroom.
- **Levels F2 & F3 (`cutaway_f2`, `int_07`..`int_09`):** 13 furnished Brother Study Suites per floor (oak twin beds w/ varied quilts, study desks w/ laptops, paneled 2-door Shaker oak wardrobes w/ brass pulls, framed art, cased corridor doors), furnished Brotherhood Elevator Lounge (sofas, coffee table, rug), sunlit SE Corner Group Study Room w/ whiteboard (`int_08`), and Multi-Fixture Tiled Community Bathroom w/ 3 true 3D hollow recessed porcelain basins in dark granite vanity, Shaker doors, glossy mirror, privacy toilet stalls w/ bounded chrome headrail, and tiled glass showers (`int_09`).
- **Level F4 (`cutaway_f4`, `int_10`, `int_12`):** Cold-Air Sleeping Dormitory (10 oak bunk beds / 20 bunks), Warm-Air Sleeping Dormitory, 4F Study Lounge, and 4F Community Bathroom under airtight flat plaster ceiling (`Z_C4 = 12.14 m`).
