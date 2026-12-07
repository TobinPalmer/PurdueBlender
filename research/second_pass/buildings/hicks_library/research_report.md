STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/hicks_library/research_report.md: initial ranked evidence-gap audit upon joining running building at r01 (score 7.15/10, exterior-only mode)

Verified:
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building hicks_library --status` -> clean research write set on branch `second-pass-rossen-next30` (only modeler's `status.json` modified)
- Read `research/second_pass/buildings/hicks_library/` (`README.md`, `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`, `sources/source_register.json`), `audit/hicks_library/second_pass/` (`reference_index.json`, `status.json`, `HANDOFF.md`, `change_log.md`, `TODO_handoff.md`), and `audit/hicks_library/second_pass/review_r01/` (`result.json`, `review.md`, `viewpoint_coverage.json`, `window_counts.json`).

Unverified:
- Reviewer-cached photos (`WILCOX15_NE` 1920x1278 original and Purdue e-Archives `EA150_S`, `EA198_SE`, `EA146_S`, `EA151_W`, `EA206_SKETCH`) not yet independently inspected, measured, downscaled into `audit/hicks_library/second_pass/sources/`, or added to `reference_index.json` (Gap G1/G2/G3 below).
- Post-1982 S and W facade views, frontal N facade views, S recess door/bay layout, and post-August-2026 berm metal-covering status not yet searched beyond prior modeler/reviewer attempts (Gaps G4–G6).

Skipped (out of scope):
- Underground/interior room layout, B1 basement, and Stewart Center below-grade connector (`README.md` lines 43–44, 82; `AGENT_BRIEF.md` 1.6 exterior-only mode).
- Blender asset hygiene finding `F13` (`review_r01/result.json` lines 557–562: parenting 311 furnishings to `AssetRoot`, stale cameras `Cam_HIKS_01..07`) — owned by the modeler.

Concerns:
- `PHYS23_NE` in the dossier (`README.md` line 24, `reference_index.json` line 15, `discrepancy_checklist.md` `D12`) was treated as a ~2023 photo at 616x409 px; `review_r01` identified the 1920x1278 source file with EXIF date `2015-06-04` (`WILCOX15_NE`), which changes `D12` chronology, `D4` recess depth, `D10` east door position, `D6` slot sill, and `README.md` line 134 dark-coping assumption.
- With only 1982 S/W photos and a grazing N view, `review_r01` withholds 0.15 points (ceiling 9.85/10, still above 9.5 acceptance) unless modern S/W and frontal N photos are found.

---

## Ranked Evidence Gap List (Joining Audit at `r01`, Exterior Score 7.15 / 10)

Ranked highest visual and score impact first. Covers all `review_r01` findings (`F1`–`F12`), all items marked estimated, low-confidence, or unknown in `README.md` (sections 7, 9.3, 9.4) and `coverage_matrix.md` (lines 24–30), and all open items in `discrepancy_checklist.md` (`D1, D3, D4, D5, D6, D9, D10, D12, D16, D17`).

### G1. Unregistered primary photo sources for S, W, E, and NE (`WILCOX15_NE` 1920 px + Purdue e-Archives 1982 set)
- **Face / feature:** South face (SW & SE berm-crest slot windows), West face (SW slot window, 4-bay glazing on ~0.65 m sill, S-end door), East face (S-end main entrance door pair & bay division), NE corner, `reference_index.json`, `sources/`, `coverage_matrix.md`, `viewpoint_log.json`.
- **Missing or doubtful:** The dossier (`README.md` line 138, `coverage_matrix.md` line 26) had zero S or W photos and used a 616x409 republication of the NE photo. Reviewer `review_r01` located the 1920x1278 original (`WILCOX15_NE`, EXIF `2015-06-04`, Rebecca Wilcox / Purdue Operations) and Purdue e-Archives `pulibraries` items `150` (frontal S), `198` (SSE oblique), `146` (S from State St), `151` (near-frontal W), and `206` (1980 Scholer sketch). These must be independently verified, saved as credited <=1600–2048 px JPEGs in `audit/hicks_library/second_pass/sources/`, indexed in `reference_index.json`, and translated into exact per-face opening schedules in `README.md`.
- **Where flagged:** `review_r01/result.json` (`F12`, `F1`, `F2`, `F3`, `F6`; failed gate `no_unresolved_material_discrepancy` lines 586–589), `review_r01/review.md` lines 24–30 & 105–116, `README.md` lines 75–77 & 138, `coverage_matrix.md` lines 26–28, `discrepancy_checklist.md` `D10` (open).
- **Likely score / gate impact:** Clears failed gate `no_unresolved_material_discrepancy` and supports **~1.80 points** directly on openings/signature/consistency (`F1` -0.50, `F2` -0.25, `F3` -0.30, `F6` -0.15, slot motif -0.35, consistency -0.25) plus `F12` dossier compliance.

### G2. Per-face recess depth, soffit/head section, slot sill/head datum, soldier courses, and control joints
- **Face / feature:** All four glazed recesses (setback depth, soffit height, lintel/fascia), East/South/West slot windows (sill & head `z`, horizontal extents), and brick walls (soldier-course lintels, vertical control joints).
- **Missing or doubtful:**
  - Recess depth (`D4`): modeled uniformly at 1.6 m, but 1920 px `WILCOX15_NE` S-jamb return projection indicates **~0.8 m +- 0.2 m** on E while `LIDAR18` gives **>= 1.12 m** on N (`F4`); S and W depths need checking on `EA150_S`, `EA198_SE`, `EA151_W`. Also couples directly to the projected E door y-coordinates (`y ≈ -1.15..0.05` at 0.8 m vs `-1.8..-0.6` at 1.1 m, `F3`).
  - Soffit/storefront head height (`D3`): estimated at 2.40 m / 2.34 m (`README.md` line 129).
  - Slot window sills & extents (`D6`, `F5`, `F1`, `F2`): E slot sill modeled at `z = 1.88` (0.76 m tall) vs photo `z ≈ 2.05–2.10` (~0.50–0.55 m tall); S and W slot x/y bounds need independent photogrammetric check against the 26.21 x 13.90 m box.
  - Brick detailing (`F10`): soldier-course heads above recesses/slots (`EA198_SE`) and vertical control-joint positions (`WILCOX15_NE`, `EA198_SE`) are unmeasured in the dossier.
- **Where flagged:** `review_r01/result.json` (`F4` -0.15, `F5` -0.10, `F10` -0.15; uncertainties lines 568–569), `README.md` lines 78, 129–131, `discrepancy_checklist.md` `D3`, `D4`, `D6` (all open).
- **Likely score / gate impact:** **0.40 points** directly (`F4` 0.15 + `F5` 0.10 + `F10` 0.15) and required for accurate placement of `F1`, `F2`, `F3` (1.05 points).

### G3. Wall brick, berm paver, and parapet coping material/colour and edge-profile calibration
- **Face / feature:** Box brick walls, four sloped paver berms, and parapet coping (`z = 4.75–4.80 m`).
- **Missing or doubtful:**
  - Wall brick (`F8`): dossier `README.md` line 133 says "dark red-brown"; 1920 px `WILCOX15_NE` shows darker purple-brown brick with dark headers and higher unit-to-unit luminance variation (E-wall median RGB `78,66,64`, CV `0.36` vs render `92,75,68`, CV `0.28`).
  - Berm pavers (`F9`): dossier says "light salmon" with light joints (`discrepancy_checklist.md` `D11`); 1920 px `WILCOX15_NE` shows variegated buff to orange-brown pavers with **dark, recessed** joints.
  - Coping (`F11`): dossier `README.md` line 134 estimates a "thin dark metal cap"; `WILCOX15_NE` (thin light grey line), `EA150_S` (light coping), and `ESRI_Z20_Z21` (white membrane to thin edge) contradict the thick dark charcoal band in `r01`.
- **Where flagged:** `review_r01/result.json` (`F8` -0.15, `F9` -0.15, `F11` -0.05 materials + -0.05 signature), `README.md` lines 84, 133–135.
- **Likely score / gate impact:** **0.40 points** (`0.15 + 0.15 + 0.05 + 0.05`).

### G4. Post-1982 / modern South and West face photos and South recess door/bay schedule
- **Face / feature:** South face (central recess door pair & bay division; modern survival of SW/SE slots) and West face (modern survival of 4 bays on ~0.65 m sill and SW slot; dead `LIB17_WEST` link).
- **Missing or doubtful:** S and W faces rely solely on 1982 photos; S recess interior glazing/doors are hidden by trees/glare in `EA150_S`/`EA198_SE`/`EA146_S` (`D10`); `LIB17_WEST` (`blogs.lib.purdue.edu/news/2017/10/13/hicks-hours/`, `IMG_2087.jpg`) returned HTTP 502, and `collections.lib.purdue.edu` timed out. Need modern S and W photos (Wikimedia, Flickr, Purdue Libraries/News/Archives/Wayback/campus pages, architect GMB 2013 renovation portfolio).
- **Where flagged:** `review_r01/result.json` (Windows/openings -0.10 withheld line 105; uncertainties lines 565–566; `viewpoint_coverage.json` lines 84, 86), `README.md` lines 23, 37, 40–41, 138, `coverage_matrix.md` lines 26, 28, `discrepancy_checklist.md` `D10` (open).
- **Likely score / gate impact:** **~0.05–0.10 points** directly withheld + removes post-1982 survival uncertainty on `F1, F2, F6`.

### G5. Direct frontal / NW view of the North face and 17.2 m North recess
- **Face / feature:** North face and North recess (`x = -8.57..8.50`): pier widths and depths (`D5`), bay counts per group (`F7`), N door pair position (`D10`), and NW berm upper wall.
- **Missing or doubtful:** `WILCOX15_NE` views the N face at a steep grazing angle; W half is foreshortened, pier side depths appear deeper than the 0.55 m square piers in `r01`, exact bay module (~1.5 m estimate, `coverage_matrix.md` line 29) produces 0.28–0.29 m slivers in `r01`, and NW upper wall is unseen. Need a frontal N or NW plaza photo (between Stewart Center and Hicks / Centennial Mall walk).
- **Where flagged:** `review_r01/result.json` (`F7` -0.10; coverage withheld -0.10 Windows/openings & -0.05 Consistency; lines 92–114, 264–273, 567), `README.md` lines 39, 132, 138, `coverage_matrix.md` lines 10–11, 28–29, `discrepancy_checklist.md` `D5`, `D10` (open).
- **Likely score / gate impact:** **0.10 points** (`F7` pier depth/bay regularity) + **~0.05–0.10 points** withheld for N grazing coverage (needed to push ceiling from 9.85 toward 10.0).

### G6. Post-Summer-2026 berm masonry repair / metal-covering status
- **Face / feature:** All four sloped corner berms (`BOT_CHE_2025`).
- **Missing or doubtful:** Purdue BOT (Aug 2025) and Indiana CHE (Sep 2025) scheduled May–Aug/Sep 2026 masonry repairs with metal coverings on the four sloped walls. No late-2026 photo, Purdue Capital Asset Management / Physical Facilities update, bid document, or Exponent/campus news photo has confirmed whether metal coverings were installed or deferred.
- **Where flagged:** `review_r01/result.json` (uncertainty line 571), `README.md` lines 5, 14, 53, 65, 81, 138, `coverage_matrix.md` line 30, `discrepancy_checklist.md` `D9` (open).
- **Likely score / gate impact:** **0.00 points** currently deducted (uncertainty note), but could materially alter berm material if dated post-Aug-2026 evidence exists.

### G7. Berm-to-wall crest height (`D17`) and South-notch west cheek anomaly (`D1`)
- **Face / feature:** Berm contact line on box walls (`D17`) and South-notch west cheek at `x = -3.595` (`D1`).
- **Missing or doubtful:** `D17` has LiDAR 1.47–1.69 m vs `PHYS23` camera fit 1.76 m vs `EA150_S` ~2.0 m (directly below the ~2.05 m slot sills). `D1` has LiDAR 1.1–1.6 m returns 0.8–1.2 m east of the GIS cheek at `x = -3.595` (possible shrub/planter/bench vs berm cheek). Both can be checked directly against `WILCOX15_NE`, `EA150_S`, `EA198_SE`, and `EA151_W`.
- **Where flagged:** `discrepancy_checklist.md` `D1` (open), `D17` (open), `review_r01/result.json` line 570.
- **Likely score / gate impact:** **0.00–0.10 points** (couples to slot sill visual clearance above berm crests in `F1, F2, F5`).

### G8. Immediate site walk, lawn geometry, and State St sunken court boundary (`D2`, `D12`, `D16`)
- **Face / feature:** East walk (`D12`), four corner D-shaped lawns, South walk oval planting island (`D16`), and 1982 State St sunken court/stair drum relative to the `y = -14.76` south asset boundary (`D2`).
- **Missing or doubtful:** `D12` noted lawn in `PHYS23_NE` vs paved east walk (`y = -2.5..4.9`) in `ESRI_Z20_Z21` (`2023-02-11`); dating `WILCOX15_NE` to `2015-06-04` resolves the direction of change (paved between 2015 and 2023), to be confirmed via IndianaMap orthophotos. `D16` leaves the four D-lawn outer arcs and south walk oval island simplified/omitted. In addition, `EA150_S`/`EA146_S` (1982) show a sunken court with brick walls and a round stair drum along State St south of the pavilion (`y = -7.55`); `ESRI_Z20_Z21` and `LIDAR18` must verify whether it still exists and whether any element lies north of `y = -14.76`.
- **Where flagged:** `discrepancy_checklist.md` `D2`, `D12` (open), `D16` (open), `change_log.md` line 32, modeler `RESEARCH REQUEST 8`.
- **Likely score / gate impact:** **0.00–0.05 points** (site/plan consistency and south-boundary verification).
