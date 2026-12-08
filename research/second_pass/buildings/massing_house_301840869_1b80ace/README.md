# Second-Pass Architectural Research Dossier — Rank 117: Sigma Kappa Sorority (Phi Chapter)

- **Asset ID:** `massing_house_301840869_1b80ace`
- **Official Building Name:** Sigma Kappa Sorority — Phi Chapter (`BLDG_ABBR: SOSK`, Purdue GIS **FID 780**)
- **Street Address:** 427 North Russell Street, West Lafayette, IN 47906
- **Coordinate System & Manifest Contract:**
  - Scene: `Building_massing_house_301840869_1b80ace`
  - Export Collection: `Asset_massing_house_301840869_1b80ace`
  - Root Empty: `AssetRoot_massing_house_301840869_1b80ace` at `(0, 0, 0)` (Campus World Coordinates, `identity` placement transform)
  - Orthogonal Local Frame (`footprint_gis_fid780.json`): Origin `(-508.848457, 162.412921)`, `THETA_U = +1.421044°` (`+U` = East `0.00..26.64 m`, `+V` = North `0.00..38.33 m`), exact 21-vertex Purdue GIS FID 780 area **`623.97 m²`**.

## 1. Primary Visual & Metric Sources (`audit/massing_house_301840869_1b80ace/second_pass/sources/`)

1. **Leaf-Off Aerial & GIS Registration (`esri_z20_stitched.jpg`, `esri_z20_fid780_overlay.jpg`):** Proves 1:1 sub-meter registration of Purdue GIS FID 780 across the L/T-shaped Georgian/Colonial Revival sorority house, showing all 6 North gabled dormers, 4 East gabled dormers, South shed dormer, West courtyard 2nd-floor rooftop sun deck, and both East & North portico walkways.
2. **Indiana 2018 3DEP LiDAR NDHM (`ndhm_heights_2018.json`, `in2018_29951885_12_ndhm.tif`):**
   - **Main 2-Story Eave Cornice:** `7.00 m` (1F finished floor `+0.75 m` above grade over raised brick basement foundation w/ hopper windows; 2F `+3.95 m`; 3F attic floor `+7.00 m`).
   - **Main Charcoal-Slate Gabled Roof Ridges:** North E–W wing `11.20 m`; Central/East N–S wing `11.25 m`; South E–W wing `11.35 m`.
   - **East Main Portico (`U=24.32..26.64, V=14.12..22.92`):** 2-story 4-column white pedimented portico cornice `7.20 m`, pediment apex `8.65 m`.
   - **North Secondary Portico (`U=7.95..16.89, V=36.58..38.33`):** 2-story 4-column white portico cornice `7.00 m`.
   - **SW Courtyard 1-Story Brick Wing + 2F Rooftop Sun Deck (`U=5.90..13.52, V=13.91..23.96`):** 1-story brick parapet `4.35 m`, white classical deck balustrade `5.40 m`.
   - **3 Monumental Tapered Red-Brick Exterior Chimneys:** NE East gable (`U=24.6, V=29.8`, `12.20 m`), NW West gable (`U=0.0, V=30.4`, `12.20 m`), SW South-Wing West gable (`U=11.8, V=7.4`, `12.60 m`).
3. **10 Encircling Google Street View Photographs (`sv_01..sv_10`, incl. April 2026 leaf-off along N. Russell St.):**
   - **East Front (`sv_01`, `sv_02`, `sv_03`):** Classic Georgian Revival H/U-front composition with warm variegated red-brown Colonial brick, crisp white wood trim & dentil raking cornices, white louvered shutters flanking 6-over-6 double-hung windows, charcoal asphalt-shingle roof, **central 2-story 4-column white triangular-pedimented portico** bearing bronze **`Σ Κ`** Greek letters in the tympanum, 4 crisp white gabled dormers directly above the portico, glazed white Colonial front door w/ sidelights, fanlight transom (`427`) & hanging brass lantern, twin white porch benches, brick-trimmed front steps, **lavender-purple `SIG KAP` wooden sorority lawn bench** on NE lawn, low red-brick retaining wall w/ limestone coping along SE drive, and a tiny triangular crimson-white `ΣΚ` emblem above the NE chimney's 2F window.
   - **North Facade (`sv_04`, `sv_08`):** Second monumental 2-story 4-column white portico (`U=7.95..16.89`), **6 crisp white gabled dormers** (2 West, 2 center, 2 East), white-shuttered red-brick bays, and a low red-brick terrace retaining wall w/ limestone cap along the North courtyard lawn.
   - **South Elevation (`sv_03`, `sv_05`, `sv_06`):** Wide white-sided 3rd-floor **shed dormer** across the South roof slope, projecting 3-story red-brick South stair/service bay (`U=16.10..18.85, V=0.00..0.98`) w/ sloped charcoal-shingle entry hood & white exterior door at grade, plus basement hopper windows.
   - **West Rear Courtyard (`sv_07`, `sv_09`):** 1-story red-brick SW extension (`U=5.9..13.5, V=13.9..24.0`) topped by the **2nd-floor elevated rooftop sun deck** with gray frieze parapet & continuous white balustrade, West double rear-entry doors w/ exterior white-railed stairs descending to the rear lot, continuous white-sided 3F West shed dormer & 2 North-wing South roof dormers overlooking the sun deck, and the tapered SW gable brick chimney.

