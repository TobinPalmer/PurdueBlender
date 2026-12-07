# Hicks Undergraduate Library (`hicks_library`): second pass r01, primary review

| Field | Value |
| --- | --- |
| Asset | `modular/buildings/hicks_library.blend` |
| SHA-256 | `c8fefc15785e5308c9db92a72a73533572d97f37cb05df5b62541c0220d2faa8` (checked at the start, before each Blender run and by `evaluator.py`) |
| Commit | `d738235df9907ba7311005d0eb8ecd280524ee3d` (branch `second-pass-rossen-next30`) |
| Review type / mode | primary / exterior-only (AGENT_BRIEF section 1.6) |
| Reviewer | Independent second-pass visual review agent (Antigravity subagent 1206cd2b-db37-4104-b1ff-9618bd8c5a19) |
| Date | 2026-12-07 |
| Result file | `result.json`, written by `evaluator.py` from `evaluator_data.py` (exact fractions, no rounding) |

## Result

- **Exterior score: 7.15 / 10** (exact 143/20). Acceptance threshold: 9.5.
- **Accepted: no.** Failed gate: `no_unresolved_material_discrepancy`. The other six gates pass.
- **Interior presence (unscored): partial.** Interior accepted: n/a (exterior-only mode).
- `valid`: true (the asset SHA was unchanged at evaluation).

## Summary

The r01 massing is good. The 26.2 x 13.9 x 4.8 m brick pavilion, the four hipped brick berms (hip bands, toe band, stone hip-toe caps), the flat white roof and the berm-toe footprint match the GIS ring (within 0.02 m), the 2023 orthophoto and the LiDAR heights. All four recessed glazing bands are present with the right extents. The W door is correctly at the S end of its recess, and the E slot over the SE berm is in the right place.

The openings hold the score down. The modeler's reference set has no image of the S or W faces. The 1982 Purdue e-Archives photos found during this review show three problems:

- Three of the four slot windows are missing: two on the S face and one on the W face.
- The W glazing pattern is wrong.
- The recess depth is wrong (see below).

The 2015 photo (the reviewer found its 1920 px original) shows the E entrance door pair at the S end of its recess. The model puts it 3.4 m N of the jamb. The same photo shows the E recess at about 0.8 m deep against 1.6 m in the model. The brick, pavers and coping are lighter and more uniform than in the references, and the brick detailing (control joints, soldier courses) is missing.

## Score (exterior rubric, AGENT_BRIEF rule 7)

| Criterion | Max | Awarded | Deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 1.50 | S slots x2 missing -0.50; W slot missing -0.25; E door in the wrong bay -0.30; E slot sill too low -0.10; W bays 3 vs 4 and no sill -0.15; N bay division and piers -0.10; coverage withheld (S door not visible, N face grazing) -0.10 |
| Signature architecture | 2.5 | 1.95 | slot-window family mostly missing -0.35; no control joints or soldier-course heads -0.15; heavy coping band -0.05 |
| Proportions, massing and roof | 2.0 | 1.85 | glazing set 1.6 m back vs about 0.8 m (E, 2015 photo) -0.15 |
| Materials and colour | 1.5 | 1.15 | wall brick too light, red and uniform -0.15; berm pavers uniform salmon with light joints -0.15; coping dark -0.05 |
| Consistency across views | 1.0 | 0.70 | S and W faces blank while E carries the slot motif, and W/E glazing patterns differ from the references -0.25; N face seen only grazing -0.05 |
| **Total** | **10.0** | **7.15** | |

`result.json` -> `criteria` gives the full reason, reference evidence and render view for every deduction.

## Window and opening counts (rule 6)

The building has one storey above grade, and every opening is at grade: recessed glazing bands, door pairs and slot windows. The upper wall band (about 2.5-4.7 m) has no openings on any face, in the model and in every reference. The roof has none either.

Model values come from the reviewer's raycast of the review copy (1 cm steps); reference values come from the reviewer's own measurements. Positions are local metres: x runs W->E on the N and S faces, and y runs S->N on the E and W faces. Details are in `window_counts.json`.

