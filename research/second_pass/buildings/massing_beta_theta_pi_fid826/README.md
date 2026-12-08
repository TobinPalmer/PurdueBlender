# Architectural Research Dossier — Beta Theta Pi Fraternity (Beta Mu Chapter)

- **Asset ID:** `massing_beta_theta_pi_fid826`
- **Rank:** 178
- **Address:** 150 Littleton Street, West Lafayette, IN 47906
- **Campus Coordinates (WGS-84 approx.):** `40.42383° N, 86.90407° W` (East side of Littleton Street, south of State Street in the Chauncey Village / Purdue Greek corridor)
- **Purdue GIS Source:** ArcGIS FeatureServer `BuildingShapesZip4` Layer 0, `FID = 826`, `BUILDING_N = "Beta Theta Pi"`
- **Coordinate Contract:** Campus world coordinates (`kind=massing`, identity placement transform, `AssetRoot_massing_beta_theta_pi_fid826` at `(0, 0, 0)`).
  - Exact 19-vertex CCW GIS polygon bounds: `X = [806.137, 827.110]`, `Y = [-417.268, -375.652]`, overall envelope `~21.13 m × 41.62 m`, `Z = [-0.12, 15.00] m`.
  - Building orthogonal orientation: Littleton Street runs `N 19.36° E` (`+V` axis at `+70.64°`), so the front facade faces WNW (`-U` axis at `160.64°`) and the rear faces ESE (`+U` axis at `-19.36°`).

---

## 1. Historical & Architectural Context