## 2. First-Pass Baseline Audit vs Second-Pass Plan

The first-pass baseline (`massing_house_301840869_1b80ace.blend`) explicitly flagged its orientation, roof, and interior as unverified estimates — guessing a North-only portico, omitting the monumental East N. Russell St. 4-column pedimented `Σ Κ` portico, all 12+ dormers, the 3 chimneys, the SW 2F rooftop sun deck, and building only a 1-level schematic box interior.

## 3. Complete Walkable 4-Level Interior Architectural Program (100% Native Cycles Illumination)

- **Raised Garden / Lower Level (`Z = -2.15 .. +0.75 m`, sunlit via South & West basement hopper windows):** Chapter Meeting / Formal Ritual Room (tiered seating, podium, Sigma Kappa crest banner), Study Library & Media Lounge, Commercial Laundry Room (stacked washer/dryers & folding counter), and Mechanical/Storage room connected via enclosed switchback stairwells.
- **First Floor (`Z = +0.75 .. +3.95 m`):**
  - **Grand Central Foyer (`U=13.5..24.3, V=14.1..23.9`):** Entered directly through the East `427` portico doors — checkered marble-and-oak floor, grand walnut-and-white colonial staircase ascending to 2F/3F (w/ grounded columns, smooth sloped plaster soffit & continuous code-compliant guardrails), crystal-style brass chandelier, console table w/ mirror & framed `SIGMA KAPPA — PHI CHAPTER — EST. 1918` heritage plaque, opening cleanly to the North, South & West wings!
  - **North Formal Living Room / Parlor (`U=10.0..24.3, V=24.0..36.6`):** Centered on the NE exterior brick fireplace (carved white colonial mantel, glowing hearth, framed portrait above), plush cream & lavender-accent sofas, armchairs, woven area rugs, built-in stocked walnut bookcases, baby grand piano in the North portico bay, and French doors/windows onto the North terrace!
  - **NW Formal Dining Hall (`U=0.3..10.0, V=24.0..36.6`):** Centered on the NW fireplace, 4 long banquet dining tables w/ upholstered chairs, brass chandeliers, wainscot paneling, and pass-through service door into the commercial kitchen!
  - **SW Commercial Chapter Kitchen (`U=6.2..13.5, V=14.1..23.9`, inside the 1-story SW brick sun-deck extension!):** Quarry-red non-slip tile, subway-tile walls, commercial 6-burner range + stainless exhaust hood, stainless prep island, **punched 3-compartment recessed stainless dish sink w/ arched pre-rinse sprayer**, double commercial refrigerators, and West rear service entry vestibule!
  - **South Wing House Director's Suite & Formal Study Room (`U=12.0..24.0, V=1.0..13.9`):** Sunlit House Mom's parlor/bedroom + private tiled bath, Study Room w/ stocked bookcases & oak tables, 1F Guest Powder Room (recessed porcelain vanity & mirror), and South fire-rated switchback stairwell (`U=16.1..18.8, V=0.3..4.2`)!
- **Second Floor (`Z = +3.95 .. +7.00 m`):** Double-loaded carpeted residential corridors with cased paneled doors & brass levers serving **10 furnished sister residential suites** (beds w/ headboards & quilts, articulated 4-drawer dressers, study desks w/ chairs, closets, rugs, warm lamps), **2F Study Lounge** with glazed French doors opening directly onto the **SW Elevated Rooftop Sun Deck** (outdoor patio tables & chairs!), **2 Large Tiled Community Bathrooms** (3-basin punched marble vanities w/ true recessed oval/rectangular porcelain bowls & mirrors, glass-fronted subway-tiled walk-in showers w/ chrome showerheads, enclosed toilet stalls — 100% clear of exterior windows!), and both enclosed switchback stairwells!
- **Third Floor Attic Level (`Z = +7.00 .. +10.20 m`, tucked cleanly inside the pitched roof & lighted through all 12 gabled dormers + South/West shed dormers!):** Carpeted attic hallway, **6 sunlit Dormer Sister Suites & Cold-Air Sleeping Dormitory** (rows of twin beds beneath the dormer alcoves!), **3F Study Alcove**, **3F Tiled Community Bathroom** (punched double vanity, shower & enclosed toilet stall), and full-height stairwell enclosures sealed 100% watertight under the charcoal roof slopes!