| Face | Item | Reference | Model | Status |
| --- | --- | --- | --- | --- |
| N | recess | 1 (2015 photo, grazing) | 1, x -8.57..8.49 | match |
| N | brick piers in the recess | 2 | 2 (0.55 m square, free-standing) | count matches; photo pier sides read deeper |
| N | glazed groups / door pairs | 3 groups, 1 central door pair | 3 groups, door x -0.99..0.92 | match (position unverified) |
| N | bays per group | not countable | W 3 + 0.29 m sliver; 0.63, 1.49, door, 1.49, 0.63; 0.28 m sliver + 3 E | unverified; the slivers look mechanical |
| N | slots | 0 over the NE berm; NW not visible | 0 | match |
| E | recess | 1, about y -2.5..4.9 | 1, y -2.42..4.75 | match |
| E | door pair | 1, at the S end of the recess (yellow name sign) | 1, y 0.99..2.90, 3.4 m N of the S jamb | **mismatch** |
| E | fixed bays | no full bay S of the door; at least 3 N of it | 2 S of the door, 1 N | **mismatch** |
| E | slots | 1 over the SE berm, about 0.55 m tall, head about z 2.64 | 1, y -5.95..-3.61, z 1.88-2.64 (0.76 m) | count, ends and head match; sill too low |
| S | recess | 1, about x -3.9..3.5 | 1, x -3.72..3.37 | match |
| S | door pair / bays | not visible (trees, glare) | 1 central door pair, 4 bays | unverified (no credit, no deduction) |
| S | slots | 2, about x -11.2..-5.8 and 5.4..11.2, about 0.5 m tall | 0 | **2 missing** |
| W | recess | 1, about y -2.3..5.1 | 1, y -2.40..4.66 | match |
| W | door pair | 1 at the S end, about y -1.8..0.1 | 1, y -2.16..-0.25 | match |
| W | fixed bays N of the door | 4 x about 1.2 m on a solid sill about 0.65 m high | 3 full-height bays of about 1.6 m, plus a 0.19 m sliver | **mismatch** |
| W | slots | 1 over the SW berm, about y -6.0..-3.1 | 0 | **missing** |
| all | upper-wall and roof openings | 0 | 0 | match |

**Totals:**

- Recesses: 4 of 4.
- Door pairs: 4 of 4. The W door is placed right and the E door wrong; the N and S doors are unverified.
- Slot windows: 1 of 4.

## What separates the score from 10

| Criterion | Lost | What would recover it |
| --- | ---: | --- |
| Windows and openings | 1.50 | Three changes recover 0.75: add the two S slots and the W slot (F1, F2). The rest:<br>- move the E door pair to the S end of its recess and re-divide the E bays (F3): 0.30<br>- raise the E slot sill (F5): 0.10<br>- 4 bays on a sill for the W recess (F6): 0.15<br>- regular N bays and full-depth piers (F7): 0.10<br>- 0.10 is withheld for coverage. Only new evidence can recover it: a dated photo of the S recess and a frontal view of the N face. |
| Signature architecture | 0.55 | The slot family on S and W (0.35); vertical control joints and soldier-course heads (0.15, F10); a thin light coping (0.05, F11). |
| Proportions, massing and roof | 0.15 | Re-fit the recess depth per face: E about 0.8 m, N about 1.1-1.2 m (F4). |
| Materials and colour | 0.35 | Darker, variegated purple-brown wall brick (0.15, F8); variegated buff/orange-brown pavers with dark joints (0.15, F9); light coping (0.05, F11). |
| Consistency across views | 0.30 | Fixing F1, F2, F3 and F6 makes the faces consistent with each other and with the references (0.25). The 0.05 for N coverage needs a better N reference. |

With the present evidence the ceiling is 9.85: 0.15 stays withheld until better S and N references exist.

## Gates

| Gate | Result | Evidence |
| --- | --- | --- |
| identity | pass | SHA matches the expected value; building id, revision and commit agree; one scene `Building_hicks_library`, collection `Asset_hicks_library`, root `AssetRoot_hicks_library`. |
| reference_coverage | pass | Each face and the roof is covered by at least one dated public reference once the reviewer-found e-Archives photos are counted (`viewpoint_coverage.json`). Caveats, reflected in the scores: S and W are covered only by 1982 photos; the N face only at a grazing angle; the modeler index lacks the e-Archives photos (F12). |
| no_unresolved_material_discrepancy | **fail** | `modular/AGENTS.md`: "A known wrong window pattern ... or other material exterior mismatch must be corrected". Still wrong: 3 of the 4 slot windows are missing, the E door is in the wrong bay, and the W bay pattern is wrong. |
| reopen | pass | The byte-identical copy opened in fresh Blender 5.2.3 LTS sessions launched by `run_blender.py` and rendered with no errors; the modeler's `fresh_open.json` agrees. |
| collection | pass | All 346 objects are in `Asset_hicks_library`, which is linked to the scene; the root is an EMPTY with no parent at identity, with 34 direct children. |
| portability | pass | 0 images, 0 libraries, 0 linked or override ids, 0 node groups; every material is procedural; no object lacks a material. |
| no_footprint_regression | pass | `HIKS_SP_Exterior` measures 31.24 x 18.86 m against the GIS ring bbox of 31.25 x 18.88 m (within 0.02 m); the plan aligns with the 2023 orthophoto. |

