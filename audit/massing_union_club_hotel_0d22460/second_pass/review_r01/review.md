# Union Club Hotel: r01 primary second-pass review (exterior-only)

| Field | Value |
|---|---|
| Building | Union Club Hotel, `massing_union_club_hotel_0d22460` (README second-pass rank 32) |
| Revision | r01 |
| Asset | `modular/buildings/massing_union_club_hotel_0d22460.blend` (scene `Building_massing_union_club_hotel_0d22460`, collection `Asset_massing_union_club_hotel_0d22460`, root `AssetRoot`) |
| SHA-256 | `38af9560ffef6ab9321268c17716687a01b5d3dffa2fa9e8ed5892b188e1e885`, the expected value, at both the start and the end of the review. All renders come from the cache copy `cache/massing_union_club_hotel_0d22460/review_r01/uch_r01_copy.blend`, never the asset. |
| Reviewer | Independent second-pass visual review agent, PRIMARY review, 2026-12-07 |
| Mode | Exterior-only (AGENT_BRIEF 1.6). The interior is recorded as an unscored presence note. |
| **Exterior score** | **6.55 / 10** (unrounded). Threshold 9.5, so **not accepted**. |
| Failed gates | `reference_coverage`, `no_unresolved_material_discrepancy` |
| Interior | Not scored. Presence: **none**. |
| overall_accepted | false |

The machine-readable result is [result.json](result.json). It is written by `evaluator.py` from
`eval_criteria.py` and `eval_findings.py`. All positions below are in research-local metres
(x east, y north, y = 0 at the south end next to the Purdue Memorial Union).

## 1. Score

| Criterion | Max | Awarded | Main deductions |
|---|---:|---:|---|
| Windows and openings | 3.0 | 1.35 | S_body east +2 pairs/floor (0.6); middle east +1 pair/floor (0.3); plan-only faces (0.25); dormer positions (0.2); coverage (0.15); black frame-corner artefacts (0.1); F-bay pair (0.05) |
| Signature architecture | 2.5 | 1.60 | tower parapet (0.35); dormer form (0.2); Block A quoins (0.1); coverage (0.1); stepped-section crenellation, skylight, lettering (0.05 each) |
| Proportions, massing and roof | 2.0 | 1.55 | F bay position/width (0.15); west step-outs (0.1); north-block NE gable end (0.1); coverage (0.1) |
| Materials and colour | 1.5 | 1.25 | brick tone (0.1); opaque flat glass (0.1); coverage (0.05) |
| Consistency across views | 1.0 | 0.80 | black voids on tower merlons (0.1); black slivers / soffit band (0.1) |
| **Total** | **10.0** | **6.55** | |

### 1.1 Windows and openings: 1.35 / 3.0
- **-0.60: S_body east face, floors 2-3.** The model has 8 window groups per floor: D bay 10.59; pairs at
  14.0, 17.2, 20.4, 23.6, 28.8, 32.4; F bay 36.0. The reference has 6: D bay ~11.6; pairs at ~16.5, ~22.7,
  ~28.7, ~34.8; F bay ~39.4.
  - Evidence: CDG (reviewer camera, 1.5 px rms), MARR-02, DD33 (blank wall between ~22.7 and ~28.7), PLAN L02/L03.
  - Views: `comparisons/z_marr02_east.jpg`, `cmp_m_cdg.jpg`, `z_cdg_right.jpg`, `z_dd33_right.jpg`.
- **-0.30: Middle block east face, floors 1-3.** The model has 5 pairs (50.0-70.8, 5.2 m spacing) plus the
  NE-bay pair. The reference has 4 pairs (~50.9, 57.0, 63.0, 69.1, ~6.1 m spacing) plus the NE-bay pair ~74.5.
  - Evidence: MARR-01, PLAN.
  - Views: `z_marr01_tower.jpg`, `cmp_m_marr01.jpg`, `renders/c_mid_east.jpg`.
