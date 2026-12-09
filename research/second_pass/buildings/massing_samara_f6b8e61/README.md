# R192 SAMARA (John E. and Catherine E. Christian House) — Second-Pass Research Dossier

- **Stable Asset ID**: `massing_samara_f6b8e61`
- **Asset Path**: `modular/buildings/massing_samara_f6b8e61.blend`
- **Scene / Exported Collection**: `Building_massing_samara_f6b8e61` / `Asset_massing_samara_f6b8e61`
- **Address**: 1301 Woodland Avenue, West Lafayette, IN 47906 (east of Northwestern Avenue, north of Purdue Ross-Ade Stadium)
- **Historic Designation**: National Historic Landmark (February 2015); NRHP (Dec 1992); HABS `IN-247` (Library of Congress `in0561`)
- **Architect**: Frank Lloyd Wright (designed 1950–1954; constructed April 1955 – September 1956; restored 2022–2024 by Indiana Landmarks & John E. Christian Family Memorial Trust)
- **Reference Condition**: Current post-restoration museum state (2024–2026), incorporating the restored patinated verdigris copper Samara fascia, white marble-chip roof membrane, patinated copper chimney cap, and fully restored Frank Lloyd Wright interiors and furnishings.

---

## 1. Identity, Coordinate Registration & Orientation Reconciliation

### Campus World Registration
- `massing_samara_f6b8e61.blend` is a **campus-world direct-linked asset** (`placement_transform`: identity; collection offset zero).
- Existing verified campus world envelope (`manifest.json`):
  - `X`: `[-261.211 m, -233.368 m]` (center `-247.29 m`, span `27.84 m`)
  - `Y`: `[1228.967 m, 1254.871 m]` (center `1241.92 m`, span `25.90 m`)
  - Plan scale calibrated directly from HABS Sheet 3 (`85'-7 7/8"` = `26.108 m` overall length across enclosed walls + terrace), rotated to campus grid at `ANG = -63.5°` (drawing +X axis points ESE along `U = (cos -63.5°, sin -63.5°) = (0.4462, -0.8949)`; drawing +Y axis (upward on Sheet 3) points ENE along `V = (0.8949, 0.4462)`).
- **Cross-check with ESRI z19 Aerial (`esri_z19_samara_3x3.jpg`) & HABS Sheet 2 (`Site Plan`)**:
  - Northwestern Avenue runs NW–SE along the southwest boundary of the lot.
  - The cantilevered **Carport** extends **WSW** toward Northwestern Ave (supported by the brick Tool Crib).
  - The **Bedroom Wing** (Guest Bedroom, Master Bedroom, Study) sits at the **NNW** end.
  - The **Dining Room** projects **ENE** toward the wooded ravine.
  - The **Living Room & Open Pergola Terrace** sit at the **ESE/SSE** end, with the open pergola trellis clearly visible on the ENE edge in `esri_z19_samara_3x3.jpg`.
  - **HABS Label Note**: HABS Sheets 4–5 label the Entrance / 3-slot-window wall "Southeast Elevation" and the Pergola / Living-Dining garden wall "Northeast Elevation" using approximate cardinal shorthand; in true geographic/campus coordinates (verified by Sheet 2 North arrow & ESRI aerial), the Entrance / 3-slot-window facade faces **WSW** (~243.5° azimuth), the Living Room terrace / pergola facade faces **ENE** (~63.5° azimuth), the Guest/Master end faces **NNW** (~333.5°), and the Living Room end terrace faces **SSE** (~153.5°). Both HABS sheet names and true campus directions are cross-referenced throughout this dossier so zero confusion occurs.

### Vertical Datum Reconciliation (`Z >= 0.000 m`)
- HABS Sheets 4–7 report elevations relative to `ENTRANCE 0'-0"`:
  - `LIVING ROOM`: `-1'-10"` (`-0.559 m`)
  - `ENTRANCE / FOYER / DINING / KITCHEN / BEDROOMS`: `0'-0"` (`0.000 m`)
  - `BOTTOM ROOF` (lower soffit): `+6'-7 3/4"` (`+2.026 m`)
  - `ROOF SURFACE` (upper flat roof): `+9'-6 1/2"` (`+2.908 m`)
  - `CHIMNEY` (brick top): `+14'-4 1/2"` (`+4.382 m`), plus patinated copper chimney cap (`~+0.09 m`)