## Findings and required corrections

| Id | Priority | Face / feature | Problem | Required correction |
| --- | --- | --- | --- | --- |
| F1 | high | S slots over the SW and SE berms | Both are missing, so the State St face reads as a blank box. The 1982 photos 150, 198 and 146 show two long slots; the raycast finds solid brick. | Add slots at about x -11.2..-5.8 and 5.4..11.2: glazing about 0.5-0.55 m tall, sill about z 2.05-2.10 just above the berm crest, head about z 2.6. Use the section of the corrected E slot. |
| F2 | high | W slot over the SW berm | Missing. 1982 photo 151 shows it at about y -6.0..-3.1. | Add it with the same section; leave no slot over the NW berm. |
| F3 | high | E (main entry) door pair | Modelled at y 0.99..2.90, 3.4 m N of the S jamb, with 2 full bays S of it. The 2015 photo shows the door pair, with its yellow sign, at the S end of the recess. | Move the door to the S end (about y -1.8..0.05, depending on the corrected depth; check with `Cam_HIKS_08`). Leave at most a narrow panel S of it, use equal bays N of it, and move the sign with the door. |
| F4 | medium-high | Recess depth, all faces | The glazing sits 1.6 m back. The fitted 2015 camera gives about 0.8 m (+-0.2) on E; the N pier sides suggest about 1.1 m (LiDAR lower bound 1.12 m). | Re-fit per face, then re-check the door and slot projections. |
| F5 | medium | E slot | The sill at z 1.88 makes the slot 0.76 m tall against about 0.55 m. The ends and head match. | Raise the sill to about z 2.05-2.10. |
| F6 | medium | W recess glazing | 3 full-height bays of about 1.6 m plus a 0.19 m sliver. 1982 photo 151 shows 4 bays of about 1.2 m on a solid sill about 0.65 m high. | Re-divide into 4 bays over the sill and remove the sliver. The W door is already right. |
| F7 | low-medium | N bays and piers | 0.28-0.29 m slivers and 0.63 m sub-bays; the photo pier sides read deeper than the 0.55 m piers. | Use equal bays and run the piers to the full corrected depth. |
| F8 | medium | Wall brick | Too light, red and uniform. On the same E-wall box the photo median is RGB 78,66,64 with luminance CV 0.36; the render gives 92,75,68 with CV 0.28. | Use a darker purple-brown blend with dark headers and more unit variation; check it on the PHYS23 matched view. |
| F9 | medium | Berm pavers | Uniform salmon with a light joint grid. The photo shows variegated buff to orange-brown pavers with dark recessed joints. | Re-colour the pavers and darken the joints. |
| F10 | medium | Brick detailing | No vertical control joints (2015 E face, 1982 photo 198) and no soldier-course heads (1982 photo 198). | Add the control joints at the photo positions and soldier courses over each recess and slot. |
| F11 | low | Coping | A thick dark band. The references show a thin light grey line (2015), a light coping (1982) and a white edge (2023 orthophoto). | Use a thin light grey or light bronze cap, keeping the 4.80 m top. |
| F12 | medium | Reference set | `reference_index.json` lacks the e-Archives photos, the only S and W evidence, and uses the 616 px copy of the 2015 photo, dated 2023. | Add e-Archives 146, 150, 151 and 198 (and 206 as design intent) as credited reduced derivatives, plus the 1920 px original of the 2015 photo; update `coverage_matrix.md` and `viewpoint_log.json`. |
| F13 | low (unscored) | Hygiene | 311 furnishing objects are not parented to the root; `Cam_HIKS_01..07` appear to keep first-pass framings. | Parent the furnishings, keeping their transforms; re-aim or remove the stale cameras. |

## Interior presence (unscored, exterior-only mode)

- **Presence: partial** (AGENT_BRIEF 1.6). There is no interior score; interior accepted is n/a (`null` in `result.json`), and `overall_accepted` equals `accepted`.
- **What exists.** The asset keeps the first-pass interior:
  - an at-grade entrance lobby behind the recess glazing (floor about z 0.03, ceiling about z 3.0 with light panels that show through the glass);
  - two levels below grade: a furnished study level at about z -5.3 and a lower level down to about z -9.95;
  - columns, a central spiral stair in a railed opening, two carpeted study zones with tables and chairs, desks along the north side, a few low stacks, doors, and a tunnel stub to the north.
