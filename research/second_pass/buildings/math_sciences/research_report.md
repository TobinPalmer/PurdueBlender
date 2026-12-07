STATUS: IN_PROGRESS

Changed:
- research/second_pass/buildings/math_sciences/research_report.md: initial ranked evidence gap list upon joining math_sciences in split research mode (brief 1.7 / 1.8)

Verified:
- Read dossier (`research/second_pass/buildings/math_sciences/README.md`, `source_register.json`), second-pass modeler research and state (`audit/math_sciences/second_pass/{reference_index.json,coverage_matrix.md,opening_schedule.md,discrepancy_checklist.md,viewpoint_log.json,status.json,HANDOFF.md,change_log.md,research/evidence_notes.md}`), in-progress primary review notes (`audit/math_sciences/second_pass/review_r01/{viewpoint_coverage.json,partial_notes.md,evaluator.py}`), prior-work audits (`audit/batch3_math/{source_review_round12.md,math_photo_inventory_r12.json,math_source_inventory_r11.json,independent_review_round12.md}`, `audit/next_math/REVIEW.md`), and modeler RESEARCH REQUESTs 1–6.

Unverified:
- Gaps 1–7 below (pending targeted archival, Purdue/department, Flickr individual-page, IndianaMap leaf-off orthophoto, and local prior-work PDF/image inspection).

Skipped (out of scope):
- Interior layout and room research (exterior-only mode, brief 1.6; only exterior-visible glazing/showcase features are in scope).
- Asset/builder inspection in Blender and modeler-owned markdown files in `audit/math_sciences/second_pass/` outside `sources/` and `reference_index.json` (brief 1.7 write sets).

Concerns:
- `audit/math_sciences/second_pass/{coverage_matrix.md,opening_schedule.md,discrepancy_checklist.md,viewpoint_log.json}` were created by the modeler inside `audit/math_sciences/second_pass/` before the split; per modeler handover note and brief 1.7 write sets, research updates will be written inside `research/second_pass/buildings/math_sciences/` plus `audit/math_sciences/second_pass/sources/` and `audit/math_sciences/second_pass/reference_index.json`.

---

# Math Sciences (`math_sciences`) — Ranked Exterior Evidence Gap List

Joined at revision `r01` (`604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77`, primary review `review_r01` in progress). Existing GIS (`FID 227`), 2018 QL2 LiDAR (`in2018_29951885_12`), Esri z20 aerial mosaic, `HIST823`, `HIST824`, and `STATS` research counts as done and is preserved.

## Ranked Gaps (highest visual / score impact first)

### Gap 1 (Modeler Request 1) — North elevations: tower north face, glazed neck link, low brick north wing, and NW glazed vestibule
- **Face / feature:** Central block north face (`y = 14.75`, F02–F10), side-zone north end faces (`y = 13.35`, F02–F09), glazed neck (`y = 14.75..18.08`), low brick north wing (`y = 18.1..33.8`, `z = 0..5.92`, brick + white/dark spandrel bands), and NW glazed vestibule (`x = -10.75..-5.55`, `y = 9.0..11.9`, `z = 2.90..3.70`).
- **Missing or doubtful:** Zero ground-level or oblique photographs cover the north side. Tower north fenestration is mirrored from south as an estimate; north wing wall openings/bands, neck storefront/canopies, and NW vestibule mullion/door arrangement rest on GIS/LiDAR/aerial plan data plus background design intent in `HIST824`.
- **Where flagged:** Modeler `RESEARCH REQUEST 1`; `review_r01/viewpoint_coverage.json` lines 31, 39–41 (`gap_reduces_points: true`); `review_r01/partial_notes.md` line 29; `coverage_matrix.md` lines 13, 21–22, 26; `HANDOFF.md` line 56; `README.md` lines 37, 66–67, 103.
- **Likely effect on score:** High (~0.4–0.8 pt across *Windows and openings*, *Signature architecture*, and *Consistency across views*, plus `reference_coverage` gate exposure).