- Critically, **HABS Sheet 7 (Sections C-C & D-D)** and **Alexander Vertikoff's entry photograph** show that the **Carport driveway, Tool Crib base, outer entry walk, and Sunken Living Room** sit at the lower `-1'-10"` grade, while **3 exterior Cherokee red concrete steps** rise up to the Main Entrance datum (`0'-0"`).
- The baseline `.blend` placed Entrance at `Z = 0.000` and buried the sunken living room at `Z = -0.649 m` (which clips below the flat `Z = 0.0` campus terrain plane!).
- **Revision `r01` Datum**: Place the lowest ground contact (`Carport driveway base`, `Living Room slab base`, `Terrace parapet footings`) cleanly at **`Z = 0.000 m`**, with:
  - `Z_CARPORT = 0.060 m` (brick paver / carport slab top)
  - `Z_LIVING = 0.100 m` (sunken living room Cherokee red floor top)
  - `Z_MAIN = 0.659 m` (exact `+1'-10" = +0.559 m` above sunken living room; 3 exterior Cherokee red steps rise from entry walk to entry threshold!)
  - `Z_LOW_SOFFIT = 2.685 m` (`Z_MAIN + 2.026 m`; giving authentic `2.625 m` / `8'-7"` clear headroom under the cantilevered carport!)
  - `Z_LOW_ROOF_TOP = 2.905 m` (`0.22 m` slab thickness)
  - `Z_UPPER_CEIL = 3.365 m` (`Z_MAIN + 2.706 m` = `8'-10 1/2"` above entrance, `10'-8 1/2"` soaring ceiling above sunken living room!)
  - `Z_UPPER_ROOF_TOP = 3.567 m` (`Z_MAIN + 2.908 m` = exact `9'-6 1/2"` above entrance!)
  - `Z_CHIMNEY_BRICK = 5.041 m` (`Z_MAIN + 4.382 m` = exact `14'-4 1/2"` above entrance!), copper cap top at `5.130 m`.

---

## 2. Exterior Elevations & Source-Linked Opening Schedules

### A. Entry / Street-Approach Facade (HABS "Southeast Elevation" — Sheet 4 Top; True Campus WSW)
Moving left-to-right (NNW -> SSE) along the `85'-7 7/8"` front facade:
1. **Guest Bedroom Brick Corner** (`7'-11 3/4"`): Solid red Attica brick wall rising to lower roof soffit (`2.026 m` above main floor), crowned by folded copper Samara fascia.
2. **Study Window Run** (`7'-10"` + `13'-4"`): Low brick sill wall (`~0.95 m` above main floor) transitioning to full-height brick wall at Hall Bath, with high mahogany-framed casement/ribbon windows and French garden doors opening onto the entry terrace (`Sheet 3`, `Sheet 4`, `Vertikoff photo`).
3. **Hall Bath Narrow Casement** (`~2'-6"`): High mahogany-framed frosted window tucked under the deep soffit.
4. **Main Entrance Glazed Bay & Door** (`19'-6 5/8"` bay; detailed on **HABS Sheet 8 Left** & **Vertikoff / Daguerre 2024 photos**):
   - Deep cantilevered lower roof soffit with warm cream plaster finish and recessed circular downlights.
   - **3 full-height fixed glass panels** (`4'-1"` module each) framed in crisp vertical Philippine mahogany mullions with bottom wood kick-rail and top head rail.
   - **Solid flush Philippine mahogany entrance door** (`~3'-2"` wide) recessed at the right (SSE) return perpendicular/flush to the red brick wall, with Wright geometric wood pull.
   - **3 Cherokee red concrete entry steps** leading up from the carport/garden walk to the entry terrace.
   - **Paolo Soleri Wind Bell #3** (HABS Sheet 16) suspended from the outer corner of the entry soffit, plus pierced copper **Samara Hanging Pendant Light** (HABS Sheet 15).
