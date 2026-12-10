# R220 — Theta Chi Fraternity (Alpha Delta Chapter)

- **Stable Asset ID:** `massing_house_301841328_39f169f`
- **Official Building Name:** Theta Chi (Alpha Delta Chapter)
- **Address:** 800 David Ross Road, West Lafayette, IN 47906 (Tower Acres, north of Tower Drive / southeast of David Ross Road)
- **Purdue Campus GIS Feature:** `BuildingShapesZip4` `FID 760` (`BLDG_ABBR = SOHC`, `OWNER = GREEK`, `ADDRESS = 800 David Ross Rd`)
- **Historical Dates:** Alpha Delta Chapter chartered March 26, 1920; current chapter house constructed **1966** ($450,000); major architectural renovation and front facade/atrium expansion completed **1999**; houses **100+ brothers** with central air conditioning.

---

## 1. Primary Sources & Photographic Evidence

All existing first-pass evidence in `audit/theta_chi/` was preserved untouched and supplemented with high-resolution Esri World Imagery aerial ortho, street context, and additional official Purdue Theta Chi chapter house interior/exterior photographs saved in `audit/massing_house_301841328_39f169f/second_pass/sources/`:

| Source | File / URL | Verified Architectural Evidence |
|---|---|---|
| Purdue Campus GIS `FID 760` | `audit/theta_chi/sources/purdue_gis_fid760_2026-10-26.json` | Official identity (`Theta Chi`, `800 David Ross Rd`), exact 10-vertex campus ground polygon (`770.08 m²`, `X = [-1099.351, -1060.033]`, `Y = [668.341, 698.449]`). |
| Esri World Imagery (`z=19`) + GIS Overlay | `audit/massing_house_301841328_39f169f/second_pass/sources/esri_aerial_fid760_overlay.jpg` | **Resolves first-pass orientation uncertainty:** proves definitively that the photographed facade with the projecting `ΘΧ` pedimented tower, 3 arched porch bays, concrete flagpole plaza, and stepped West 3-story wing faces **SOUTH-SOUTHWEST toward Tower Drive** (edges `V1->V0->V9->V8->V7->V6`), while the paved parking lot runs along the **NORTH** rear wall (`V2->V3->V4->V5`) off David Ross Rd. |
| Esri World Street Map (`z=18`) | `audit/massing_house_301841328_39f169f/second_pass/sources/esri_street_context.jpg` | Confirms Tower Drive curving along the South front lawn and David Ross Rd running NW-to-NE along the rear lot. |
| Official National Exterior Photo (Winter) | `audit/theta_chi/sources/theta_chi_national_alpha_delta_house.jpg` | High-res SE oblique showing: 2 South segmental brick porch arches + 1 East corner segmental porch arch (`V8->V7`), `1.38 m` recessed SE porch step (`V6->V7`), silver flagpole, projecting cream-limestone `ΘΧ` entrance tower with pediment & arched 2F window, bold paneled cream belt course, wide multi-pane 2F windows, downspout in SE inside corner, and main East facade stepping out with curved-lintel 2F window. |
| Legacy Purdue Chapter Exterior Photo (2004-05-02) | `audit/theta_chi/sources/image316.jpg` | Full unobstructed South oblique proving **two interlocking hipped roofs** (higher 3-story West block + lower 2-story Front/East wing), cream CMU walkout lower level on the West wing with arched walkout entry & curved retaining cheek wall, 3 rows of red-brick residential windows on West wing (with curved limestone lintels on 2F, horizontal cream band between 2F/3F, and tall upper cream frieze), and the **massive East brick chimney with flared classical cream cornice cap** rising above the roof ridge. |
| Official Chapter Website Photos (2018–2022) | `audit/massing_house_301841328_39f169f/second_pass/sources/about_img1.jpg`, `about_img2.jpg`, `housing_IMG_5047_2022.jpg`, `housing_IMG_0426_2021.jpg` | Crisp closeup of the projecting front wing's West return (`2` side-by-side 2F multi-pane windows over blank brick & paneled belt course), lower CMU walkout masonry & arched doorway (`about_img2.jpg`), illuminated nighttime front facade confirming exact arch count & window layout (`housing_IMG_5047_2022.jpg`), and the **double-height Grand Atrium Foyer** with sweeping staircase, curved mezzanine drum, white coffered ceiling, Gothic `Theta Chi / Alpha Delta` wall lettering, and full-color Theta Chi Coat of Arms (`housing_IMG_0426_2021.jpg`). |
| Official Interior Photographs (2006-11-02) | `audit/theta_chi/sources/image1743.jpg`, `image1744.jpg`, `image1747.jpg`, `image1749.jpg` | Authentic Formal Room finishes: sage-green painted walls, deep burgundy patterned Axminster carpet, rich dark walnut coffered beams & raised-panel wainscoting, walnut fireplace surround with cream ceramic tile & gas log fire, dark espresso leather sofas, round iron-base walnut coffee table, 3-bay illuminated glass-front mahogany trophy cabinets (`ΘΧ` paddles, gold/silver trophies, framed Alpha Delta Charter), rectangular walnut formal table with olive-green bentwood leather armchairs, and tall carved walnut grandfather clock. |

