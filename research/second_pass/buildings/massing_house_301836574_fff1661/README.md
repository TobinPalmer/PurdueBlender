# Phi Mu Fraternity — Delta Epsilon Chapter (`massing_house_301836574_fff1661`)
## Second-Pass Architectural Research Dossier

- **Official Building Name:** Phi Mu (Delta Epsilon Chapter, founded at Purdue 1929)
- **Purdue GIS Identity:** `FID = 772`, `BLDG_ABBR = SOFM`, `OWNER = GREEK`, `ADDRESS = 201 Waldron St`
- **Location:** Northwest corner of **Waldron St** (East front) & **Second St** (South gable), West Lafayette, IN 47906 (`40.4265419° N, 86.9182889° W`)
- **Asset Identity & Transform:**
  - Blend File: `modular/buildings/massing_house_301836574_fff1661.blend`
  - Scene: `Building_massing_house_301836574_fff1661`
  - Collection: `Asset_massing_house_301836574_fff1661`
  - Coordinate Frame: **Identity transform in campus world space** (`AssetRoot_massing_house_301836574_fff1661` at `(0, 0, 0)`)
  - Exact 18-Vertex GIS FID 772 Footprint: `26.75 m (E-W) × 40.60 m (N-S)`, `801.36 m²`, rotated `+0.559019°` CCW around campus origin `(-390.0, -95.0)`, world XY bounds `X ∈ [-402.618, -375.749]`, `Y ∈ [-115.692, -74.883]`.

---

## 1. Authoritative Evidence Collected (`20` Verified Sources)
All sources are archived under `audit/massing_house_301836574_fff1661/second_pass/sources/` (indexed in `source_index.json`):
- **Aerial Roof & Footprint Registration:** `aerial_esri_z20_roof.png` & `aerial_esri_z20_gis_overlay.png` (Esri World Imagery z20 leaf-off) + `gis_fid772_4326.json`.
- **Measured Elevations (Indiana 2018 3DEP LiDAR NDHM):** `ndhm_heights_2018.json` (sampled directly from `in2018_29951885_12_ndhm.tif`, 5 ft resolution).
- **360° Leaf-Off Street-Level Photography (April 2026 Google Street View):** `sv_01` through `sv_13` covering all four elevations (Waldron St East front & portico, NE North Wing & courtyard, SE corner Waldron & 2nd St, South gable end on 2nd St, SW corner, West rear alley full length, and NW rear oblique).
- **Historical Portico Detail Reference:** `source_phi_mu_2010_portico.jpg`.

---

## 2. Exact Massing, UV Coordinate Basis & Measured LiDAR Heights

Transforming all 18 GIS FID 772 vertices around `(OX = -390.0, OY = -95.0)` by `THETA = +0.559019°` yields a razor-orthogonal four-block Georgian Revival plan (`+u` = East toward Waldron St, `+v` = North):

| Architectural Volume | Exact UV Footprint (`m`) | Roof Form | Measured LiDAR Height (`m`) |
|---|---|---|---|
| **Main 2.5-Story Georgian House** | `u ∈ [-7.854, +5.104]`, `v ∈ [-20.617, +4.062]` (`12.96 × 24.68 m`) | N-S pitched dark charcoal-gray asphalt shingle gable (`~33.5°`) w/ classical white cornice returns | Eave `6.40 m`, Ridge `10.75 m` |
| **East Colossal Classical Portico** | `u ∈ [+5.104, +7.247]`, `v ∈ [-12.791, -3.676]` (`2.14 × 9.12 m`) | Projecting white dentil entablature & triangular pediment w/ 4 colossal round Tuscan columns & brushed-gold `Φ M` letters | Entablature top `6.45 m`, Pediment peak `7.60 m` |
| **Twin End Brick Chimneys** | South exterior (`v = -20.62`), North interior-end (`v = +3.35`) | Red brick w/ stepped West shoulder (South), corbeled brick cap & twin dark clay flue pots | South `11.80 m`, North `11.60 m` |
| **1-Story West Rear Addition & Sundeck** | `u ∈ [-12.235, -7.854]`, `v ∈ [-20.082, +3.711]` (`4.38 × 23.79 m`) | Flat white TPO/EPDM membrane roof topped by white vertical-panel privacy sundeck parapet along West edge | Roof deck `3.85 m`, Sundeck parapet `4.55 m` |
| **2-Story Connecting Bridge / Neck** | `u ∈ [-0.577, +5.148]`, `v ∈ [+4.062, +7.388]` (`5.73 × 3.33 m`) | Flat dark-charcoal EPDM roof flush with North Addition Wing (leaving West Alley Courtyard Notch at `u ∈ [-12.42, -0.58]`, `v ∈ [3.71, 7.39]`) | Roof deck `6.55 m`, Cornice `6.65 m` |
| **2-Story North Addition Wing** | `u ∈ [-12.424, +14.322]`, `v ∈ [+7.157, +19.978]` (`26.75 × 12.82 m`) | Flat dark-charcoal EPDM membrane roof w/ crisp overhanging white molded cornice fascia | Roof deck `6.55 m`, Parapet/cornice `6.70 m` |