### Gap 2 (Modeler Request 2) — W/E long-face vertical window strip pane divisions and modern colour material evidence
- **Face / feature:** West (`x = -5.55`) and East (`x = 17.35`) side-zone long faces, 5 paired vertical strips per face (F02–F09, 160 panes/face), plus brick, white precast, and frame colours.
- **Missing or doubtful:** Strip division per floor disagrees between `STATS` (196×258 px modern colour photo showing two panes per floor: spandrel + vision with floor/mid-floor white bars) and `HIST824` (undated design drawing showing one pane per floor). Only `STATS` supplies colour evidence; `FLICKR_4062109632` (2384×3526 px, 2009, all rights reserved) was not re-inspected in the second pass.
- **Where flagged:** Modeler `RESEARCH REQUEST 2`; `review_r01/viewpoint_coverage.json` lines 24, 27, 42 (`gap_reduces_points: true` on materials/colours); `discrepancy_checklist.md` row 3 (`resolved-estimate`) and row 2; `README.md` lines 27, 71, 97–98, 104; `coverage_matrix.md` line 27.
- **Likely effect on score:** High (~0.3–0.6 pt across *Windows and openings* and *Materials and colour*).

### Gap 3 (Modeler Request 3) — 35.5 m side-zone rooftop edge element and central upper-wall louvre band (`z = 33.0–36.4`)
- **Face / feature:** Continuous `z ≈ 35.5 m` rooftop element with cross rungs along both W and E side-zone roofs (`z = 33.0 m`), and the 4×30 dark square louvre grid (`y ≈ -15.3..2.7`, `z = 34.0–35.8`) on the central long walls above the side zones.
- **Missing or doubtful:** The 35.5 m element is absent in `HIST823`/`HIST824` and evidenced only from above in `LIDAR2018` and `AERIAL_Z20` (modelled as a ribbed rail/duct on posts; R12 notes on `FLICKR_4062109632` mention "thin rooftop rail-like elements" not yet checked). The louvre band extent and row/column count come solely from `HIST824` (design illustration) and are unverified as-built on W and E.
- **Where flagged:** Modeler `RESEARCH REQUEST 3`; `review_r01/viewpoint_coverage.json` lines 32, 34 (`gap_reduces_points: true`); `discrepancy_checklist.md` rows 6–7 (`open / human review`); `README.md` lines 94, 99, 103–104; `evidence_notes.md` lines 24–30, 79, 84.
- **Likely effect on score:** Medium-High (~0.25–0.5 pt across *Signature architecture* and *Proportions, massing and roof*).

### Gap 4 (Modeler Requests 4 & 6) — Ground-storey storefronts/columns, east canopy depth & notches, and 2025–26 RCAC east showcase window
- **Face / feature:** West and East ground storeys (`z = 0–4.40`), arcade column spacing, east canopy (`x = 17.35..19.6` in LiDAR vs manifest bound `x ≤ 18.58`), and the 2025–26 east data-center showcase window.
- **Missing or doubtful:** (a) West column count per module conflicts between `HIST824` (~3 per module) and `STATS` (~1 per module), and storefront door locations lack modern ground-level photos. (b) East canopy depth exceeds manifest max `x = 18.58` in LiDAR (`x ≈ 19.6`) and its V-notch profile is mirrored from the west GIS ring without direct east edge verification. (c) `RCAC2024` and `RCAC2026` document a new east-wall ground-floor showcase window whose exterior bay, dimensions, and frame profile are unverified (`audit/batch3_math/board_floorplans.pdf` and BOT drawings not yet checked for plan bay location).
- **Where flagged:** Modeler `RESEARCH REQUEST 4` and `RESEARCH REQUEST 6`; `review_r01/viewpoint_coverage.json` lines 15, 35–36 (`gap_reduces_points: true`); `discrepancy_checklist.md` rows 8, 15 (`open / human review`); `README.md` lines 23, 35, 72, 103–104.
- **Likely effect on score:** Medium-High (~0.25–0.5 pt across *Windows and openings*, *Signature architecture*, and `no_unresolved_material_discrepancy` gate).