- **-0.05: F-bay pair** at 36.0 instead of ~39.4-40.5. The massing of the bay is deducted under section 1.3.
- **-0.20: Dormer positions.** The counts are right, but 5 of the 9 dormers are 4-7 m out of place:
  - S_body east: 17.3 / 26.3 (reference ~19.5-20.5 / ~31-33.5).
  - S_body west: 14.0 / 26.0 (reference ~21 / ~34).
  - Middle east: 51.0 / 61.5 (reference ~55 / ~67.5).
  - Evidence: MARR-02, DD33, MARR-01, ESRI. Views: `cmp_roof_ortho_south.jpg`, `cmp_roof_ortho_mid.jpg`.
- **-0.25: Plan-only faces.**
  - S_body west: the model has 6 even pairs. The plan shows a single ~11.0, pairs at 16.5 / 22.6 / 28.8 / 34.9 and a stepped-bay pair at 39.5.
  - Middle west: the model has a pair at 47.0 where the plan shows a single at 46.4.
  - North-block west and courtyard faces: the model uses even singles where the plans show grouped pairs.
  - Evidence: PLAN via `tools/plan_wall.py`, MARR-01 far right.
  - Views: `renders/c_west_s.jpg`, `c_west_n.jpg`, `west.jpg`, `c_court_e.jpg`.
- **-0.10: Glazing artefacts.** Black squares appear at every frame corner and mullion/transom junction, with
  black slivers at door bases. Views: `renders/g_mid.jpg`, `g_vest.jpg`.
- **-0.15: Coverage reduction.** About 70 % of the facade area has no photograph (see section 2), so counts
  there are only plan estimates.

### 1.2 Signature architecture: 1.60 / 2.5
- **-0.35: Tower parapet.** The model has a full regular crenellation (merlons 0.9 m, crenels 0.6 m) and no
  carved panels. MARR-01 shows a flat stone-coped parapet with small raised corner blocks and carved
  light-stone shield panels on the S and E faces. View: `z_marr01_tower.jpg`, `renders/c_tower_se.jpg`.
- **-0.20: Dormer form.** The model's dormers are narrow (~1.7 m) steep doghouses. The reference dormers are
  broad (~2.7 m) louvred gables with trim (MARR-02, DD33, MARR-01).
- **-0.10: Block A NE corner quoins.** The model carries large alternating quoins. The quoins in the photos
  belong to the PMU bay outside the asset; the hotel corner is plain brick with stone caps and bands
  (`z_marr02_left.jpg`, `z_dd33_left.jpg`).
- **-0.05: Stepped section north of the tower.** It lacks its small crenellation (MARR-01).
- **-0.05: E_part skylight.** It is a dark flat panel. DD33 shows a 6-pane, light-glazed ridge skylight.
- **-0.05: Porte-cochere lettering.** "UNION CLUB HOTEL" is thinner and smaller than in SHIEL / SHIEL-2.
- **-0.10: Coverage reduction.** Details on the west, north and courtyard faces cannot be verified.

### 1.3 Proportions, massing and roof: 1.55 / 2.0
- **-0.15: F bay** is at y 34.1-37.9 (3.8 m wide). The reference has its gable apex at ~39.4-40.5, and the plan
  bay spans ~36.7-41.6 (~4.9 m). The bay is 3.4-4.5 m too far south and ~1 m too narrow
  (CDG apex u ~819.5 against 756 in the model; `z_cdg_right.jpg`).
- **-0.10: West-face setbacks are missing.** The S_body west stepped bay (+0.4 m, y 36.8-42.1) and the
  middle-west step-out at ~74.5 are modelled as straight walls (PLAN).
- **-0.10: North block NE corner.** MARR-01 shows a slate mansard with a stone-coped gable end. The model has
  a flat parapet box (N_proj), and its cross gable (NCrossBay, x 23.9) could not be matched to the louvred
  gable in the photo (`cmp_roof_ortho_north.jpg`).
- **-0.10: Coverage reduction.**
- Heights agree with LiDAR everywhere, so there is no height deduction:

  | Element | Model | LiDAR |
  |---|---|---|
  | South mansard (eave / top) | 10.2 / 12.4 | 9.8-10.0 / 12.2-12.5 |
  | Middle mansard (eave / top) | 10.4 / 12.8 | 10.3-10.5 / 12.6-13.0 |
  | North mansard (eave / top) | 16.3 / 18.6 | 16.0-16.6 / 18.4-18.8 |
  | Tower parapet | 15.1 | 15.0-15.2 |
  | Stair penthouse | 20.4 + 0.45 | 20.3-21.5 |
  | Porte-cochere ridge | 8.0 | 7.8-8.1 |
  | E_part ridge | 7.2 | 7.2 |