---

## 3. Elevation-by-Elevation Architectural Specification (Verified from April 2026 Photos)

### East Front Facade (Waldron St — `sv_01` to `sv_05`, `aerial_esri_z20_roof.png`)
- **Main House South of Portico (`v = -20.62 .. -12.79`):**
  - 1F: Wide projecting colonial multi-pane **Bay / Picture Window** (`1-3-1` white mullions, `4×4` center grid, flat white projecting cornice cap) + narrow rectangular brick-framed window beside portico.
  - 2F: **Three (3) white-shuttered 6-over-6 windows** (`2` paired over bay window + `1` near portico).
- **Center Monumental 2-Story Portico (`v = -12.79 .. -3.68`):**
  - **Four (4) colossal smooth white round Tuscan columns** (molded plinths, tapered shafts, echinus/abacus capitals) supporting a projecting white dentil-molded entablature and triangular pediment centered with **3D brushed-gold `Φ M`** letters.
  - Recessed brick front wall (`3` bays): 1F grand white paneled entrance door framed by classical white pilasters, sidelights & fanlight/transom flanked by tall colonial windows and two white Chippendale lattice porch benches; 2F **three (3) tall multi-pane windows** (`source_phi_mu_2010_portico.jpg`).
  - Concrete/limestone portico platform (`3` wide entrance steps) connecting down a walkway to the Waldron St terraced brick entry stairs w/ white pipe handrails.
- **Main House North of Portico & Connecting Bridge (`v = -3.68 .. +7.16`):**
  - 1F: **Four (4) tall 6-over-6 colonial windows** framed by crisp white paneled shutters (`3` on main house + `1` on bridge wing).
  - 2F: **Four (4) aligned white-shuttered 6-over-6 windows**.
- **East Roof Slope:** **SEVEN (7) white-painted gabled pedimented dormers** (6-over-6 white sash, white clapboard cheeks, triangular gable pediments with cornice returns) spaced evenly from South to North (`2` south of portico, `3` behind portico, `2` north of portico).
- **North Addition Wing Courtyard South Wall (`u = +5.15 .. +14.32`, `v = +7.16`):**
  - Signature **large illuminated brushed-gold 3D Phi Mu Barbed Quatrefoil Badge** mounted prominently at upper-right (`u ≈ +11.6`, `Z ≈ 4.6..5.9 m`) with three stars, clasped hand/heart, and `Φ M`!
  - White side service door near SE corner, `2` windows on 1F, and `2` white-shuttered windows on 2F.
- **North Addition Wing East Wall (`u = +14.32`, `v = +7.16 .. +19.98`):**
  - Symmetrical **3-bay × 2-story** red-brick facade: `3` tall 6-over-6 windows w/ white paneled shutters on 1F + `3` matching white-shuttered windows on 2F under a crisp overhanging white molded cornice.
- **Landscaping & SE Corner Monument:** Terraced lawn shrubs/boxwoods along foundation and compact brick monument sign **`PHI MU / Founded 1929`** near the SE lawn (kept cleanly inside manifest bounds).