- **Why partial.** There are no partitioned rooms and the lower level is mostly empty. This is floors plus some furnishing and one stair, not a full evidence-based layout.
- **Through the glazing.** The close-ups of all four recesses show a dark interior with ceiling panels and reflections. No voids, clipping or slabs across the glass were found, so no exterior points were deducted for the interior.
- **Views reviewed:** `cut_x`, `cut_y`, `cut_z`, `c_s_glass`, `c_w_glass`, `c_n_glass`, `c_e_door` (`sheet_09_interior_presence.jpg`), and the modeler's `r01/interior_cuts/`.

## Matched views and comparison sheets

All sheets are JPEG, at most 2 MB each. They set reference crops beside reviewer renders of the review copy.

| Sheet | Reference | Reviewer render | What it shows |
| --- | --- | --- | --- |
| `sheet_01_phys23_NE_matched.jpg` | 2015 photo, 1920 px original | `phys23` through the fitted `Cam_HIKS_08` | The whole E face and NE corner in the matched view |
| `sheet_02_phys23_details.jpg` | 2015 photo crops | `phys23` crops in identical boxes | E slot, E recess and door, NE berm, coping |
| `sheet_03_south_face_1982.jpg` | e-Archives 150, 198, 146 and the 206 sketch | `m_150_s`, `m_198_se`, `el_s` | The two S slots are missing (F1) |
| `sheet_04_west_face_1982.jpg` | e-Archives 151 | `m_151_w`, `el_w` | The W slot is missing (F2); 3 full-height bays against 4 bays on a sill (F6) |
| `sheet_05_east_north_faces.jpg` | 2015 photo crops of E and N | `el_e`, `el_n`, `c_e_door`, `c_n_glass` | E door position (F3), N piers and bays (F7) |
| `sheet_06_plan_orthophoto.jpg` | 2023 orthophoto (+-30 m) with the GIS FID197 ring | `plan60` (ortho 60 m) and a 50% blend | Footprint, box and notches align (gate `no_footprint_regression`) |
| `sheet_07_obliques_roof.jpg` | e-Archives 150 (roof from the south) | `ne_eye`, `nw_eye`, `se_eye`, `sw_eye`, `se_high`, `roof` | Consistency around the building; flat roof |
| `sheet_08_details.jpg` | 2015 photo crops | `c_hiptoe`, `c_coping`, `c_e_slot` | Hip toe, coping weight (F11), slot sill (F5) |
| `sheet_09_interior_presence.jpg` | none | `cut_x`, `cut_y`, `cut_z`, glazing close-ups | Interior presence (unscored) |
| `sheet_10_e_recess_depth_and_materials.jpg` | 2015 photo, aligned boxes | `phys23` | E recess depth (F4), door at the S jamb (F3), brick (F8), pavers (F9) |

The matched views `m_150_s`, `m_151_w` and `m_198_se` use approximate poses, so they support counts and positions but not exact proportions. Measurements come from the raycast and from the fitted `phys23` view.

## References and new evidence