### 1.4 Materials and colour: 1.25 / 1.5
- **-0.10: Brick** reads pink and uniform. The photos show deeper red-orange brick with dark variegated headers.
- **-0.10: Glass** is opaque, flat and dark (UCH_Glass, transmission 0), with no reflection or depth.
- **-0.05: Coverage reduction.** The west and north faces cannot be checked.
- Correct: the limestone dressings, the variegated slate and the copings.

### 1.5 Consistency across views: 0.80 / 1.0
- **-0.10: Tower merlons** show black square voids in every view of the tower (`c_tower_se`, `m_marr01`,
  `m_cdg`, `renders/roof_ortho.jpg`).
- **-0.10: Black slivers and gaps** appear at wall bases, gable kneelers and eave corners, with a black band
  under the porte-cochere soffit (`g_vest`, `c_porte_se`, `z_marr02_east`).

## 2. Gates

| Gate | Result | Evidence (full text in result.json) |
|---|---|---|
| identity | pass | Scene, collection and footprint object are correct. The lettering, tower and oriel align in six solved cameras. SHA matches. |
| reference_coverage | **fail** | Only the east faces from y 0 to 77 and the roof have photographs. All west faces, the north face, the courtyard faces and most of the 1955 north block (~70 % of facade area) have none; the 2019 plan sheets give window positions only. Reviewer searches (Commons geosearch 250 m, web search) found nothing more. |
| no_unresolved_material_discrepancy | **fail** | Unresolved: S_body east count (+2 pairs per floor), F bay 3.4-4.5 m out, middle east count (+1 pair per floor), 5 dormers out of place and the wrong dormer form, tower parapet. |
| reopen | pass | The reviewer opened the cache copy fresh in Blender 5.2.3 (`fresh_open_check.json`): SHA matches; scene, collection and AssetRoot are present; 183 objects; every object has a material. |
| collection | pass | `Asset_<id>` with AssetRoot at identity; `not_under_root = []`. Hygiene note below. |
| portability | pass | No linked libraries or external images; all 11 materials are procedural. |
| no_footprint_regression | pass | Bounds are within 0.15-0.42 m of the GIS bounds (the south edge is exact). The footprint digest `97e4e7cd...` is unchanged. |

**To pass reference_coverage**, the review needs ground or oblique photos of the west (plaza/parking) side,
the north face and the north courtyard, or archival elevations of the 1955 addition.

## 3. Window counts (full table: [window_counts.md](window_counts.md))

| Face | Reference | Model r01 | Source |
|---|---|---|---|
| S_body east, F2/F3 | 6 groups | **8 groups** | CDG, MARR-02, DD33, PLAN |
| Middle east, F1-F3 | 4 pairs + NE bay = 5 | **5 pairs + NE bay = 6** | MARR-01, PLAN |
| Tower east oriel | 3 facets x 3 floors | same | MARR-01 |
| Tower south, porte-cochere, vestibule, C link | as in the photos | same | MARR-01, CDG, SHIEL, DD33 |
| Dormers | 9 | 9 (**5 out of place**) | MARR-01/02, DD33, ESRI |
| S_body west, F2/F3 | 1 single + 5 pairs | 6 pairs | plan only |
| Middle west, F2/F3 | 1 single + 5 pairs | 6 pairs | plan only |
| North-block west, F1-F5 | 10, in grouped pairs | 10 even singles | plan only |
| North face | ~3.6 m module (estimate) | 7 per floor | unverified |

## 4. Findings and required corrections (priority order)

1. **High: S_body east face, floors 2-3.** Keep the D-bay pair. Put the main-wall pairs at ~16.5, ~22.7, ~28.7
   and ~34.8 and the F-bay pair at ~39.4. Delete the pairs at 14.0 and 20.4 and re-space the rest. On floor 1
   north of E_part, use ~28.7 and ~34.8.