### South Gable Elevation (Second St — `sv_06`, `sv_07`)
- **SW 1-Story Flat-Roofed West Addition (`u = -12.24 .. -7.85`):** Red brick w/ limestone coping cap and `1` large 6-over-6 window flanked by crisp white paneled shutters.
- **Main South Brick Gable (`u = -7.85 .. +5.06`):**
  - Tall projecting exterior red-brick chimney rising slightly right of center (`u ≈ -0.9 .. +0.7`), stepping inward along its west shoulder between 2F and 3F, piercing the gable peak to `11.8 m` with corbeled brick cap and twin dark clay flue pots.
  - 1F: **Two (2) tall 6-over-6 windows with white paneled shutters** flanking the broad chimney breast.
  - 2F: **Three (3) 6-over-6 windows** (left of chimney, centered on the upper chimney breast, and right of chimney — white sashes, limestone sills, no shutters).
  - 3F Attic Gable: **Two (2) smaller 6-over-6 windows** closely flanking the narrowed upper chimney shaft + twin small triangular white louvered gable vents beneath the white cornice returns.

### West Rear Alley Elevation (`sv_08` to `sv_11`)
- **1-Story West Rear Addition (`v = -20.08 .. +3.71`, `u = -12.24`):**
  - Topped along its entire length by a **white vertical-panel roof-deck privacy parapet / sundeck screen** (`Z = 3.85 .. 4.55 m`) with recessed panel bays and crisp white molded cornice below.
  - South-to-North 1F bays: (1) wide `1-3-1` multi-pane dining picture window; (2) recessed white 10-lite glazed rear entrance door w/ transom, 4 concrete steps & iron handrails; (3) second wide `1-3-1` dining picture window; (4) **three (3) commercial kitchen windows topped by dark-navy scalloped fabric awnings**, circular stainless kitchen exhaust louver, and twin wall-mounted white mini-split condensers.
- **West 2F Main Wall (`u = -7.85`, rising behind the white sundeck):** `5` white-trimmed 6-over-6 bedroom windows cleanly visible above the parapet.
- **West 3F Roof Slope (`sv_08`, `sv_09`, `sv_10`):** **Two (2) white gabled pedimented dormers** (one at South end, one at North end) flanking a **long 4-window white clapboard shed dormer** across the central bays!
- **West Courtyard Notch (`v = +3.71 .. +7.39`) & North Wing West Wall (`v = +7.39 .. +19.98`):**
  - South-facing notch wall of North Wing has a white rear service door + `1` window on 1F and `1` window on 2F.
  - West wall of North Wing has a **2×2 grid of tall 6-over-6 windows** with **two stacked red-painted louvered mechanical vents** centered between the window columns.

### North Elevation (`sv_12`)
- **2-Story Flat-Roofed North Addition Wing (`u = -12.42 .. +14.32`, `v = +19.98`):**
  - Clean 5-bay × 2-story red-brick facade with white-trimmed 6-over-6 windows (5 on 1F, 5 on 2F) and crisp overhanging white cornice fascia.

---