The **Beta Mu Chapter** of **Beta Theta Pi** at Purdue University occupies its historic chapter house at **150 Littleton Street**, constructed in **1927** during the major 1920s interwar fraternity-house building wave around Purdue University (contemporary with the Tudor Revival / Collegiate Gothic chapter houses of West Lafayette's Littleton, Waldron, and Russell Street corridors). The chapter has operated at 150 Littleton Street for nearly a century, celebrating the house's centennial milestone in 2027, and houses approximately **60–65 undergraduate brothers** across four structural levels (basement plus three full above-grade stories and finished attic gable/dormer spaces).

### Architectural Style: English Tudor Revival / Collegiate Jacobean Manor
True to late-1920s Purdue Greek architecture (and documented in official Beta Mu chapter photography and the first-pass GIS/photo reconstruction), 150 Littleton Street is designed in an asymmetrical, picturesque **English Tudor Revival / Collegiate Jacobean** manor vocabulary:
- **Primary Masonry:** Variegated warm **red-brown collegiate brick** in running bond with warm buff mortar.
- **Cut Stone Trim:** **Warm buff Indiana limestone** throughout — continuous molded water-table plinth (`Z = -0.12..0.46 m`), alternating corner quoins, horizontal belt/stringcourses, projecting window sills and keyed lintels, stepped gable raking parapet coping, chimney caps, entrance steps, and two prominent limestone focal compositions on the Littleton Street facade.
- **Front (West / Littleton Street) Composition:**
  1. **Central Projecting Brick Tudor Gable Wing (`v = 17.72..23.54`, projecting to `u = -8.28`)**: A tall, steeply pitched front-facing brick gable rising to `Z = 15.00 m` with stepped Indiana limestone raking coping, finial, multi-pane paired casement windows on Floors 1–3, and an arched attic gable sash.
  2. **Pale Indiana Limestone 3-Story Arched Vertical Bay (`v = 14.53..17.68`, `u = -5.45`)**: Directly south of the central brick gable, a distinctive full-height pale limestone vertical bay framed by flanking stone pilasters and crowned by a molded cornice (`Z = 9.40..9.85 m`), containing three vertically stacked semicircular-arched multi-pane windows with radial limestone voussoirs and cream divided mullions/transoms.
  3. **Welcoming South-West Entry Court & Arched Indiana Limestone Entry Portal (`u ≈ 0.09, v = 10.6`)**: The South Wing (`v = 0.00..14.70`) steps back `~8.2 m` from the projecting central gable, forming an inviting landscaped front courtyard along Littleton Street. Set into the West facade of the South Wing is a monumental semicircular **Indiana limestone arched portal** with heavy stone jambs, 13 radial voussoirs, dark mahogany paneled double doors with a glazed fanlight transom, broad limestone entry steps with wrought-iron handrails, bronze coach lanterns, and a carved limestone **Beta Mu heraldic shield plaque** with raised brass **`ΒΘΠ`**, **`BETA THETA PI`**, and **`150`** signage.
  4. **North Wing & Projecting West Oriel Bay (`v = 23.53..39.56`, bay at `v = 27.27..30.44`)**: Extending north along Littleton Street, punctuated by a projecting brick stair/lounge oriel bay with stacked casement windows and its own pitched slate roof.
- **Roof Architecture:** Steeply pitched **charcoal-grey weathered slate shingle** intersecting cross-gable roofs (`Z_EAVE = 9.40 m`; South Wing ridge `13.30 m`, North Wing ridge `12.60 m`, Central E-W ridge `13.70 m`, West Central Tudor Gable peak `15.00 m`), complete with **6 gabled slate roof dormers** (West and East slopes), **2 tall corbeled red-brick & Indiana limestone chimneys** with terracotta flue pots, dark-bronze half-round gutters, and grounded downspouts with elbows and concrete splash blocks.

---

## 2. Floor-by-Floor Interior Architectural Program

All three occupied above-grade stories (`1F: Z = 0.42..3.42`, `2F: Z = 3.72..6.48`, `3F: Z = 6.78..9.24`) sit strictly within the exact 19-vertex GIS masonry shell and beneath `Z_EAVE = 9.40 m`, ensuring complete architectural enclosure, clean window alignment (`0` blocked exterior glazing), and zero exposed exterior brick on interior walls (every inward-facing exterior wall and window reveal is finished in warm cream plaster drywall and/or oak wainscoting).

### Floor 1 — Grand Public, Social, Dining & Culinary Level (`Z = 0.42..3.42 m`)
- **Grand Entry Foyer & Carved Oak Staircase** (`South Wing North, u = 0.40..7.70, v = 8.55..14.55`): Checkered marble entry vestibule transitioning to staggered oak plank flooring, dark-oak wainscoting, grand open-stringer oak staircase ascending 1F→2F along the North wall with dense turned balusters and walnut handrail, round oak centerpiece table with brass urn & Beta pink/blue florals, framed chapter composites, and brass Tudor chandeliers.
- **Great Room / Formal Living Parlor** (`South Wing South, u = 0.40..7.70, v = 0.45..8.40`): Carved Indiana limestone fireplace on the East wall aligned directly with the exterior South brick chimney stack (cast-iron andirons, glowing ember fire, carved overmantel crest), flanking dark-oak built-in chapter trophy cases with brass trophies, framed historic composites, Persian rug, tufted collegiate sofas & wingback chairs on legs, and walnut coffee table.
- **Chapter Library & Study Room** (`Central West Wing + Pale Limestone Arched Bay, u = -7.85..0.10, v = 14.95..23.20`): Sunlit by the 3-story limestone arched bay and West gable windows; hollow open-front dark-oak floor-to-ceiling bookcases filled with archival volumes along solid interior partitions, twin oak study tables with 8 study chairs & brass lamps, and reading lounge.
- **Formal Chapter Dining Hall** (`Central East Hall, u = 0.25..6.40, v = 14.95..23.45`): Three long oak banquet dining tables with Beta blue runners, porcelain place settings, 4-legged dining chairs, oak sideboard buffet, framed chapter crest & Wabash landscape art, and three brass chandeliers.
- **Commercial Chapter Kitchen** (`East Rear Projecting Wing, u = 6.55..11.30, v = 17.55..23.45`): Commercial speckled quarry-tile floor, glazed white ceramic subway-tile walls (split cleanly clear of windows), 6-burner stainless commercial range & ducted exhaust hood mounted on the solid South partition wall (zero blocked windows!), stainless central prep island, 3-compartment stainless sink with arched chrome gooseneck faucet, twin double-door stainless reach-in coolers, and bright ceiling troffers.
- **Formal Chapter Room / Alumni Lounge & North Service Core** (`North Wing, u = -5.60..-1.15, v = 23.55..39.10`): Ceremonial Beta Mu chapter room with oak wainscoting, fireplace aligned with the North chimney, oak podium/meeting table, perimeter lounge seating, sunlit West Oriel Bay reading nook, enclosed North fire-stairwell (1F→2F→3F), house laundry room, and tiled 1F powder room.

### Floors 2 & 3 — Brothers' Residential Suites, Corridors & Communal Bathrooms
- **2F (`Z = 3.72..6.48 m`) & 3F (`Z = 6.78..9.24 m`)**:
  - Guarded oak stairwell galleries with continuous wrap balustrades on ALL open edges (zero unguarded drop-offs).
  - Double-loaded oak-floored residential corridors with framed paneled oak bedroom doors fitted with lever handles on BOTH sides, wall sconces, and drum ceiling lights.
  - **14 Furnished Brothers' Study-Bedrooms** (7 per floor across South Wing, Central West Gable Wing, East Rear Wing, and North Wing) — each outfitted with an oak collegiate bed (headboard, mattress, folded sheet, duvet, pillows), oak study desk + caster chair + monitor on stand, seamed 2-door oak wardrobe with vertical pulls, woven rug, framed wall art, and warm ceiling light — clearly visible through every exterior window.
  - **2F & 3F Sunlit Limestone Arched Bay Study Alcoves** directly behind the 2F & 3F semicircular-arched limestone windows.
  - **2F & 3F Multi-Fixture Tiled Communal Bathrooms** (`Central North`): Mosaic tile floor, glazed white subway-tile wainscot with marble bullnose cap, marble vanity clear of door swing with 3 recessed oval porcelain basins, arched chrome gooseneck faucets, mirrors & sconces, 3 floor-anchored toilet stalls with brushed-chrome headrail, hinged stall doors w/ latches (center door ajar 35°), joined 2-piece sculpted porcelain toilets & ADA grab bars, plus 2 tiled walk-in shower alcoves with curtains & chrome fixtures.
- **Finished Attic Gable & Dormer Alcoves (`Z = 9.54 m`)**: Enclosed plastered attic alcoves strictly inside the pitched roof shell behind the West Tudor Gable window and roof dormers so every upper-level exterior window looks into a clean, finished, warmly lit interior space with zero blocked glazing.

---

## 3. Primary Sources Consulted

1. **Purdue University Campus GIS (`BuildingShapesZip4`, FeatureServer Layer 0, FID 826)** — exact 19-vertex footprint polygon and campus world-coordinate placement (`audit/massing_beta_theta_pi_fid826/second_pass/baseline/baseline.blend`, `modular/buildings/build_beta_theta_pi_fid826.py`).
2. **Beta Theta Pi General Fraternity Chapter Directory (`beta.org`)** — Beta Mu Chapter house at 150 Littleton St, built 1927, 4-story facility (incl. basement), ~62-member capacity, in-house dining/kitchen and chapter spaces.
3. **Purdue Beta Theta Pi Alumni & Chapter Portal (`purduebeta.com`)** — 150 Littleton Street centennial history (1927–2027), historic red-brick & limestone exterior renovations, formal dining, living, study, and residential spaces.
4. **Purdue University Fraternity, Sorority & Cooperative Life (`purdue.edu` / BoilerLink)** — official address verification (`150 Littleton St, West Lafayette, IN 47906`) and campus neighborhood orientation along Littleton Street.
5. **First-Pass Photographic Reconstruction Record (`modular/buildings/build_beta_theta_pi_fid826.py`)** — verified exterior photographic features: warm red-brown brick, pale Indiana limestone 3-story stacked arched vertical bay, steep central brick front gable (`15.0 m`), arched limestone entry portal with 13 voussoirs & Beta Mu shield plaque, charcoal slate roofs with West wing gabled dormers, and cream multi-pane window frames.