2. **High: F bay.** Move it to y ~36.7-41.6 (~4.9 m wide), with the gable and pair centred at ~39.4-40. Then
   re-check the wall north of it against CDG.
3. **High: Middle block east face.** Use 4 pairs per floor at ~50.9, 57.0, 63.0 and 69.1, plus the NE-bay pair at ~74.5.
4. **High: Dormers.**
   - Move them to: S_body east ~19.5-20.5 and ~31-33.5; S_body west ~21 and ~34; middle east ~55 and ~67.5.
     The middle-west positions are already correct.
   - Rebuild them as broad (~2.7 m) louvred gable dormers with trim.
5. **High: Tower parapet.**
   - Replace the crenellation with a flat coped parapet at 15.0-15.2, with small corner blocks and carved
     light-stone panels on the S and E faces.
   - Give the lower stepped section north of the tower its small crenellation.
6. **Medium: Render artefacts.** Close the gaps and overlaps, and fix the normals, that render as black
   voids: tower merlons, kneelers, wall bases, eave corners, the porte-cochere soffit, and window-frame corners.
7. **Medium: Block A NE corner.** Remove the quoins and use a plain brick corner with stone caps and bands.
8. **Medium: S_body west face.** Use a single at ~11.0 and pairs at ~16.5, 22.6, 28.8 and 34.9. Add the stepped
   bay (+0.4 m, y 36.8-42.1) with its pair at ~39.5. Check the glazed screen shown on L02 at y 12.6-19.6.
9. **Medium: Middle block west face.** Use a single at ~46.4 and pairs at ~50.9, 57.0, 63.4 and 69.1. Add the
   step-out with its pair at ~74.5.
10. **Medium: North-block west and courtyard faces.** Use grouped pairs:
    - West: 81.6; 85.7/87.4; 91.2/93.1; 98.7/100.6; 106.0/107.8; 113.9.
    - Courtyard (x 15.33): 84.7/86.6; 91.6/93.5; 98.7/100.6.
11. **Medium: North block NE.** Replace the N_proj parapet box with a pitched, coped gable end (ridge ~18.0 per
    LiDAR). Check the cross-gable position against MARR-01.
12. **Low:**
    - Make the E_part skylight six light-glazed panes in dark frames (x ~26.7, y ~19-23).
    - Make the lettering bolder and larger.
    - Use warmer, variegated brick.
    - Give the glass some reflectance and depth.
    - File hygiene: see section 8.

## 5. What separates each criterion from its maximum

- **Windows (1.65 short).** Findings 1-4 and 6-10 cover 1.50 of the gap. The remaining 0.15 is the coverage
  reduction.
- **Signature (0.90 short).** Findings 4, 5, 7 and 12 cover 0.80. The remaining 0.10 is coverage.
- **Proportions (0.45 short).** Findings 2, 8, 9 and 11 cover 0.35. The remaining 0.10 is coverage.
- **Materials (0.25 short).** Finding 12 covers 0.20. The remaining 0.05 is coverage.
- **Consistency (0.20 short).** Finding 6 covers all of it.
- **Total (3.45 short of 10).** About 3.05 can be fixed with the evidence already available. The coverage
  reductions (0.40 together) stay until photos of the west, north and courtyard faces exist. With today's
  references, even a model that fixes everything else would reach about 9.6. It would still fail
  `reference_coverage`, so it could not be accepted until new references are found.

## 6. Uncertainties (not deducted)

- **Plan positions.** These use y = 44.3 + (sheet_x - 1700) / 18.25, anchored on the oriel centre and the north
  face, accurate to about ±0.5 m.
- **CDG vs LiDAR.** CDG suggests the wall north of the F bay and the tower south face sit further north/east,
  or that the tower is taller. LiDAR (tower y 40.85-47.3, parapet 15.0-15.2) agrees with the model.
- **MARR-01 far field (~110 m).** The north block looks ~1.8 m lower in the photo than in the render, but LiDAR
  agrees with the model. The NE gable positions are approximate.
- **ESRI z20 is not a true ortho.** It leans about 0.3 × height. Dormer readings from it are ±1 m and agree with
  MARR-01/02 and DD33.
