# Independent Second-Pass Visual Review — R226 The Caretaker's Cottage (`massing_the_caretaker_s_cottage_6b24af9`) — `review_r01`

- **Reviewer:** `verifier-3` (Independent Visual Reviewer #3, Gemini)
- **Target Asset:** `modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend` (`9,000,640` bytes)
- **Verified SHA-256:** `d5e7c1edcd3defa8806f98c06d7642180580c3ef832cebb35fcdf35649e7ad44`
- **Blender Version:** `5.3.1` (fresh-open independent forensic audit + 7 independent Cycles Metal GPU probes)
- **Exterior Score:** **7.5 / 10.0**
- **Interior Score:** **6.9 / 10.0**
- **Overall Score:** **7.2 / 10.0**
- **Decision:** **NOT ACCEPTED (`accepted: false`)** — Faithful 1903 cottage massing and 2024 Local History Center program grounded in `S01`–`S16`, but **7 concrete actionable findings (`R01-F01`–`R01-F07`)** — led by exposed fieldstone inside the NW canted bay window, two full-width see-through horizontal slits slicing straight through the 3-panel ADA restroom door, `100`/`138` strict SAT overlaps (incl. a `7,290 cm²` floor/fieldstone overlap), invisible acrylic vitrines & 3-cube placeholder SAMARA models, NE gable soffit void & SW roof step, cartoony oversized Voronoi fieldstone with a horizontal UV seam, and 90°-rotated millwork wood grain — require `revision_r02`.

---

## 1. Independent Blender 5.3.1 Forensic Audit Summary

| Gate / Metric | Verified Result | Status |
|---|---|---|
| Asset SHA-256 | `d5e7c1edcd3defa8806f98c06d7642180580c3ef832cebb35fcdf35649e7ad44` | PASS |
| Scene / Collection / Root Contract | `Building_massing_the_caretaker_s_cottage_6b24af9`, sole `Asset_massing_the_caretaker_s_cottage_6b24af9`, identity `AssetRoot` at `(0,0,0)` in campus world space (`min_z = 0.0000 m`) | PASS |
| Objects / Geometry | `18` objects (`8` meshes, `9` ray-invisible `AREA` lights, `1` root), `13,662` verts, `15,532` polys (`30,770` tris) | PASS |
| Strays / Cameras / Fonts / Curves / Ext Libs / Visible Lights | `0` across every category | PASS |
| Packed Portable Textures | `20/20` packed RGBA (`//textures/COTT_*.png`), `0` unpacked, `0` bad `packed_files` paths | PASS |
| Materials & Shaders | `53` multi-node PBR, `0` flat 2-node, `0` Object-coord `TexBrick`, `0` `TEX_WAVE` wood | PASS |
| Non-Manifold / Smooth `>65°` / Inverted / Floating / Sky Leaks | `0` non-manifold, `0` smooth `>65°`, `0/857` inverted, `0/857` BFS floating (`18 mm` & `25 mm`), `0` sky leaks, `0` mirrored UVs | PASS |
| **Strict 2D-Clipped SAT Overlaps (`4 mm` / `6 mm`)** | **`4 mm: 100 diff-mat / 0 cross-obj / 59 same-obj` · `6 mm: 138 diff-mat / 0 cross-obj / 73 same-obj`** | **FAIL (`R01-F02`)** |

---

## 2. Actionable Findings Required for `revision_r02`

### `R01-F01` [CRITICAL — Interior Enclosure]: Exposed Raw Fieldstone in NW Bay Window + Two See-Through Horizontal Slits Through ADA Restroom Door + Wall/Ceiling Seams
- **Evidence:** `int_01`, `int_04`, `int_06`, `r01_probe_int_01_main_bay_gallery.png`, `r01_probe_int_02_samara_wall_vitrines.png`, `r01_probe_int_03_south_reading_desk_archive.png`, `r01_probe_int_04_ada_restroom_closeup.png`.
- **Defects:**
  1. Both left and right interior angled jambs of the NW canted bay window expose raw exterior fieldstone cobbles and wide black gaps between the dark sash and blonde-ash casing (`S11` shows tight continuous blonde-ash wood jambs/mullions).
  2. TWO full-width bright see-through horizontal gaps slice straight across the entire 3-panel blonde-ash ADA Restroom door leaf above and below the middle lock rail (`r01_probe_int_04`, `int_06`, `r01_probe_int_02`).
  3. Full-height dark vertical seam runs down the South Reading Room wall behind the slant-top desk (`int_04`, `r01_probe_int_03`) and a hairline crack runs along the East ceiling edge (`r01_probe_int_02`).
- **Required Fix:** Wrap all 3 canted bay jambs, mullions, head soffit, and sill tightly in blonde-ash trim/drywall (`0` raw stone indoors); close all rails/stiles/panels of the 3-panel restroom door into a solid gap-free door leaf; weld both wall/ceiling seams.

### `R01-F02` [CRITICAL — Forensic SAT]: `100` Diff-Mat + `59` Same-Obj Strict SAT Overlaps at `4 mm` (`138` + `73` at `6 mm`)
- **Evidence:** `inspection_report.json` (missed by builder `audit_report.json`):
  - **`3` at `3.01 mm`, `7,290.1 cm²` (`0.73 m²`!):** `COTT_Fieldstone_Rubble` vs `COTT_Blonde_Ash_Floor` (`[391.58, 1475.77, 0.39]`)
  - **`59` (`71` at `6 mm`) at `2.21 mm`:** `COTT_Dark_Walnut_Wood` folding chair crossed legs (`[396.07, 1466.10, 1.12]`)
  - **`87` (`124` at `6 mm`) at `1.00–4.83 mm`:** `COTT_Brushed_Chrome` standoff studs overlapping `Dark_Walnut_Wood` / `SAMARA_Photo` / `SAMARA_Plan` / `Museum_WarmPlaster` / `Last_Scrap`
  - **`4` at `0.20 mm`:** `COTT_Fieldstone_Rubble` vs `COTT_Ceiling_FlatWhite` (`[392.42, 1467.77, 3.06]`)
  - **`4` (`5` at `6 mm`) at `1.18 mm`:** `COTT_Terracotta_RidgeCap` vs `COTT_Terracotta_RoofTile` (`[389.31, 1472.42, 4.01]`)
  - **`2` at `0.10 mm`:** `COTT_Fieldstone_Rubble` vs `COTT_Bedford_Limestone` (`[397.21, 1474.44, 1.34]`)
- **Required Fix:** Clear ALL overlaps (`>= 7 mm` separation or butt-joint geometry) to literal **`0 / 0 / 0` at both `4 mm` & `6 mm`**.

### `R01-F03` [HIGH — Exterior Roof, Bay & Porch Fidelity vs `S06`/`S08`]
- **Evidence:** `ext_01`, `ext_03`, `ext_05`, `r01_probe_ext_01`, `r01_probe_ext_02`.
- **Required Fixes:** Seal the open dark triangular soffit void under the NE stone gable fascia beam (and eliminate the bright beadboard slit between two stacked dark beams in `ext_03`); integrate the SW Salisbury porch roof slope smoothly with the continuous NW front slope (zero protruding mid-slope ridge step); remove the protruding dark sheet-metal hat box above the NW canted bay so it tucks cleanly under the eave soffit (`S06`); tilt the NE porch black dedication plaque back `~35°–40°` on its pedestal lectern post matching `S08`.

### `R01-F04` [HIGH — Exterior Fieldstone Texture & Gumdrop Shrubs]
- **Evidence:** `ext_01`, `ext_04`, `r01_probe_ext_01`, `r01_probe_ext_02`.
- **Required Fixes:** Replace oversized `40–50 cm` cartoony Voronoi cobbles (and visible horizontal UV seam line across the porch knee wall in `r01_probe_ext_02`) with authentic smaller `12–25 cm` natural glacial fieldstones in warm sandy-buff beaded mortar (`S06`/`S08`); replace all 7 smooth dimpled apple/gumdrop shrubs with multi-clustered organic leafy evergreen boxwoods (14–22 varied lobes, 2–3 natural green shades w/ leaf bump) in textured mulch beds.

### `R01-F05` [HIGH — Interior SAMARA & Heritage Exhibits (`S11`/`S13`/`S14`)]
- **Evidence:** `int_01`, `int_02`, `int_03`, `int_05`, `r01_probe_int_01`, `r01_probe_int_02`.
- **Required Fixes:**
  1. Make all 3 museum acrylic vitrine hoods visibly read as crystal-clear glass/acrylic display cases (thin beveled acrylic corner edges + subtle Fresnel glass highlight + `"Please Do Not Touch"` tent card per `S14`).
  2. Replace 3-brick chair & 3-slab house placeholder SAMARA models with an articulated miniature Wright mahogany dining chair + textured green hassock and detailed Usonian house scale model; replace 2-cylinder trophy in West Heritage Gallery with sculpted trophy/memorabilia + varsity display case (`S13`).
  3. Replace the 2-image checkerboard across the 8 SAMARA plaques (`int_02`) with 4–8 distinct SAMARA/Wright panels; replace the reused SAMARA plaque in West Heritage Gallery (`int_03`) with genuine West Side Red Devils / West Lafayette Sports Heritage panels; differentiate `"RACE AND HOUSING"` & `"LOCAL ARCHIVES"` panels in `int_01`; place an open 3-ring archival binder with metallic rings & printed pages on the central walnut lectern; upgrade the `1903 Grand View Cemetery Map` (`int_05`) with real road/lot cartography.

### `R01-F06` [MEDIUM — Interior Millwork Grain Orientation & Prop Craftsmanship]
- **Evidence:** `int_01`–`int_06`, `r01_probe_int_01`, `r01_probe_int_04`.
- **Required Fixes:** Rotate UVs `90°` on ALL horizontal baseboards, window header casings, window stools, and horizontal door rails so blonde ash grain runs longitudinally along each board; replace the 2-cylinder bay-sill plant with a multi-leaf organic potted plant; articulate the red metal caretaker's toolbox (`S15`) with beveled hip-roof lid, latch clasp & handle; bevel the sharp 90° edges of the geometric mid-century armchair (`int_03`).

### `R01-F07` [MEDIUM — Cutaway Chimney & ADA Restroom Polish]
- **Evidence:** `int_07_full_1f_cutaway_plan.png`, `r01_probe_int_04_ada_restroom_closeup.png`.
- **Required Fixes:** Keep chimney mass cleanly above the `Z = 3.25 m` ceiling plane so no circular flue projects into the Main Gallery cutaway plan; smooth the stepped cylindrical drum base of the ADA toilet bowl and align the subway-tile grout line behind the toilet.
