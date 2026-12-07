# Revision r02 Changelog — Hall of Data Science and AI (`massing_hall_of_data_science_and_ai_dsai_c8a41cc`)

- **Asset Path:** `modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend`
- **Asset SHA-256:** `566258136003d0daffbe46715734afd6e76c8c9487279b4dbcfefb38b0cc6d47`
- **Exported Collection:** `Asset_massing_hall_of_data_science_and_ai_dsai_c8a41cc` (117 objects: 101 meshes + 16 embedded native Cycles area lights with `visible_camera=False`, `visible_glossy=False`; 0 leaked objects; 3 packed PNG textures; 0 external/unpacked dependencies)
- **Bounds (campus world meters):** `[-131.1525, 138.3660, 0.0000]` to `[-64.6043, 212.2318, 17.6400]` (`66.55 × 73.87 × 17.64 m`, GIS FID 196 verified)
- **Builder:** `modular/buildings/build_massing_hall_of_data_science_and_ai_dsai_c8a41cc_second_pass.py`

## Complete Resolution of `review_r01` Findings

### Exterior Findings (`EXT-1` – `EXT-4`)
- **EXT-1 (Watertight SE Courtyard Roof + 2-Story Bay Transom Row + Steeper Clay-Tile Roof Skirt):**
  - Sealed the SE courtyard inner-corner wall completely from `Z=9.05` to `Z_EAVE=12.65` (`U=10.62..18.61, V=14.86..15.235`) and tucked the 2-story hipped tile roof (`U=10.60..18.61, V=1.53..8.10`) cleanly into the SW wing — zero roof holes or exposed interior ceiling beams.
  - Added the upper square transom window row (`Z=7.98..8.48`) right beneath the hipped tile roof on both the SE and NE faces of the 2-story stepped bay (matching `schleman_hall_pre_renovation_events_exterior.jpg`).
  - Steepened the 1980s scalloped hipped clay-tile roof skirt (`z_top=16.05 m`) with realistic scalloped red-terracotta clay tile shader so the red clay-tile roof reads unmistakably from eye-level campus viewpoints (`DSC_7263.jpg`, `msktd_exterior_design_article.jpg`).
- **EXT-2 (True 3D Extruded Signage + NW Entrance Horizontal Louvers + No Sticker Pixelation):**
  - Replaced all pixelated 2D signage stickers with crisp, true 3D extruded mesh lettering converted from fonts (0 font dependencies):
    - SW Portal (`DSAI_SW_Portal_Sign`): dark-bronze 3D `HALL OF DATA SCIENCE AND AI` mounted proud on the pale Indiana limestone entablature (`DSC_7263.jpg`).
    - NW Accessible Entrance (`DSAI_NW_Portal_Sign`): white 3D `HALL OF / DATA SCIENCE AND AI` mounted in front of 12 crisp horizontal dark-metal louver slats (`purdue_dsai_photo_7235.jpg`).
    - Level 2 Green Roof Lounge (`DSAI_GreenRoof_WallSign`): brushed-aluminum 3D `Kevin and Suzanne Kahn / Sustainable Green Roof / and Patio` centered directly on the white drywall beside the 4-bay glass wall (`msktd_blog_11.jpg`).
- **EXT-3 (Brick UV Mapping + Authentic 1929 Wing Facade Details & Enriched NE Portal):**
  - Fixed `DSAI_Brick` procedural UV mapping from `X + Y` (which caused vertical striping along V-oriented walls where `VX + VY = 0.121`) to `U + V = X*(UX+VX) + Y*(UY+VY)` so brick courses have uniform `1.000 m/m` spacing on ALL four elevations (`U` and `V` walls alike).
  - Removed keystones from all Level 3 1929 tripartite windows (`1929_tripartite_nokey`), retaining keystones strictly on Level 1 & Level 2 (`schleman_green_roof_north_2019.jpg`).
  - Added verdigris copper downspouts at the 1929 NW & Green Roof courtyard corners and dark-brick + green-tile L2 header accents at the NW junction (`purdue_dsai_photo_7235.jpg`).
  - Enriched the 1929 Walter Scholer NE limestone portal with fluted pilasters, classical dentil frieze, projecting cornice, and stepped attic parapet cap.
  - Punched a true daylight skylight opening through the 1929 hipped clay-tile roof slope directly above the East Stairwell (`U=43.20..45.60, V=24.50..27.10`) with a hollow white lightwell shaft.
- **EXT-4 (Organic Green Roof Terrace Landscaping & Slatted Timber Furniture):**
  - Replaced flat green mattress boxes with clustered multi-height organic sedum vegetation tufts (`DSAI_Sedum`) over dark soil beds with thin aluminum planter edging.
  - Replaced blocky dark-grey benches with slatted weathered-timber plank picnic table & park benches on angled charcoal-steel legs, plus tilted interpretive educational plaques on the terracotta-red guardrail (`schleman_green_roof_north_2019.jpg`).