5. **Living Room Full-Height Brick Wall with 3 Vertical Slot Windows** (`28'-3"`, detailed on **HABS Sheet 9** & **`IMG_5982`**):
   - Full-height red Attica brick rising **unbroken to the UPPER roof edge** (NO lower roof projection and NO clerestory here — crowned by a clean patinated copper coping fascia!).
   - **3 tall narrow recessed vertical slot windows**, each **`1'-5 1/2"` (0.445 m) wide**, separated by **`2'-9 3/4"` (0.857 m) brick piers**, with sloped red brick header sills (`~0.85 m` above upper banquette platform / `~1.51 m` above `Z=0`) and warm mahogany jambs & heads (`~2.45 m` above main floor).
6. **SE Living Terrace Return & Brick Parapet** (`7'-11 1/2"`): Low red brick terrace parapet wall (`~0.95 m` above terrace floor) wrapping the right corner under the projecting lower roof & copper Samara fascia.

### B. Carport & Living Terrace End Facade (HABS "Southwest Elevation" — Sheet 4 Bottom; True Campus SSE/SSW)
Moving left-to-right (WSW -> ENE) along `93'-1 1/4"`:
1. **Cantilevered Carport & Brick Tool Crib** (`5'-4 3/8"` crib + `22'-0 5/8"` open span):
   - Flat cantilevered lower roof (`Z_LOW_SOFFIT = 2.685 m`) wrapped entirely in the 2'-0" folded patinated copper Samara fascia, spanning dramatically from the house mass out to the hollow red brick **Tool Crib** (`9'-6"` x `4'-2"`, with recessed mahogany storage door facing the driveway).
   - Brick-paved driveway/carport floor cleanly graded at `Z = 0.06 m`.
2. **Entry Return & Living Room Brick End** (`10'-9 1/2"`): Full-height brick living room return rising to the upper roof.
3. **Living Room SE Glazed Wall & Brick Terrace Parapet** (`25'-7"` + `2'-1"`):
   - Full-height mahogany-framed glass wall with pairs of French doors opening onto the Cherokee red terrace behind the low red brick parapet wall (`Sheet 4 Bottom`, `Sheet 8 Right`).
   - Perforated mahogany **Samara clerestory band** directly above the lower roof soffit along the upper roof step-up.
   - Red brick chimney rising cleanly behind the upper roof (`14'-4 1/2"` above entrance).

### C. Garden / Pergola Facade (HABS "Northeast Elevation" — Sheet 5 Bottom; True Campus ENE)
Moving left-to-right (SSE -> NNW) along `84'-11 3/4"`:
1. **Living Room Garden Terrace, Open Pergola & Perforated Clerestory** (`7'-11 1/2"` + `24'-11"`):
   - Continuous low **red Attica brick terrace parapet** enclosing the raised terrace and built-in planter bed (`samara_org_home_01_samara-footer-bg.jpeg`).
   - **Lower roof perimeter band** with 2'-0" folded copper Samara fascia framing a **large rectangular open pergola cutout** bridged by **8 mahogany pergola rafters** and supported at the planter line by **4 iconic dark-red/turquoise-banded vertical posts** (`Sharing-Your-Love-for-Samara.jpg`, `samara-footer-bg.jpeg`).
   - **Floor-to-ceiling mahogany French doors & fixed glass** (HABS Sheet 8 Right: two pairs of `3'-10 1/2"` French doors + `4'-1"` fixed glass + mitered glass corner at SSE!).
   - **6-bay perforated Philippine mahogany Samara clerestory band** (HABS Sheet 13: `4'-0" x 1'-1 1/2"` pierced winged-seed boards) running continuously in the upper roof step-up above the lower roof soffit!
2. **Dining Room Projecting Wing** (`20'-1 1/2"`):
   - Projects ENE beyond the living room glass wall; full-height brick corner pier transitioning to **floor-to-ceiling mahogany French doors** & **mitered glass corner** (`Daguerre 2024 Dining Room photo`), crowned by upper roof copper fascia.
