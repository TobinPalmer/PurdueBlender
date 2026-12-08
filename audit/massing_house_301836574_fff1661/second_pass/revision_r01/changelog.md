# Second-Pass Revision `r01` Changelog — Phi Mu Fraternity (Delta Epsilon Chapter)

- **Building:** Rank 85 — Phi Mu Fraternity, Delta Epsilon Chapter (`201 Waldron St, West Lafayette, IN 47906`, NW corner of Waldron St & Second St, Purdue GIS `FID = 772`, `BLDG_ABBR = SOFM`, founded at Purdue 1929)
- **Asset Path:** `modular/buildings/massing_house_301836574_fff1661.blend`
- **Asset SHA-256:** `9f04a938c85768448bcf24e0f1ad8df79db8807bcc8cae97a49f8b9646b5c3a5`
- **Builder Script:** `modular/buildings/build_massing_house_301836574_fff1661_second_pass.py`
- **Manifest Contract:** Campus world coordinates (meters, identity `AssetRoot_massing_house_301836574_fff1661`), Scene `Building_massing_house_301836574_fff1661`, Export Collection `Asset_massing_house_301836574_fff1661` (`OX = -390.0`, `OY = -95.0`, `THETA = +0.559019°`, exact 18-vertex Purdue GIS `FID 772` polygon).

## Reopened Hygiene, Geometry & Exact 2D-SAT Audit (`verify_r01.json`)

- **Objects in Export Collection:** `64` (`13` portable procedural PBR meshes [`63,644` verts / `48,706` faces], `50` native invisible Cycles lights, `1` root empty)
- **Objects Outside Collection / Cameras:** `0` / `0`
- **Bad Visible Lights:** `0 / 50` (`visible_camera = visible_glossy = visible_transmission = False` on all 50 native lights)
- **Packed Self-Contained RGBA Graphics:** `3` (`phimu_quatrefoil_badge.png`, `phimu_monument_plaque.png`, `phimu_composite_wall.png`)
- **Unpacked External Images / External Fonts / External Libraries:** `0` / `0` / `0`
- **Exact World Bounds (m):** `X = [-403.134, -374.525]`, `Y = [-116.538, -74.641]`, `Z = [0.000, 12.060]`
- **Exact 2D-Clipped Diff-Material SAT Overlaps (`<= 5.5 mm`, `area >= 0.005 m²`):** **`0`**
- **Blocked Exterior Glazing Panes:** **`0 / 159`**

## Exterior Architecture (Matched 1:1 to 13 April 2026 Leaf-Off Street View Photos, Aerials & 2018 3DEP LiDAR NDHM)

- **Exact 5-Block GIS FID 772 Massing & LiDAR Heights:**
  - Main 2.5-story Georgian red-brick gable house (`Z_EAVE = 6.42 m`, `Z_RIDGE = 10.75 m` vs LiDAR `10.7–10.8 m`), twin end brick chimneys w/ corbeled limestone caps & twin clay flues (`12.06 m` S / `11.86 m` N), flush East brick wall joining seamlessly into the 2-story Connecting Bridge (`U_ME = U_BE = 5.104 m`), 2-story flat dark-EPDM North Addition Wing (`Z_N_ROOF = 6.56 m`, overhanging white cornice `6.74 m`), and 1-story flat white-TPO West Rear Addition (`3.85 m`) topped by the iconic white vertical-panel privacy sundeck parapet (`4.56 m`).
- **East Front Elevation (Waldron St — `sv_01..05`, `source_phi_mu_2010_portico.jpg`):**
  - 4-column colossal classical white Tuscan portico (`24`-segment tapered shafts, molded plinths/capitals, 32-block dentil frieze, triangular pediment `7.62 m`, 3D brushed-gold **`Φ M`** letters, Chippendale porch benches, paneled classical front door w/ sidelights & transom, terraced brick entry stairs w/ limestone caps & white pipe handrails).
  - Wide 1-3-1 projecting Living Parlor bay window + narrow side window south of portico, 3×2 shuttered bays north of portico, 1×2 Bridge bay, and 3×2 shuttered East bays on the North Wing.
  - **7 valley-mitered East white pedimented gabled dormers** w/ 6-over-6 muntins & dark room interior backing.
  - **Signature brushed-gold barbed Phi Mu Quatrefoil badge** cleanly silhouetted on the South courtyard brick wall of the North Wing (zero black backing box), plus SE corner brick & limestone monument sign reading **`PHI MU / Founded 1929`**, dark foundation mulch beds, and ruffled multi-cluster boxwood shrubs.
- **South Gable Elevation (Second St — `sv_06..07`):**
  - Full-height stepped-shoulder exterior brick chimney w/ closed 2F brick header spandrel above the 2F chimney window, 2 shuttered 1F windows, 3 2F windows, 2 3F attic gable windows, and SW 1-story addition w/ shuttered window.
- **West Rear Alley & North Elevations (`sv_08..12`):**
  - Continuous 4-window white clapboard shed dormer flanked by 2 valley-mitered gabled dormers on the West pitched roof; white vertical-panel privacy sundeck parapet w/ pilasters; twin wide 1-3-1 Dining Hall picture windows + 10-lite glazed rear entry door & concrete stoop + 3 kitchen windows w/ dark-navy scalloped awnings, stainless circular exhaust louver & twin beige mini-split condensers; 2×2 North Wing West windows w/ twin stacked red louvers; and 5×2 North Wing North windows.