### Interior Findings (`INT-1` – `INT-6`)
- **INT-1 (Embedded Native Architectural Lighting + Bright Painted White Ceilings):**
  - Embedded 16 balanced warm-white (`(1.0, 0.98, 0.94)`) Cycles architectural area lights cleanly inside `Asset_massing_hall_of_data_science_and_ai_dsai_c8a41cc` with `visible_camera=False` and `visible_glossy=False` (zero floating ceiling boxes or glare reflections), plus upgraded `DSAI_LinearLED` emission (`8.5`) so all interiors render naturally bright under 100% native lighting with zero external review fill lights.
  - Added dedicated bright white ceiling decks (`DSAI_IntCeilDeck`, `DSAI_CeilingWhite`) underneath every L2 slab, L3 slab, Green Roof deck, and L3 roof deck — completely eliminating upside-down blotchy carpet ceilings and dark charcoal L3 ceilings.
- **INT-2 (Eliminated Z-Fighting, Blocked Glazing & Stair/Wall Clipping):**
  - Vertically separated perpendicular ceiling girders (`z_ceil-0.34..z_ceil-0.015`) from joists (`z_ceil-0.27..z_ceil-0.025`), eliminating all 2,531 beam-crossing z-fighting pairs.
  - Offset exterior/interior masonry cavities by 13 mm and inset window frames 8 mm from masonry openings; stopped East Stair marble counter legs 5 mm below the countertop slab (`Z_L3+1.015` vs `1.020`) to eliminate the marble z-fighting stripe.
  - Replaced blocky stair-stepped stair stringers/glass/rails with smooth sloped meshes (`sloped_u`/`sloped_v`) on both the L1→L2 Amphitheater Stair and L2→L3 Communicating Stair, pulled lower walking treads 0.32 m clear of the right neural-network wall, and replaced the blocked north stair glass pane with a wall-mounted stainless handrail (0 blocked panes).
- **INT-3 (Crystal-Clear Interior Glass + White Interior Window Reveals + Zero Raw Interior Brick):**
  - Rebuilt `DSAI_IntGlass` with `Transparent BSDF` + Fresnel-weighted `Glossy BSDF` (replacing milky 22% diffuse BSDF) so faculty offices, East Stairwell (`3502`), and balustrades are crystal-clear.
  - Added 4-sided white drywall interior reveals (`add_punched_wall`) around all punched window openings, full-depth dark-bronze floor threshold at the L2 Green Roof patio curtain wall, interior white drywall return liners at the NW/SE step-back corners (`U=10.62`, `U=26.20`, `V=15.24`), and shifted exterior rusticated limestone piers outward so ZERO raw red exterior brick or exterior stone protrudes inside any finished room.
- **INT-4 (Upgraded Purdue Terrazzo Seal, True Cylindrical Spiral HVAC Duct, Data Center Details & SW Vestibule):**
  - Upgraded `DSAI_Purdue_Seal_Tex` to a sharp 1024×1024 architectural graphic featuring the Purdue Griffin & Tripartite Shield emblem and curved `PURDUE UNIVERSITY` ring lettering (`msktd_exterior_wide.jpg`).
  - Added a true 20-segment cylindrical white exposed spiral HVAC duct (`hcyl_u`) with hanger straps overhead in the L2 Green Roof Lounge (`msktd_blog_11.jpg`).
  - Upgraded the L1 Data Center (`msktd_blog_03.jpg`) with matte-black perforated blade server cabinets (10 silver horizontal rack rails + green UPS status LEDs) AND grey NEMA electrical switchgear cabinets with vertical/overhead silver EMT conduit runs on the west wall.
  - Furnished the L1 SW Entrance Vestibule (`U=0.4..10.6, V=15.5..22.9`) with a dark slate walk-off mat, oak welcome bench, and digital wayfinding directory, and added light terrazzo cab decks inside elevator shafts so cutaway plans show zero dark voids.
- **INT-5 (Sculpted Realistic Furniture Everywhere):**
  - Replaced boxy slab seating with 5-star caster contoured ergonomic swivel chairs with armrests (`add_ergonomic_chair`), sculpted wingback lounge armchairs with flared cheeks on 4-star stainless bases (`add_sculpted_wingback`), smooth 32-segment round oak café tables (`add_round_cafe_set`) with molded shell chairs on splayed angled oak legs, and grounded seminar tables.
- **INT-6 (Refined Review Framing & Cutaway Floor Plans):**
  - All 8 interior perspectives (`renders_interior/int_*.png`) are rendered under 100% native asset lighting from unobstructed room viewpoints, accompanied by clean horizontal cutaway floor plans (`plan_L1/L2/L3_cutaway.png`).