---

## 2. Exact Campus World-Space Frame & Footprint Contract

- **Scene:** `Building_massing_house_301841328_39f169f`
- **Sole Collection:** `Asset_massing_house_301841328_39f169f`
- **Root Empty:** `AssetRoot_massing_house_301841328_39f169f` at identity `(0.0, 0.0, 0.0)` (all geometry built in campus world space with identity placement transform).
- **Exact Orthogonal Local Building Frame `(U, V, Z)`:**
  - Local origin in campus world XY: `(-1100.333722, 674.566003)`
  - `+U` axis (ESE, along North wall `V2 -> V3`): `(0.98443730, -0.17573616)` (`-10.1215°`)
  - `+V` axis (NNE, along West wall `V1 -> V2`): `(0.17573616, 0.98443730)` (`+79.8785°`)
  - **GIS Footprint Envelope:** `U in [0.000, 36.803] m`, `V in [0.000, 24.260] m` (`~770 m²`):
    - **West 3-Story Residential + Walkout Block:** `U = 0.00..26.26 m`, `V = 5.58..24.26 m`
    - **East 2-Story Wing:** `U = 26.26..36.80 m`, `V = 3.485..23.18 m` (`1.08 m` north step at `U = 26.26`)
    - **Front South Projecting Public/Atrium Wing:** `U = 19.50..35.42 m`, `V = 0.00..5.58 m` (`1.38 m` east recess at `V = 3.485` matching `V6->V7->V8`, with the `ΘΧ` limestone risalit projecting `0.30 m` proud at `U = 23.20..26.50 m`).

---

## 3. Photo-Calibrated Vertical Massing & Discrepancies Fixed vs. Baseline

The first-pass model (`8.5/10`) was explicitly flagged for simplified single-level height (`Z = 7.1 m` eave / `8.8 m` ridge), unverified facade orientation, omitted stepped hip roofs, omitted East chimney, and omitted cream entablature/belt courses. Second-pass photographic calibration resolves every discrepancy:

| Element | First-Pass Baseline | Second-Pass Verified (`revision_r01`) |
|---|---|---|
| Facade Orientation | Unverified estimate; arches misplaced | **Verified South-Southwest toward Tower Drive** via Esri `z=19` aerial overlay (`esri_aerial_fid760_overlay.jpg`). |
| Porch Arch Layout | 3 flat South arches with thin canopy | **2 South segmental brick arches + 1 East corner segmental arch** recessed `1.38 m` behind the East wall, supporting a full 2nd-story brick & limestone facade. |
| Roof Silhouette | Single flat low hip (`Z = 7.1 -> 8.8 m`) | **Two interlocking dark-charcoal hip roofs:** Front/East 2-story wing eave `Z = 8.95 m` / ridge `Z = 12.10 m`; taller West 3-story block eave `Z = 10.65 m` / ridge `Z = 13.45 m`. |
| Iconic Landmarks | Omitted | **Massive East brick chimney with flared classical cream cornice cap (`Z = 13.95 m`)**, carved recessed **`ΘΧ` limestone risalit & pediment**, SE concrete flagpole plaza with **14.2 m silver aluminum flagpole**, and **SW cream CMU walkout lower level with arched entry**. |
| Materiality | 7 flat single-color Principled BSDFs | Rich procedural multi-scale UV brickwork (`TC_Brick_Red`), coursed cream split-face CMU (`TC_CMU_Cream`), honed Indiana limestone trim (`TC_Limestone_Trim`), weathered architectural dark charcoal shingles (`TC_Roof_Shingle`), clear low-E glazing, and 2×-supersampled packed RGBA textures (`//textures/TC_*.png`). |