3. **Kitchen / Service Garden Door & Master/Guest Bedroom Ribbon Windows** (`15'-3 1/4"` + `12'-8 1/2"`):
   - Brick exterior walls rising to sill height (`~1.05 m` above main floor) with continuous horizontal mahogany-framed **casement ribbon windows** tucked directly beneath the deep lower roof overhang and folded copper Samara fascia (`wp_00`, `wp_03`, `Sheet 5 Bottom`).

### D. Bedroom Wing / Driveway Facade (HABS "Northwest Elevation" — Sheet 5 Top; True Campus NNW)
1. **Low Brick Garden Screen Wall** (`~41'` along site contour): Low horizontal red Attica brick wall framing the private lanai/garden.
2. **Guest Bedroom Brick End Wall** (`13'-0 3/8"`): Solid red brick wall rising cleanly to lower roof soffit.
3. **Master Bedroom & Hall Ribbon Windows** (`10'-1 1/2"` + `3'-3"`): Low red brick sill wall + continuous mahogany-framed high ribbon windows overlooking the brick driveway (`wp_00`, `wp_03`), with pierced copper **Samara hanging light** under the eave.
4. **Carport Open Elevation & Tool Crib** (`19'-3 3/8"` + `5'-4 3/8"`): Sweeping horizontal cantilever with crisp 2'-0" folded verdigris copper fascia edge.

---

## 3. Signature Architectural Profiles & Depths (HABS Sheets 8–16)
1. **Folded Patinated Copper Samara Fascia (Sheet 13, `wp_00`, `wp_03`, `Daguerre 10.24-17`)**:
   - Repeating **2'-0" (0.610 m)** linear module around the entire **lower roof** perimeter (carport, bedroom wing, entry canopy, and terrace/pergola perimeter).
   - Height `1'-1 1/2"` (`0.343 m`) sloping outward from bottom drip edge to top crest (`~0.16 m` top projection), with bold 3D **projecting V-chevron triangular fins** (`~0.24 m` peak projection at top, tapering to a point at the bottom edge) and recessed stepped horizontal trim bands between fins.
   - Upper roof perimeter uses a crisp, slender flat patinated copper drip-edge fascia (`0.22 m` tall) WITHOUT dangling folded fins, matching HABS Sheets 4–5 & `wp_03`.
2. **Perforated Mahogany Samara Clerestory Boards (Sheet 13, `Sharing-Your-Love-for-Samara.jpg`, `Daguerre 10.24-67`)**:
   - Module `4'-0" wide x 1'-1 1/2" tall` (`1.219 m x 0.343 m`), double-layered Philippine mahogany planks with real through-cutout geometry: sweeping diagonal **winged-seed silhouette** + **3 tiny inverted triangular perforations** along the upper spine, glazed with clear non-TIR glass.
3. **Attica Red Brick with Deeply Raked Horizontal Joints (HABS Data p.5, `IMG_5982`)**:
   - Deep reddish-brown Attica brick (`245 mm x 70 mm` apparent course), deeply raked horizontal bed joints casting dark shadow lines, flush vertical head joints to emphasize prairie horizontality.
4. **Paolo Soleri Wind Bell #3 (Sheet 16, `Daguerre 10.24-17`, Vertikoff photo)** & **Samara Hanging Pendant Lights (Sheet 15)**:
   - Ribbed bronze/verdigris wind bell with 7-tier finned crown and diamond clapper suspended at the entry soffit corner; tapered triangular pierced copper pendant lanterns suspended under the entry and driveway eaves.
5. **Samara Motif Bench (Sheet 14)**:
   - `8'-0"` winged angular Philippine mahogany slab bench (`125°` chevron angle) resting on three sculptural stone plinth blocks on the garden terrace.

---