## 4. Complete Walkable 3-Level Interior Program (100% Native Illumination)
Designed to match every real exterior window bay, chimney hearth, rear kitchen awning, and wing proportion cleanly:
- **Level 1 (`Z = 0.24 .. 3.24 m`, 3.00 m clear):**
  1. **Grand Entry Foyer & Georgian Main Staircase** (centered behind East portico): checkered cream/rose-veined marble floor, curved/switchback white-baluster & dark-walnut-rail open Georgian staircase ascending cleanly F1 -> F2 -> F3, welcome console table w/ rose carnation bouquet, framed Phi Mu Delta Epsilon composite wall, and chandelier.
  2. **Formal Living Parlor & Piano Room** (South bay of Main House — aligned directly with the wide East bay window & **working South exterior brick chimney fireplace**!): carved white Georgian fireplace surround + glowing firewood hearth + framed rose-and-gold **Phi Mu Coat of Arms** over mantel, rose-and-cream Persian rug, tufted rolled-arm velvet/linen sofas & wingback armchairs, coffee table, and gloss-white/ebony baby grand piano.
  3. **Formal Chapter & Study Library** (North-East bay of Main House): built-in white Georgian open bookcases stocked with colorful books & brass bookends, study tables w/ emerald/rose banker's lamps, sculpted chairs, and Phi Mu philanthropy trophy display.
  4. **Grand Dining Hall & Sunroom** (South-West & West Addition — directly aligned with the twin huge West alley picture windows & glazed rear entry!): long oak banquet tables w/ blush-rose runners, white place settings, bud vases w/ pink carnations, contoured colonial dining chairs, and serving credenza.
  5. **Commercial Sorority Kitchen & Pantry** (North-West Addition — directly aligned with the 3 navy-awning kitchen windows & stainless exhaust fan!): commercial speckled epoxy floor, glossy white subway-tile backsplash, 6-burner spider-grate gas range w/ red knobs, stockpot & ducted stainless hood, prep island, recessed double stainless sink w/ gooseneck pre-rinse sprayer, twin split-door stainless reach-in refrigerators, white Shaker cabinets, and rear pantry exit.
  6. **North Wing Chapter Meeting Room, House Director Suite & ADA Powder Room** (North Addition Wing 1F): formal Chapter Meeting Hall w/ Phi Mu quatrefoil backdrop, officer dais/lectern & seating rows; House Director's parlor/office suite; tiled 1F powder room; North Fire Stairwell ascending F1 -> F2.
- **Level 2 (`Z = 3.44 .. 6.32 m`, 2.88 m clear):**
  - Walkable central Georgian corridor + North Wing double-loaded corridor w/ blush-rose & cream runners, open Georgian main stairwell w/ 3-sided code-compliant safety balustrades, North fire stairwell, **12+ furnished 2-sister & 3-sister chapter bedrooms** (beds w/ rose/white quilted duvets & smooth pillows, study desks w/ laptops & lamps, contoured ergonomic chairs, wardrobes, framed wall art), **2F Study & TV Lounge** overlooking the East portico, access door to the **West Sundeck Terrace** behind the white privacy parapet, and **2 large tiled Community Sorority Bathrooms** (subway-tile wainscot, square ceramic floor tile, multi-basin Shaker vanities w/ hollow recessed porcelain bowls & curved gooseneck faucets, framed mirrors + linear vanity lights, floor-pilastered toilet stalls w/ stainless overhead headrails & sculpted porcelain toilets, and glass-enclosed showers).
- **Level 3 Attic Dormitory (`Z = 6.52 .. 10.45 m`, sloped ceiling inside Main Georgian Gable):**
  - Open switchback top landing of Main Staircase behind 3-sided balustrade, bright **Attic Sleeping Dormitory ("Cold Dorm") & Study Alcoves** illuminated by all **7 East gabled dormers**, the **4-window West shed dormer + 2 gabled dormers**, and the **2 South gable attic windows**, furnished with neat rows of dorm beds (`>65 cm` sloped-ceiling clearance), nightstands, study carrels, and skylight-bright native recessed fixtures.

---

## 5. Technical Quality & Material Targets
- **Materials:** 100% portable procedural PBR (deep kiln-variegated Georgian red-brown running-bond brick calibrated for neutral physical `MULTIPLE_SCATTERING` daylight `bg=0.16, AgX exposure=0.0`, weathered dark charcoal-brown asphalt shingles, crisp painted white clapboard/trim/shutters, warm buff limestone sills/coping, straight-grain walnut & oak woods, rose/cream carpets & upholstery) + **3 crisp self-contained packed RGBA graphic PNGs** (Gold Barbed Phi Mu Quatrefoil exterior/parlor crest, `PHI MU / Founded 1929` limestone monument plaque, and Delta Epsilon chapter composite wall).
- **Lighting:** 100% native architectural illumination (every `LIGHT` paired with a physical luminaire mesh and strictly configured with `visible_camera=False`, `visible_glossy=False`, `visible_transmission=False`).
- **Geometry:** Exact 18-vertex GIS FID 772 footprint, `0` blocked glazing panes, `0` same-facing Z-fighting pairs, and **`0` true-2D SAT different-material coplanar overlaps**.