- **DD33 is a 2012 pre-renovation photo.** I used it only for massing, the skylight and dormer evidence.
- **Porte-cochere width.** The model is ~7.4 m against the 6.63 m GIS ring; LiDAR shows a 0.6 m overhang.
  The C-link parapet height is also uncertain (LiDAR is sparse there).
- **D bay.** The photo and plan put its pair at ~11.6-11.85, while the LiDAR apex cells are at y 8-10.5. The
  model (pair 10.59) lies between the two.
- **Hidden floor-1 rhythm.** Trees hide floor 1 of the S_body east face north of E_part, and the courtyard
  notch, in every photo.
- **Unphotographed faces.** The west, north and courtyard faces are checked only against the plan rhythm.

## 7. Interior presence (unscored, brief 1.6)

**Presence: none.**
- The cutaways along both axes (`renders/x_ns.jpg`, `x_we.jpg`, `x_we_north.jpg`) show closed solid volumes that
  render black. There are no slabs, rooms, partitions or ceilings.
- The glass is opaque, so nothing shows through the windows (`renders/g_vest.jpg`, `g_mid.jpg`).
- No `interior_layout.md` exists.
- Defects visible from outside, such as the frame-corner voids, are deducted in the exterior score.

## 8. Method and notes

- **Cameras.**
  - I solved my own cameras from point pairs (`tools/camsolve.py`, `tools/*_pairs.json`, `tools/review_views.json`).
    RMS error: CDG 1.5 px, SHIEL-2 5.6, DD33 7.3, MARR-01 10, MARR-02 14.6, SHIEL 16.5.
  - The modeler's matched cameras misframe the photos (their MARR-01 camera gives 152 px rms on my point
    pairs), so I did not use the r01 `match/` sheets as evidence.
- **Renders.**
  - Cycles CPU through `run_blender.py`, rendered from the cache copy with `tools/review_render.py`.
  - Views: 13 standard, 6 photo-matched, 8 close-ups, 2 glazing close-ups, 3 cutaways and a roof ortho.
- **Comparisons.**
  - Side-by-side sheets: `comparisons/cmp_m_*.jpg`.
  - Zoom pairs: `comparisons/z_*.jpg`, made with `tools/crop_pair.py`.
  - Contact sheets: `comparisons/contact_*.jpg`.
  - Roof: an orthographic render aligned to the Esri aerial (`tools/roof_ortho.py`, `tools/roof_sheet.py`,
    giving `cmp_roof_ortho_*.jpg`). `cmp_roof_esri.jpg` crops the building ends and is superseded by these.
- **Plans.** I read the 2019 BOT sheets L02/L03 along each wall with `tools/plan_wall.py`.
- **Heights.** Builder scripts r01 parts A/B/C, checked against `lidar_roof_heights.json`.
- **Footprint.** Checked against the GIS bounds in `manifest.json`.
- **Searches.** Commons geosearch at 250 m (`tools/commons_geosearch.py`) and web searches found no photos of
  the west, north or courtyard faces.
- **Not deducted.** The left edge of SHIEL-2 (the Tudor-arched window) is the PMU, outside the asset.
- **Hygiene.**
  - The .blend contains a default `Collection` (Cube, Light, Camera) and an orphan `Material` outside the asset
    collection.
  - A 2 MB `massing_union_club_hotel_0d22460.blend1` backup sits beside the asset. It is git-ignored, so
    clean it up locally.
- **Review history.** The review was interrupted by a server restart (13:07Z-14:34Z) and by a modeler
  PAUSE (15:09Z-15:30Z). I re-checked all outputs afterwards. `partial_notes_r01.md` holds the pause notes
  and is superseded by this file.

## 9. Files in this folder

- `result.json`: the official result.
- `review.md`: this file.
- `window_counts.md`
- `viewpoint_coverage.json`
- `fresh_open_check.json`, `inspection_copy.json`
- `evaluator.py`, `eval_criteria.py`, `eval_findings.py`
- `renders/`: 32 reviewer renders plus `roof_ortho.jpg`, all JPEG.
- `comparisons/`: 23 reference | render sheets and zooms, all JPEG under 2 MB.
- `tools/`: scripts and camera solves.