## 4. Material & Color Palette (Multi-View Post-Restoration Verification)
- **Attica Red Brick**: Deep warm terracotta-crimson (`sRGB ~0.42, 0.14, 0.09`, per-brick variation, matte roughness `0.78`, deeply raked dark horizontal mortar joints).
- **Patinated Verdigris Copper Fascia & Chimney Cap**: Rich oxidized turquoise-verdigris (`sRGB ~0.18, 0.44, 0.36`, subtle bronze streaks, metallic `0.55`, roughness `0.48`).
- **Philippine Mahogany Woodwork & Furniture**: Warm satin honey-amber mahogany (`sRGB ~0.48, 0.24, 0.10`, visible fine horizontal/vertical wood grain, roughness `0.36`).
- **Cherokee Red Scored Concrete Floor**: Signature Wright pigmented deep brick-red concrete (`sRGB ~0.44, 0.15, 0.09`, scored on exact `4'-0" = 1.219 m` modular grid joints, semi-gloss waxed roughness `0.34`).
- **Golden-Ochre Wool Carpet**: Warm mustard-gold low-pile carpet (`sRGB ~0.68, 0.56, 0.22`, woven micro-texture, roughness `0.90`) covering the sunken living room center, steps, dining room center, hallway, and bedrooms.
- **Warm Cream/Sand Plaster Ceilings & Soffits**: Soft warm ochre-cream plaster (`sRGB ~0.82, 0.75, 0.63`, roughness `0.85`).
- **Upholstery & Textiles (1972 FLW Foundation / 2024 Restoration Palette)**:
  - Built-in Banquette & Lounge Chairs: Vibrant **chartreuse / moss-lime green** (`sRGB ~0.38, 0.52, 0.10`), **golden ochre** (`sRGB ~0.72, 0.46, 0.12`), **burnt orange** (`sRGB ~0.68, 0.26, 0.08`), **magenta accent pillows** (`sRGB ~0.62, 0.08, 0.36`), and **oatmeal tweed** (`sRGB ~0.74, 0.69, 0.58`).
  - Draperies: Full-height pleated **oatmeal-linen** (`sRGB ~0.74, 0.67, 0.54`).
- **White Marble-Chip Flat Roof Gravel**: Bright warm pale stone-gray gravel (`sRGB ~0.72, 0.71, 0.66`, fine pebble grain, roughness `0.92`).
- **Non-TIR Architectural Glazing**: Cycles Transparent + Fresnel Glossy shader (`Is Shadow Ray` -> Transparent BSDF) so exterior views show subtle sky reflection + clear interior depth, and sunlight streams cleanly through French doors, slot windows, and pierced Samara clerestories without black TIR artifacts.

---

## 5. Gap & Uncertainty Register
1. **Kitchen & Bathroom Interior Photos**: While HABS Sheet 3 (Floor Plan), Sheet 6 (Section A-A/B-B), and HABS written data confirm the exact layout, counter runs, sink/range/fridge positions, folding kitchen screen, utility laundry core, master bath shower/vanity, and hall bath tub/vanity, direct post-2024 color photographs of the two bathrooms and guest bedroom were not publicly hosted on `samara-house.org`. Their materials (Philippine mahogany cabinetry, Attica brick walls, Cherokee red concrete / ceramic tile, warm plaster ceilings) are strictly derived from HABS IN-247 architectural specifications and consistent with the photographed rooms.
2. **Site Topography**: The actual lot slopes 14 ft west-to-east into a wooded ravine. Because the Purdue campus master uses a flat `Z = 0` ground datum, the model cleanly sets its lowest grade (carport driveway, outer walk, terrace footings, and sunken living room base) at `Z = 0.000 m` and rises via the authentic 3 Cherokee red entry steps to the main floor at `+0.659 m`, preserving exact internal level differentials (`1'-10"` sunken living room) with zero underground geometry.
3. **Off-Footprint Woodland Ave Entrance Gate**: Documented in HABS Sheets 1, 10, 11 (`~25 m` northeast at Woodland Ave). Because it lies well outside SAMARA's manifest building footprint (`[-261.2, -233.4] x [1229.0, 1254.9]`), it is intentionally excluded from the building asset to preserve exact footprint compliance.
