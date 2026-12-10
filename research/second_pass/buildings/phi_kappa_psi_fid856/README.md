# R218 Phi Kappa Psi / Indiana Delta (`phi_kappa_psi_fid856`) — Second-Pass Architectural Dossier

## 1. Identity, Address & Footprint Crosswalk
- **Chapter / Building:** Phi Kappa Psi Fraternity — Indiana Delta Chapter at Purdue University
- **Address:** 1307 Tower Drive, West Lafayette, IN 47906 (Tower Acres Greek neighborhood)
- **Registry / Asset ID:** `R218` · `phi_kappa_psi_fid856` · `modular/buildings/phi_kappa_psi_fid856.blend`
- **Purdue GIS Feature:** `FID 856` (`ADDRESS="1307 TOWER DR"`, `OWNER="GREEK"`, legacy stale label `BUILDING_N="Phi Kappa Tau"`, `Extrution=53` ft ≈ `16.15 m`).
- **Construction Record:** Built ~2009–2010 by **C.F. Jones Group** (`24,000 sq ft`, `$3.2M`, Georgian / Greek Revival residence) for the Indiana Delta House Corporation (corroborated by *The Shield of Phi Kappa Psi*, Summer 2010, p. 28, `sources/national_phipsi_page174.jpg`, and `sources/official_chapter_contact_2026-10-27.html`).
- **Local Coordinate Frame (Exact FID 856 Polygon Centroid):**
  - `placement_origin_xy_m = [-1116.752906, 605.237879]` (preserved verbatim from `manifest.json`).
  - Principal axes (right-handed):
    - **`+U` (NE, along main ridge):** `(+0.840606, +0.541648)` (`+32.80°`), total span `U = -16.955 .. +16.962 m` (`33.92 m`).
    - **`+V` (NW, FRONT entry facade facing Tower Drive):** `(-0.541648, +0.840606)` (`+122.80°`), `V = -6.385 .. +6.242 m` (`12.63 m` main depth).
    - **`-V` (SE, REAR walkout elevation facing parking lot & basketball court).**

## 2. Critical First-Pass Defect Corrected in Second Pass: 180° Front/Rear Orientation Flip
- Cross-checking `audit/phi_kappa_psi_fid856/sources/esri_aerial_1307_tower.jpg`, `aerial_footprint_overlay.jpg`, and C.F. Jones contractor photographs (`photo_1.jpg`–`photo_8.jpg`) proves unequivocally that the first-pass model (`build_phi_kappa_psi_fid856.py`, `front_idx = 6`) placed the front portico **180° backwards** on the SE parking-lot wall (`-V`):
  - **Tower Drive** runs along the **North and West** edges of the parcel (`esri_aerial_1307_tower.jpg`), with the curved concrete front walkway leading straight to the **4-column Front Portico on the NW facade (`+V`, edge `V00->V01`)**.
  - The **Rear Elevation (`-V`, SE, edge `V06->V07`)** faces the **South/East asphalt parking lot**, two conical evergreens on the SE lawn, and the **SW concrete basketball court & square hipped-roof brick outbuilding** (`photo_3.jpg`, `photo_4.jpg`, `photo_7.jpg`, `esri_aerial_1307_tower.jpg`).
  - The **Lower-Level SW Walkout Sun-Porch** with dark hipped shingle roof and curved white arched fascia brackets (`photo_1.jpg` right side, `photo_8.jpg` foreground) sits at the **SW (`-U`) end** where grade slopes down toward the South parking lot.
- Second-pass `revision_r01` corrects the full building orientation 180° so Front Portico faces NW (`+V`, Tower Drive) and Rear Cantilevered Bay + Chimney Stack face SE (`-V`, parking lot), preserving the exact 12-vertex FID 856 local footprint.