### Gap 5 (Modeler Request 5a + Reviewer r01 note) — Single (punched) window counts/positions and SE corner column check in `HIST823`
- **Face / feature:** Single-window columns on W/E long faces (`y = -23.65` and `y = 9.3`, F02–F09) and on S/N side-zone end faces (`y = -27.05` and `y = 13.35`, F02–F09).
- **Missing or doubtful:** Positions (`±0.4 m`) and sizes (`1.05 × 1.75 m`, hopper bar) are photo cross-ratio estimates; north single (`y = 9.3`) relies on `HIST824` on the west and `HIST823` oblique on the east. `review_r01/partial_notes.md` lines 24–26 specifically flags whether `HIST823` shows two single-window columns on the setback east face before the first pair (and 9 rows vs 8 rows) rather than one end-face column plus one long-face column.
- **Where flagged:** Modeler `RESEARCH REQUEST 5`; `review_r01/partial_notes.md` lines 23–26; `discrepancy_checklist.md` row 4 (`resolved-estimate ±0.4 m`); `evidence_notes.md` lines 45, 57–58, 80; `HANDOFF.md` line 57.
- **Likely effect on score:** Medium (~0.2–0.4 pt in *Windows and openings*).

### Gap 6 (Modeler Request 5b) — SW precast block (`MATH 199` West Dock), passage/"land bridge", south projection rooftop units, and coping/penthouse details
- **Face / feature:** SW projection (`x = -18.8..-5.55`, `y = -28.4..-21.5`, `z = 3.70 / 5.20`), `MATH 199 (West Dock)`, campus tour "land bridge" passage, one-storey south projection (`y = -33.96..-28.40`, `z = 4.60 + 0.40` parapet, roof units `z = 6.0–7.4`), strip coping drops/feet (`0.90 m` / `0.60 m`), and main penthouse plant clusters (`z ≈ 39.6`).
- **Missing or doubtful:** SW projection has GIS/LiDAR/aerial plan-height data only and no elevation photo confirming dock doors, louvers, or blank precast walls; passage/bridge boundary is unresolved; south-projection roof unit dimensions, coping drop/foot dimensions, and penthouse plant shapes are estimated from low-res historic photos and `AERIAL_Z20`.
- **Where flagged:** Modeler `RESEARCH REQUEST 5`; `review_r01/viewpoint_coverage.json` lines 37–38 (`gap_reduces_points: true` on SW precast block); `discrepancy_checklist.md` rows 5, 9, 10, 17 (`resolved-estimate`); `README.md` lines 19, 36, 70; `evidence_notes.md` lines 55–56, 68–69, 83.
- **Likely effect on score:** Low-Medium (~0.15–0.3 pt across *Windows and openings*, *Signature architecture*, and *Proportions, massing and roof*).

### Gap 7 — Leaf-off high-resolution IndianaMap / county orthophoto and aerial capture-date verification
- **Face / feature:** Roof features, east and west canopy edges under tree cover, north neck/wing roof joints, and aerial provenance.
- **Missing or doubtful:** `AERIAL_Z20` and `AERIAL_FIRSTPASS` lack verified capture dates and suffer from summer tree canopy occlusion and `~0.21 × height` northward lean. Dated leaf-off IndianaMap / Tippecanoe orthophotos have not yet been fetched to verify east canopy notches/extent, SW dock apron, and roof equipment positions.
- **Where flagged:** `README.md` lines 17, 73; `reference_index.json` lines 36, 47.
- **Likely effect on score:** Low-Medium (~0.1–0.25 pt supporting Gap 3, Gap 4, and Gap 6 measurements and source provenance).
