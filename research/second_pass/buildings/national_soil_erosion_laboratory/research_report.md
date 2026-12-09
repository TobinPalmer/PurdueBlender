# Second-Pass Research Report — National Soil Erosion Research Laboratory (`national_soil_erosion_laboratory`)

**STATUS:** DONE  
**Building:** `national_soil_erosion_laboratory` (`SOIL` / USDA-ARS `NSERL`, Facility #`1196`, Rank `148`, Owner: `Rossen`, Mode: `exterior_only`)  
**Baseline Asset:** [national_soil_erosion_laboratory.blend](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/modular/buildings/national_soil_erosion_laboratory.blend) (`SHA-256 a6d3b84af0c5c3efd0ddab6d20f223eca7723a7f3736c5330021d3b2956f6a02`, `336,159` B LFS, Blender `5.2.3 LTS`, `560` objects)

---

## Changed
- [README.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/national_soil_erosion_laboratory/README.md) — Created construction-ready second-pass exterior dossier covering 1980–2026 chronology (`1-story ~35,000 GSF federal redesign`), 10-vertex `FID 242`/`557` footprint (`2,453.31 m²`), 3-mass QL2 LiDAR elevation schedule (`M1` `+7.30/+7.65 m`, `M2` `+5.35/+5.71 m`, `M3` Drop Tower `+11.76/+12.02 m`), L-shaped step seam (`V05–S1–S2–S3`), per-face opening schedule (`0` exterior wall windows), calibrated East Entrance (`E-D1`) & 4-line brushed-aluminum signage, 12-row rooftop mechanical schedule, multi-view material hex/roughness map, and gap register (`G-01`–`G-04`).
- [coverage_matrix.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/national_soil_erosion_laboratory/coverage_matrix.md) — Created wall-by-wall (`V01`–`V10`), roof-step (`V05–S1–S2–S3`), Drop Tower (`M3`), and roof-deck coverage matrix with source citations, resolution/lighting notes, confidence tags (`OBS`/`MEAS`/`INF`/`EST`), and gap cross-references.
- [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/national_soil_erosion_laboratory/viewpoint_log.json) — Logged 12 distinct exterior viewpoints (`VP01`–`VP12`) spanning close-up East entrance photogrammetry (`7.5 m`), official USDA E/ESE wide view (`22.5 m`), N/NW/W/SW street-level captures (`2019–2026`), 2005–2023 3-inch/6-inch orthophotos, Esri Z20 mosaic, 2018 3DEP QL2 LiDAR, and Discovery Park aerials.
- [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/national_soil_erosion_laboratory/discrepancy_checklist.md) — Documented all gate/harness blockers (`missing AssetRoot`, `Z_min = -0.160 m` dropping `SP_Ground`, `3.70 m` south apron overhang) and ranked architectural discrepancies `D-01` through `D-06` against baseline R3–R5 renders.
- [research_report.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/national_soil_erosion_laboratory/research_report.md) — Recorded this `think-like-claude` verification and handoff log.
- [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/national_soil_erosion_laboratory/second_pass/reference_index.json) — Indexed 11 saved visual source plates (`S01`–`S11`, with SHA-256, dimensions, byte sizes, provenance URLs, dates, rights, and key measurements) plus 5 non-image GIS/archival primary datasets (`D01`–`D05`).
- `audit/national_soil_erosion_laboratory/second_pass/sources/s01_*.jpg` .. `s11_*.jpg` — Saved 11 downscaled JPEGs (`<= 1600 px` long edge, `123 KB`–`782 KB` each, `4.37 MB` total) covering all public ground, street, ortho, LiDAR, archival, and baseline comparison plates.

---

## Verified
- **Write-Set & Clean-Tree Rules:** Ran `python audit/second_pass_rossen_next30/tools/git_sync.py --building national_soil_erosion_laboratory --show-paths` and verified all 17 created files reside strictly inside `research/second_pass/buildings/national_soil_erosion_laboratory/` and `audit/national_soil_erosion_laboratory/second_pass/`.
- **Footprint & Live GIS Agreement (`D01`):** Queried live Purdue ArcGIS `BuildingShapesZip4` (`FID 557`, `BLDG_ABBR="SOIL"`, `BUILDING="1196"`, `BUILT=1981-01-01`) against repo `FID 242`: all 10 vertices match to `0.006 mm` (`64.868 × 51.121 m`, `2,453.312 m²`, `-1.99°` rotation).
- **2018 Indiana 3DEP QL2 LiDAR Elevations (`S09`):** Downloaded `in2018_29951880_12.copc.laz` (`EPSG:2968` / `NAVD88 ftUS`) and segmented `68,158` local points (`G_REF = 188.30 m` NAVD88):
  - `M2` East/Central flat TPO deck (`n = 3,064`): median **`+5.35 m`** (`p10 = +5.32, p90 = +5.39 m`), coping **`+5.68 m`**;
  - `M1` West High-Bay flat TPO deck (`n = 2,047`): median **`+7.30 m`** (`p10 = +7.21, p90 = +7.38 m`), coping **`+7.65 m`**;
  - `M3` Square Brick Drop Tower (`n = 51` at `X=[-14.00,-9.70], Y=[-1.55,+2.85] m`): deck **`+11.76 m`**, coping **`+12.02 m`**.
- **Photogrammetric Brick-Course Scale Cross-Check (`S01`, `S02`):** Measured vertical brick autocorrelation on `2048×1367` East Entrance photo (`11.20 px/course` at `59.5 mm/course` = **`188.24 px/m`**): yielded `E-D1` alcove `2.70 m W × 2.26 m H`, brick top `+5.59 m`, and dark-bronze coping top **`+5.74 m`** — agreeing with QL2 LiDAR (`+5.68 m`) within **`0.06 m`**!
- **Smoking-Gun Typology & Orientation Proof (`S01`, `S03`, `S04`, `S06`, `S10`):**
  - Purdue BOT minutes (`1980-01-17`, `bot:4315`, `S10`) prove the 2-story `51,000 GSF` design was rejected and rebuilt as a **1-story ~35,000 GSF facility**.
  - USDA `lab2.jpg` (`S03`), `S01`, and `S05` prove the `275 SOUTH RUSSELL STREET` Main Entrance & 4-line signage sit on the **East Pavilion (`V08->V09`)**, NOT the South parking-lot wall (`D-01`).
  - `S01`+`S03` (East), `S06` (`2023` sunlit S-slant 3-in ortho across full `52.73 m` South wall), and `S04` (`2026` leaf-off N/W street views) confirm **zero exterior wall windows** on all 10 perimeter edges (`D-02`).
- **Automated Integrity Audit:** Ran `verify_deliverables.py` confirming `json.load` validity on `reference_index.json` and `viewpoint_log.json`, 100% file existence, exact byte-count & SHA-256 matches on all `S01`–`S11` JPEGs, image dimensions `<= 1600 px` and `< 0.79 MB` each, and zero forbidden strings.

---

## Unverified
- **`G-01` — West High-Bay Lower Wall (`V02->V03` below `Z = +2.5 m`, esp. `Y = +9.8..+24.8 m`):** Occluded from the west service drive by the fenced 8-fan NW Chiller Yard (`X = -47..-31 m`), 7 arborvitaes, and SW sunken dock retaining walls. Upper brick wall is verified windowless in `S04`, and `S05` 3-in ortho locks the 3 southern door aprons (`W-D1` `Y≈-21.6 m`, `W-D2` `Y≈-13.2 m`, `W-D3` `Y≈-7.2 m`), leaving only exact door-leaf trim/utility pipe stubs estimated (`EST`).
- **`G-02` — North Re-Entrant Entry (`N-D1` at `V05`) & `V05->V06` Ground Base:** Screened from Harrison Street (`84 m` away) by evergreen pines and cast in north self-shadow in sunny orthos; `S05` confirms the concrete sidewalk terminates in the `V05` corner (`N-D1`), while exact mullion split is bounded (`INF/EST`) from `E-D1`.
- **`G-03` — South Service Exit (`S-D1` at `X = -5.20 m` on `V01->V02`) Hardware Detail:** `S06` proves the `52.73 m` South wall has zero windows and resolves the `S-D1` door shadow at the `S05` sidewalk T-spur, but `7.6 cm/px` aerial GSD cannot resolve close-up lockset/louver hardware (`EST`).

---

## Skipped (out of scope)
- **`interior_layout.md` (`G-04`):** Intentionally omitted per `SESSION_2026-12-08.md` §C because `national_soil_erosion_laboratory` is `mode: exterior_only` (and has zero exterior wall windows).
- **Blender Asset / Builder Inspection & Edits:** Per brief §6 and addendum §C, did not start Blender, did not pull LFS `.blend` binary, and touched zero files under `modular/` or `tools/`.

---

## Concerns
1. **Missing `AssetRoot` & Negative `Z_min = -0.160 m` in Baseline Asset:** The builder MUST add `AssetRoot` at `(0,0,0)` inside `Asset_national_soil_erosion_laboratory` (`collection` gate) and clamp all base/apron geometry to `Z >= 0.000 m` so `sp_render.py` places `SP_Ground` flush at `Z = 0.00 m` rather than `-0.16 m`.
2. **Trim South Apron Back Inside `FID 242` (`no_footprint_regression`):** Baseline's south concrete receiving apron reaches `Y = -29.26 m` (`3.70 m` south of `V01`); trim it inside `FID 242` (`Y >= -25.561 m`) and keep the out-of-ring NW Chiller Yard, SW dock ramp walls, and East circular planter out of the building mesh (`README.md` §1.2).
3. **Preserve Existing R4/R5 Interior Flume Objects Cleanly Inside Corrected Shell:** Retain the ~`180` interior hydraulic flume/simulator objects under `AssetRoot` (`clamped to Z >= 0.00 m` and below the `+7.30 m` `M1` / `+5.35 m` `M2` roof decks across the corrected `V05–S1–S2–S3` step) so prior interior work is preserved without poking through the rebuilt windowless exterior shell.
