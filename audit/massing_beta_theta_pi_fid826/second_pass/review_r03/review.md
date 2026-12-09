# Independent Second-Pass Visual Review — Rank 178 Beta Theta Pi (`revision_r03`)

- **Building ID:** `massing_beta_theta_pi_fid826` (Beta Theta Pi Fraternity — Beta Mu Chapter, 150 Littleton St)
- **Asset:** `modular/buildings/massing_beta_theta_pi_fid826.blend`
- **Verified SHA-256:** `4727f06805ed74188a0dff2c39991f816db52ae2ef761e8149d35a5ec23c8466`
- **Reviewer:** `verifier-1` (Gemini, Independent Visual Reviewer #1)
- **Exterior Score:** **9.4 / 10.0**
- **Interior Score:** **8.0 / 10.0**
- **Overall Score:** **8.7 / 10.0**
- **Acceptance Threshold:** **10.0 / 10.0 (BOTH Exterior & Interior)**
- **Decision:** **`accepted: false`** — 6 concrete actionable findings (`R03-F01` through `R03-F06`) remain.

---

## Executive Summary

`revision_r03` achieves major strides over `revision_r02`: all r02 exterior portal/coping/eave/dormer fixes (continuous mitered central gable coping, authentic 7-spoke radial sunburst fanlight & twin dark-mahogany 4-panel doors, boxed Tudor eave cornices, exposed charcoal-slate dormer cheeks, 2-tier chamfered limestone quoins, and Esri z19/z20 aerial comparisons) are verified cleanly, alongside `0` SAT Z-fighting pairs (at 4 mm and 6 mm), `0` inverted normals across `9,067` closed manifold shells, `0` flat 2-node materials across `71` materials, `8/8` packed chapter artworks, `58/58` invisible area lights, and `0.07 mm` max deviation from the 19-vertex Purdue GIS FID 826 footprint.

However, independent Blender 5.3.1 probes (`review_r03/renders/`), uncropped full-building portrait cutaways, and a fresh BVH floating/clipping audit caught **1 real exterior roof-valley defect (`R03-F01`)** and **5 real interior defects (`R03-F02`–`R03-F06`)** that prevent acceptance under the strict `10.0 / 10.0` standard.

---

## Technical Verification Summary

| Gate / Check | Result | Notes |
|---|---|---|
| Asset opens cleanly in Blender 5.3.1 | **PASS** | Exact SHA-256 verified (`4727f068...c8466`) |
| Scene / Collection / Root Hierarchy | **PASS** | `Building_massing_beta_theta_pi_fid826`, `Asset_massing_beta_theta_pi_fid826`, `AssetRoot_*` at `(0,0,0)`, 0 stray/unparented |
| Clean Export (0 cameras, fonts, libs, unpacked images) | **PASS** | 8/8 packed images, 58/58 invisible AREA lights |
| 19-Vertex Purdue GIS FID 826 Wall Match | **PASS** | `0.00007 m` (`0.07 mm`) max deviation |
| Material Realism (`flat_2node_materials`) | **PASS** | `0` flat 2-node materials (`71` total) |
| SAT Coplanar Z-Fighting (4 mm & 6 mm, all 3 categories) | **PASS** | `0 / 0 / 0` at 4 mm and `0 / 0 / 0` at 6 mm |
| Centroid-Referenced Outward Normals | **PASS** | `0` inverted across `9,067` closed shells |
| Glazing Inward Clearance (86 panes, 3×3 raycast) | **PASS** | `0` strict (<18 cm), `0` near (<45 cm) |
| Floating Furniture / Wall Props (>18 mm gap) | **FAIL** | `9` groups detected (`19.1 mm` to `114.2 mm` off walls/ceiling) — see `R03-F06` |
| Exterior Roof Shell Continuity | **FAIL** | Pitch-black open triangular roof split at central gable south valley (`u=-4.20`) — see `R03-F01` |
| Interior Circulation, Lighting & Trim Continuity | **FAIL** | Unlit empty rooms on 2F/3F (`R03-F02`), wall-to-wall north stair blocking rooms (`R03-F03`), broken crown/rails above doors & missing exterior-wall trim (`R03-F04`), chair clipping oriel wall (`R03-F05`) |

---

## Exterior Scoring Breakdown (**9.4 / 10.0**)

1. **Windows, openings & facade rhythm — 3.0 / 3.0:** Crisp 7-spoke radial sunburst fanlight, identical twin 4-panel mahogany double doors, brass pulls, 13 voussoirs, and legible signage (`r03_ext_03_portal_macro.png`).
2. **Signature architectural elements — 2.5 / 2.5:** Continuous mitered Tudor gable coping meeting cleanly at `Z=15.00 m`, rusticated limestone arched bay, 2-tier chamfered quoins, boxed eaves, exposed slate dormer cheeks, and twin 3-pot chimneys.
3. **Proportions, massing, roof & silhouette — 1.4 / 2.0 (`-0.6`):** Exact GIS footprint and strong aerial roof massing, deducted for **`R03-F01`** (glaring black triangular split behind central Tudor gable south slope + brick seam + eave gutter hitting bay parapet + bay parapet membrane recess).
4. **Materials, color, depth & micro-detail — 1.5 / 1.5:** Rich brick, limestone, unified charcoal slate, bronze metalwork, `0` SAT Z-fighting, `0` inverted normals.
5. **Whole-building consistency across all views — 1.0 / 1.0:** Cohesive across all elevations and Esri z19/z20 aerials; unavailable street-level photos documented transparently in `sources/README.md`.

---

## Interior Scoring Breakdown (**8.0 / 10.0**)

1. **Architectural layout, circulation & floorplan fidelity — 1.1 / 2.0 (`-0.9`):** Deducted for **`R03-F02`** (pitch-black empty unlit room + dark unfurnished foyer-above alcove on BOTH 2F and 3F) and **`R03-F03`** (wall-to-wall North Stairwell trapping 1F Laundry/Powder rooms and 2F/3F northmost bedroom `B7` with no corridor bypass).
2. **Furnishings, fixtures & equipment realism — 1.8 / 2.0 (`-0.2`):** Rich bespoke furnishings across all showcase rooms; minor deduction for boxy green-brick banker's lamp shades in 1F Library (`R03-F06`).
3. **Materials, lighting, trim, millwork & signage — 1.4 / 2.0 (`-0.6`):** Deducted for **`R03-F04`** (disconnected stubby crown molding & picture rails broken over every bedroom/corridor door + complete absence of baseboards and crown molding on exterior window walls in Library, Chapter Room, Bedrooms, and Corridors).
4. **Zero clipping, floating, or geometric defects — 1.7 / 2.0 (`-0.3`):** Deducted for **`R03-F05`** (1F Chapter Room chair slicing directly into angled west oriel corner) and **`R03-F06`** (9 wall-art/sconce/panel groups floating `19–114 mm` off backing walls/ceiling).
5. **Cutaway clarity & room-by-room visual polish — 2.0 / 2.0:** Clean rendering and tonemapping (recommend rendering uncropped portrait cutaways and a clear 3F stair landing view in `revision_r04`).

---

## Actionable Findings (`revision_r04` Fix List)

### `R03-F01` (Exterior — Major): Open Black Triangular Roof Split Behind Central Tudor Gable South Slope & Bay Parapet Junction
- **Location:** `Ext_Roof` at `u = -4.20, v = 17.54..20.63, z = 9.36..14.80`, plus limestone bay roof parapet (`u = -5.1..0.22, v = 14.86..17.54, z = 9.44..9.64`).
- **Evidence:** `review_r03/renders/r03_ext_01_west_hero.png`, `review_r03/renders/r03_ext_02_gable_bay_macro.png`.
- **Defect:** The steep front Tudor gable south roof plane (`u = -8.11..-4.20, z = 9.36..14.80`) abruptly drops/steps at `u = -4.20` to a shallower connector roof (`u = -4.20..0.18, z = 10.08..13.70`) with NO vertical cheek closure wall, leaving a massive pitch-black triangular hole into the dark attic and exposing a bright orange-brick seam up the roof edge. At the eave, the south gable gutter collides into the limestone bay parapet corner, and the flat bay roof deck stops short of the east parapet edge leaving a dark shadow trench.
- **Required Fix:** Unify the central cross-gable roof pitch/ridge into the main north-south valley (or completely enclose `u = -4.20` with properly flashed slate/lead cheeks and valley flashing so zero dark gap or brick edge is visible from any angle), terminate the south gable eave gutter cleanly clear of the limestone bay parapet, and extend the flat limestone bay deck flush under all four parapet inner faces.

### `R03-F02` (Interior — Major): Pitch-Black Empty Unlit Room + Dark Empty Foyer-Above Alcove on BOTH 2F & 3F
- **Location:** (a) East-Center enclosed room `u = 4.7..7.9, v = 13.0..18.2` on 2F & 3F; (b) Above-Foyer alcove `u = 0.0..3.4, v = 9.2..15.0` on 2F & 3F.
- **Evidence:** `review_r03/renders/r03_int_07_full_cutaway_2f.png`, `review_r03/renders/r03_int_08_full_cutaway_3f.png`, `review_r03/renders/r03_int_09_2f_dark_void_probe.png`.
- **Defect:** Both upper floors have a ~16.6 m² pitch-black, totally empty, unlit enclosed room between the Main Staircase and East Bedroom `B4` (confirmed empty inside via probe `r03_int_09`), plus a dark unlit bare dead alcove directly above the 1F Foyer.
- **Required Fix:** Turn both spaces on 2F and 3F into lit, furnished functional fraternity spaces (e.g., East-Center bedroom/house-manager study suite with ceiling fixture + invisible AREA light, rug, bed/desk/shelving, artwork; Above-Foyer upper study lounge/reading nook with ceiling light, rug, table/chairs/bookcases).

### `R03-F03` (Interior — Major): Wall-to-Wall North Stairwell Blocks Access to North-End Rooms on ALL 3 Floors
- **Location:** North wing stairwell `u = -5.8..-0.9, v = 33.0..35.0` on 1F, 2F, and 3F.
- **Evidence:** `review_r03/renders/r03_int_06_full_cutaway_1f.png`, `review_r03/renders/r03_int_07_full_cutaway_2f.png`, `review_r03/renders/r03_int_08_full_cutaway_3f.png`.
- **Defect:** The North Stairwell spans the entire width of the north wing with no bypass corridor, trapping 1F Laundry & Powder Rooms behind the stairs (no path from Chapter Room) and trapping 2F/3F northmost bedroom `B7` (`v = 35.0..39.5`) behind the stairs (North Corridor dead-ends into the stair wall).
- **Required Fix:** Narrow/reconfigure the North Stairwell on the west side (`u ~ -5.6..-2.5`) to create a continuous walkable east-side hallway (`u ~ -2.4..-1.1`) bypassing past the stairs on all 3 floors, with real framed doorways into 1F Laundry & Powder Rooms and 2F/3F Bedroom `B7`.

### `R03-F04` (Interior — Major): Broken Crown Molding & Picture Rails Above Doors + Missing Baseboards/Crown on Exterior Walls
- **Location:** 2F/3F Bedrooms & Corridors (interior door walls) + exterior window walls across 1F Library, 1F Chapter Room, 2F/3F Bedrooms, and 2F/3F Corridors.
- **Evidence:** `review_r03/renders/r03_int_01_2f_bedroom_crown.png`, `review_r03/renders/r03_int_02_2f_corridor_rails.png`, `review_r03/renders/r03_int_03_1f_library_trim_lamps.png`, `review_r03/renders/r03_int_04_1f_chapter_chair_trim.png`.
- **Defect:** (a) Crown molding and picture rails on interior partitions have ~1.5 m missing gaps cut directly over door openings, creating floating stub bars (`r03_int_01`, `r03_int_02`); (b) exterior window walls across 1F Library, 1F Chapter Room, 2F/3F Bedrooms, and 2F/3F Corridors completely omit baseboards and crown molding.
- **Required Fix:** (a) Run crown molding and picture rails continuously corner-to-corner above all door headers (only baseboards & chair rails break at door casings); (b) add perimeter baseboards and continuous crown molding along ALL exterior window walls in every finished room.

### `R03-F05` (Interior — Moderate): 1F Chapter Room Chair Clipping Into West Oriel Wall Corner
- **Location:** `Int_Furnishings` at `u = -4.52..-4.74, v = 27.23..27.45, z = 0.88..1.17`.
- **Evidence:** `review_r03/renders/r03_int_04_1f_chapter_chair_trim.png`, `review_r03/renders/r03_int_06_full_cutaway_1f.png`, `review_r03/inspection_report.json` (`wall_dist_mm: 2.6 mm`).
- **Defect:** The middle west-side wooden/leather conference chair physically penetrates and clips straight into the angled plaster corner of the west oriel bay.
- **Required Fix:** Shift the Chapter Room conference table and chair row east (`+u` by ~0.35–0.45 m) so every chair clears all walls and corners by at least `0.30 m`.

### `R03-F06` (Interior — Minor): Floating Wall Art / Vanity Sconce (`19–114 mm`) & Boxy Library Banker's Lamps
- **Location:** 9 `Int_Furnishings` groups listed in `review_r03/inspection_report.json` + 1F Library study tables (`r03_int_03_1f_library_trim_lamps.png`).
- **Defect:** (a) Wall-mounted frames and fixtures along angled/perimeter walls float `19.1–114.2 mm` off their backing walls (`BT_ArtBellTower` at `(-6.051, 23.09, 2.276)` = `114.2 mm`, `BT_ArtComposite2026` at `(-1.191, 32.15, 2.316)` = `58.9 mm`, `BT_ArtCrest` at `(7.669, 4.85, 2.556)` = `43.3 mm`, Powder vanity sconce at `(-3.114, 36.22, 2.149)` = `41.7 mm`, `BT_ArtComposite2026` at `(4.02, 0.39, 2.316)` = `31.2 mm`, oak panels/consoles at `(7.633, 9.81, 1.027)` & `(7.11, 0.446, 1.009)` = `28.0 mm`, attic gable lamp at `(-6.808, 20.559, 12.14)` = `22.0 mm`, `BT_ArtComposite` at `(7.69, 9.75, 2.332)` = `19.1 mm`); (b) 1F Library banker's lamps use flat rectangular green-brick shades.
- **Required Fix:** (a) Snap/project all wall-mounted frames, sconces, panels, and the attic lamp flush onto their exact wall/ceiling surface (`<= 5 mm` gap); (b) upgrade Library banker's lamp shades to tapered/curved beveled emerald glass shades with brass arms.