- **Neutral-Daylight Calibrated Procedural PBR:** Deep variegated Georgian red-brown running-bond brick (`Roughness = 0.89`, `Specular = 0.14`), rich dark charcoal-brown dimensional roof shingles, warm limestone, crisp white colonial trim/shutters/clapboard, and clear Fresnel architectural glazing (`0 / 159` blocked).

## Complete 3-Level Walkable Interior (100% Native Architectural Illumination)

- **Floor 1 (`Z = 0.32..3.26 m`):**
  - *Grand Entry Foyer:* Checkered rose-and-cream marble floor, rose woven rug, walnut welcome console w/ porcelain vase & pink Enchantress carnation bouquet, framed Phi Mu Delta Epsilon **Chapter Composite Wall** (`phimu_composite_wall.png`), 6-arm brass chandelier, and open **Main Georgian Switchback Staircase** w/ smooth sloped plaster soffits, walnut anti-slip nosings, outer white stringer, dense white balusters, continuous sloped walnut handrails & grounded mid-landing support posts.
  - *Formal Living Parlor & Piano Room:* Carved white Georgian fireplace surround w/ firebrick hearth, iron grate, oak logs & warm glowing embers, right-reading gold **`Φ M`** Quatrefoil crest above mantel, rose & cream tufted sofas w/ walnut legs & throw pillows, quartz/brass coffee table, and gloss-ebony **Baby Grand Piano** w/ white/black keyboard & rose-velvet bench in the sunlit SE bay window.
  - *Grand Dining Hall & Sunroom:* Three long walnut Georgian banquet tables w/ blush runners, 24 sculpted dining chairs, porcelain place settings & pink carnation bud vases bathed in daylight from twin West picture windows.
  - *Commercial Sorority Kitchen:* Commercial epoxy floor, West-wall white Shaker base prep cabinets w/ brass pulls & stainless counter, recessed double stainless sink w/ gooseneck sprayer, 6-burner red-knob gas range w/ cast-iron spider grates, gleaming stainless stockpot, subway-tile backsplash & ducted exhaust hood, twin commercial reach-in stainless refrigerators, and central stainless prep island w/ cutting board, mixing bowl & stacked plates.
  - *Formal Study Library, Seamless Bridge Gallery & North Wing:* Floor-to-ceiling stocked white Georgian bookcases (door swinging cleanly into Kitchen), study tables w/ emerald banker's lamps, seamless continuous oak flooring across both Bridge portals into the **North Chapter Meeting Hall** (raised oak dais, walnut podium, gold `Φ M` crest, rows of rose-velvet chairs), **NE House Director Suite**, **SE Powder Room**, and enclosed **North Fire Stairwell** (`F1 -> F2`).
- **Floor 2 (`Z = 3.48..6.24 m`):**
  - Rose-carpeted corridors across Main House, Bridge & North Wing connecting **13 fully furnished 2-sister suites** (grounded 4-legged oak beds w/ blush/rose duvets & pillows, study desks w/ laptops & chairs clear of open doors, cream rugs, luminaires), **2F Portico Study & TV Lounge** (grounded walnut-base blush sofa w/ armrests, 3 cushions & throw pillows, quartz coffee table, media credenza & TV overlooking the 3-sided guarded Main Stairwell), **2F West Sundeck** outdoor lounge chaises behind the white privacy parapet, and **2 full multi-fixture Community Bathrooms** (ceramic tile floor, glazed white subway-tile shower & back-wall wainscot, clear glass shower door w/ chrome frame, quartz 3-basin vanity w/ hollow recessed porcelain sinks, chrome drains, gooseneck faucets, blush soap dispensers, walnut toe-kick, Shaker cabinets w/ brass pulls, brass-framed chrome mirror, vanity bar, and floor-pilastered toilet stalls w/ stainless headrail & sculpted toilets).
- **Floor 3 (`Z = 6.46..10.27 m`):**
  - Iconic sorority **Attic Sleeping Dormitory ("Cold Dorm")** with 100% airtight sloped white plaster ceiling liners & finished interior North gable plaster wall (zero roof shingle, dormer, or chimney poke-through), 3-sided white-baluster & walnut-rail stairwell guardrail, central rose carpet runner, 12 grounded 4-legged oak single beds w/ blush & rose-velvet duvets, pillows & nightstands, and 5 warm ridge pendant luminaires.

## Review Renders (`revision_r01/`)

- **10 Neutral-Daylight Exterior & Aerial Renders (`renders_exterior/`):** `ext_01_east_front_sv01.png` through `ext_10_roof_aerial_top.png` (matching `@verifier-1` lighting: `MULTIPLE_SCATTERING`, `bg=0.16`, `AgX exposure=0.0`).
- **11 Native-Lit Eye-Level Interior Renders (`renders_interior/`):** `int_01_f1_foyer_stair.png` through `int_11_f3_attic_cold_dorm.png`.
- **3 Orthographic Floor-Plan Cutaways (`renders_interior/`):** `plan_f1_cutaway.png`, `plan_f2_cutaway.png`, `plan_f3_cutaway.png`.