| Id | Date | What it shows | Source / credit |
| --- | --- | --- | --- |
| WILCOX15_NE (modeler id PHYS23_NE) | 2015-06-04 (EXIF) | E face whole (oblique), N face grazing, NE/SE berms, coping | [purdue.edu/operations/.../Hicks-Undergraduate-Library.jpg](https://www.purdue.edu/operations/wp-content/uploads/2026/04/Hicks-Undergraduate-Library.jpg), Purdue University / Rebecca Wilcox. The reviewer found the 1920 x 1278 original; the modeler used a 616 px republication dated 2023. |
| EA150_S | 1982 | S face, elevated and frontal: two slots, central recess; light coping | [e-Archives pulibraries/150](https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/150), courtesy Purdue University Libraries, Archives and Special Collections |
| EA198_SE | 1982 | S face oblique and the S part of the E face: slots, soldier-course heads, control joints | [e-Archives pulibraries/198](https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/198), same credit (gift of D.F. Moses) |
| EA146_S | 1982 | S face from State St (partly screened) | [e-Archives pulibraries/146](https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/146), same credit |
| EA151_W | 1982 | W face, near-frontal: recess, S-end door, 4 bays on a sill, SW slot | [e-Archives pulibraries/151](https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/151), same credit |
| EA206_SKETCH | 1980 | architect's sketch (design intent only, not scored) | [e-Archives pulibraries/206](https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/206), Walter Scholer and Associates |
| ESRI_Z20_Z21 | 2023-02-11 | roof (white membrane to a thin edge), plan, berms, walks | `audit/hicks_library/second_pass/sources/esri_aerial_crop_z20.jpg` (wide crop); `sheet_06` uses the modeler's +-30 m z20 mosaic (see process notes) |
| LIDAR18 | 2018-04-20 | heights, berm slopes, recess-depth lower bound 1.12 m on N | modeler analysis in `audit/hicks_library/second_pass/research/lidar/` (supporting data, not re-run) |
| GIS_FID197 | - | berm-toe footprint ring | modeler dossier; ring coordinates in the modeler's `aerial_z20_meta.json` |

- The e-Archives images appear on the sheets only as reduced derivatives, each with its credit.
- Searches that failed:
  - `blogs.lib.purdue.edu` 2017 Hicks post: HTTP 502.
  - `collections.lib.purdue.edu` campus/buildings/43: connect timeout, not retried.
- The 1982 interior photos (e-Archives 147, 149 and 158) and a 2022 Purdue Stories interior photo were noted but not used, since this is an exterior-only review.
- Full list with coverage per face: `viewpoint_coverage.json`.

## Uncertainties

- **S and W evidence.**
  - The S and W faces are documented only by 1982 photos. The S/W slots and the W bay pattern are assumed to survive, since the E slot of the same family still exists in 2015.
  - A dated photo of S or W taken after 1982 could change F1, F2 and F6.
  - The S door position and bay count are not visible in any reference. They get no credit and no deduction.
- **N face.** It is seen only at a grazing angle, so the pier sizes and bay division are unverified (0.1 + 0.05 withheld).
- **Recess depth and the E door.**
  - The depth is measured on one oblique photo through the modeler-fitted camera (radial k1 0.219): E is about 0.8 m +-0.2. N may differ; LiDAR gives a lower bound of 1.12 m there.
  - The projected E door position depends on the depth used: about y -1.8..-0.6 at 1.1 m and about -1.15..0.05 at 0.8 m. Either way the door is at the S end of the recess.
- **Berms.**
  - Crest height: the 1982 photo 150 suggests about 2.0 m, LiDAR gives 1.47-1.69 m and the model has 1.75 m. Not deducted.
  - Masonry work with metal coverings was planned for May-Aug 2026 (Purdue BoT documents). No photo after that work was found, so the current berm finish is unknown.
- **Colour.** The numbers are indicative: white balance is unknown and the light differs. The darker purple-brown brick and the dark paver joints are judged on the 2015 photo alone; 1982 colour film reads the brick lighter and tan.
- **Date of PHYS23.** The reference is dated 2015-06-04 by EXIF. The modeler lists it as 2023, which is the date it was republished.
- **Roof.** The 2023 orthophoto can neither confirm nor refute the perimeter bevel in the model, so it is not deducted.

## Process notes

- The asset was never modified. Only a byte-identical copy in the reviewer cache was rendered, and no `.blend` was saved. Blender was launched only through `run_blender.py --building hicks_library`. Files were written only in this folder and in the reviewer cache. No git write commands were run and no subagents were spawned.
- **Render runs** (logs in `.git/next30/logs/`):
  1. **Run 1** (Blender started 15:02Z; `blender_hicks_library_20261207_095824_290688.log`). It did the raycast, then saved `phys23`, `el_n`, `el_s`, `el_e`, `el_w` and `roof` at full settings between 15:06 and 15:12Z. The 15:12Z PAUSE killed it.
     - **Correction:** at the pause I told the modeler that this run had never started. That was wrong. It had started and produced these files before the kill.
  2. **Run 2** (after the 15:29Z resume; `..._102945_22924.log`). It re-did the raycast, `phys23` (1848 x 1227, 24 spp), `el_n` and `el_s` at the same settings (15:33-15:58Z). Five concurrent Blender jobs slowed it to about 5.5 min per view, so I stopped it. `el_e`, `el_w` and `roof` are from run 1.
  3. **Run 3** (`..._110145_14632.log`; queued 16:01Z, rendered 16:31-16:57Z, exit 0). It rendered the remaining 19 views at 60% resolution and 0.6x samples, because of CPU contention. These are the matched views for the 1982 photos, the glazing and detail close-ups, three cutaways, four eye-level obliques, the plan and a high oblique.
  - Measurements rely on the 1 cm raycast and on the full-resolution `phys23` render, not on the reduced views.
- **`sheet_06` source.** It overlays the modeler's +-30 m z20 mosaic `C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/hicks_library/scratch/aerial_z20_raw.jpg` (read only; tiles and the GIS ring are in `aerial_z20_meta.json`). The archived `sources/esri_aerial_crop_z20.jpg` covers a wider area, roughly 110 m across, so it cannot be overlaid at +-30 m.
- `PARTIAL_NOTES.md`, written at the 15:12Z pause, is superseded by this review.
- `report.md` is a copy of `review.md`.