## 3. Primary Photographic Exterior Specification (`photo_1.jpg`–`photo_8.jpg`, `esri_aerial_1307_tower.jpg`)
- **Material Hierarchy (4-Level Georgian / Greek Revival):**
  - **Lower Walkout Base (`LL`, `Z = 0.00..2.50 m`):** Split-face warm grey architectural concrete block (CMU) with pale limestone cap/water-table coping.
  - **Main & Second Levels (`1F`–`2F`, `Z = 2.50..8.85 m`):** Rich variegated red-brown running-bond brick (`UV`-mapped, non-Object coords) with pale cast-stone window sills and small centered square cast-stone header blocks above brick openings.
  - **Third Level Upper Frieze (`3F`, `Z = 8.85..11.65 m`):** Continuous smooth pale warm-cream/light-grey EIFS stucco frieze band wrapping ALL 4 elevations beneath the boxed white cornice and gutters.
  - **Roof (`Z = 11.65..15.65 m`, ridge `51.3 ft` matching GIS `53 ft`):** Charcoal architectural asphalt shingle hipped roof (`~32°` pitch) with white boxed eaves, gutters, and full-height vertical white downspouts.
- **NW Front Elevation (`+V`, `photo_1.jpg`, `photo_2.jpg`, `photo_8.jpg`):**
  - **Stepped 4-Column Classical Portico:** 4 massive subtly tapered square white piers with heavy stepped bases & capitals (`Z = 2.50..8.40 m`); **inner 2 columns step forward** (`+0.80 m`) relative to outer 2 columns.
  - **Stepped Paneled Balcony Parapet (`Z = 8.40..10.10 m`):** Solid classical recessed-panel white parapet with corner pedestals and heavy molded coping following the stepped center bay; raised **`1307`** numerals centered in the front frieze.
  - **Grand Classical Pediment (`Z = 11.65..15.65 m`):** Bold triangular front gable with smooth pale warm-grey stucco tympanum, crisp white raking cornice, inner recessed triangular molding, and large raised serif **`ΦΚΨ`** Greek letters.
  - **Behind Portico (`photo_1.jpg`, `photo_8.jpg`):** Split-face CMU raised entry terrace with wide entry steps, black wrought-iron railings, coffered portico soffit with hanging black lantern pendant, grand white double 6-lite French entry doors with flanking multi-pane sidelights & transom, raised **`ΦΚΨ`** letters above door lintel, centered **elliptical bullseye oval window** on `2F`, and flanking tall windows.
  - **Flanking Brick Wings & SW Walkout Sun-Porch (`photo_1.jpg`, `photo_8.jpg`):** Paired `2×2` mulled 6-over-6 windows on `1F`, single 6-over-6 windows on `2F` & `3F` stucco band; lower-level SW walkout porch with dark hipped shingle roof, curved white arched brackets/downspouts, split-face CMU piers, and multi-pane window band.
- **SE Rear Elevation (`-V`, `photo_3.jpg`, `photo_4.jpg`, `photo_7.jpg`):**
  - **Cantilevered White Stucco Central Bay (`2F`–`3F`):** Projects outward `-0.65 m` over `1F` red brick on 3 angled white corbel brackets; `1F` beneath has 2 wide paired multi-pane transom windows; `2F` & `3F` each have 2 widely spaced 6-over-6 windows.
  - **Nested Double Rear Gable & Tall White Chimney Stack (`Z = 11.65..17.55 m`):** Outer rear cross-gable framing an inner recessed triangular pediment, pierced at the apex by a tall square white stucco chimney/mechanical stack with molded cap; small cylindrical silver roof vent just NE (`+U`) of stack.
  - **Rear Walkout Base (`LL`):** Exposed split-face grey CMU walkout wall with recessed service door beneath a small dark shingled shed awning, round stainless mechanical exhaust hood on the SW (`-U`) left side, low CMU areaway wall, and sloped black wrought-iron railings.
  - **Wing Fenestration:** 3 vertical window columns on the SW (`-U`) wing + 2 columns on the NE (`+U`) wing across `1F`, `2F` (with cast-stone header blocks), and `3F` (stucco frieze).
- **Site Grounding (Strict `Z >= 0.000`):** Clean flat-grade masonry plinth & stepped front entry terrace on NW side + rear walkout terrace & black railings on SE side + organic multi-cluster evergreen landscaping along foundation.
