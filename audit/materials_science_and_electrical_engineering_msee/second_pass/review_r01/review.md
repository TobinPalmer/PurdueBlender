# MSEE second-pass independent review r01 (primary, exterior and interior)

- **Building:** Materials Science and Electrical Engineering (MSEE), `materials_science_and_electrical_engineering_msee`
- **Asset:** `modular/buildings/materials_science_and_electrical_engineering_msee.blend`, SHA-256 `3dbb22bfffbe5df20a0d5fa910c4665de3c7eacad38e7b19ec80e8cfb33c4aa6` (checked at the start, at resume and in `evaluator.py`)
- **Reviewer:** Independent second-pass visual review agent (MSEE Independent Reviewer r01). I spawned no subagents and did not modify the asset. All renders come from my own cache copy `msee_r01_copy.blend`, using Cycles on the CPU through `run_blender.py`.
- **Machine-readable result:** [result.json](result.json), produced by [evaluator.py](evaluator.py) (unrounded sums)
- **Cache folder (C):** `C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/materials_science_and_electrical_engineering_msee/review_r01/`

## Scores

| Rubric | Score | Threshold | Accepted |
| --- | ---: | ---: | --- |
| Exterior (official) | **8.70 / 10** | 9.5 | **no** (below 9.5, and the `reference_coverage` gate fails) |
| Interior (separate) | **8.90 / 10** | 9.5 | **no** (below 9.5) |
| Overall | | | **no**; result `valid: true` (SHA unchanged when the evaluator ran at 2026-12-07T12:06:55Z) |

### Exterior criteria

| Criterion | Max | Awarded | Main deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 2.45 | NE face unreferenced (-0.30); both end walls unreferenced (-0.20); SW 1F only partly verifiable (-0.05) |
| Signature architecture | 2.5 | 2.30 | NE entrance unverified (-0.10); skybridge portals and end-wall treatment unverified (-0.10) |
| Proportions, massing and roof | 2.0 | 1.85 | PH1 2.7 m too far NE versus LiDAR (-0.10); sparse rooftop units (-0.05) |
| Materials and colour | 1.5 | 1.20 | brick too light and pink/mauve (-0.20); tile too saturated (-0.10) |
| Consistency across views | 1.0 | 0.90 | unreferenced faces cannot be cross-checked (-0.10); nothing wrong seen through the glazing |

### Gates

| Gate | Result | Evidence (short) |
| --- | --- | --- |
| identity | pass | SHA matches; scene `Scene`, collection `Asset_…`, root `AssetRoot` (C/fresh_open.json) |
| reference_coverage | **fail** | No photograph of the NE face or either end wall; 3 of 4 elevations are unseen |
| no_unresolved_material_discrepancy | pass | The referenced SW face and roof match; remaining differences are minor deductions |
| reopen | pass | My own fresh open of the copy (Blender 5.2.3): 917 objects, no errors |
| collection | pass | AssetRoot is an EMPTY at identity with no parent; every object is under it |
| portability | pass | No libraries and no external images; procedural materials |
| no_footprint_regression | pass | Walls exactly on the GIS 75.0 x 34.7 m rectangle with the same frame as the first pass; the manifest bounds are out of date (human update) |

## What I verified (exterior)

**SW (Mall) face.** Covered by M01, M05, DD19, M04 and CAMPUS_MAP_PHOTO. Every check matched:

- the 18-bay rhythm on 3F and 2F, with eared 3F windows on a continuous sill band;
- the tall glazed bays 8 and 11, with a transom at the 2F band;
- the half-round arch over bays 9-10, with the fanlight muntins: transom at the springing, centre bar, two radials and two inner rings;
- the three glazed openings under the arch, with pale impost blocks;
- doors in bays 8 and 11;
- the end pieces, about 5.8-6.0 m (M05);
- the stone sill bands, the window ears and the modillion cornice.

Sheets: [cmp_M01_vs_m_M01.jpg](cmp_M01_vs_m_M01.jpg) and [cmp_DD19_vs_m_DD19.jpg](cmp_DD19_vs_m_DD19.jpg). Cache-only sheets: `C/comparisons_cacheonly/cmp_M04_vs_m_M04.jpg` and `cmp_M05_vs_m_M05.jpg`.

**Roof.** Checked against LiDAR `roof_spec.json` and Esri z20.

- The hip-ring inner edges, measured on my ortho `p_roof`, are at Y' +11.1 / -10.76 and X'' ±30.98. LiDAR gives ±10.75 and about ±30.25-30.75, so they agree to within 0.3-0.7 m.
- The eave is at ±38.34 x ±18.18 against LiDAR ~38 x ~18. The ridge (18.69 m), deck (15.42 m) and slope (~24.7°) also match.
- PH2 matches.
- PH1 reaches Y' +9.2 m where LiDAR gives +6.5 m.
- The deck has fewer units than the orthophoto shows.

Sheet: [cmp_ESRI_aerial_vs_p_roof.jpg](cmp_ESRI_aerial_vs_p_roof.jpg).

**NE face and end walls.** No photograph exists in the index, and my own searches found none (see [viewpoint_coverage.json](viewpoint_coverage.json)).

- EE_SV2025 (cache only, `C/comparisons_cacheonly/cmp_EE_SV2025_vs_o_E.jpg`) shows only the NE corner band and the deep eave.
- The schedules on these faces are mirrored or derived estimates. Only the door positions (GIS entries MSEE1, MSEE2, MSEE4) and the skybridge portal positions (LiDAR/Esri, ±1 m) have support.
- These faces cannot earn verified points, and they fail the coverage gate.

**Interior seen through the glass.** The probes (`C/bounds_r01.json`) put the ceilings at 3.6, 9.31 and 13.64 m, all above the window heads at 2.75, 8.79 and 12.93 m. No 2F slab crosses the atrium bays 8-11 (they are open from 0 to 10.49 m), and the slab tops sit at the GIS floor heights (0, 6.31, 10.79, 15.27). The close-ups show ceilings, troffers and furniture through the glass, with no voids, clipping or slabs across the windows. The faint blue-grey seen in the end-wall centre windows is reflection or the view down the corridor: no blue-grey surface exists near the end walls.

## Window counts (reference against model)

| Facade | Floor | Reference | Model | Match |
| --- | --- | --- | --- | --- |
| SW | 3F | 18 eared windows (M01, M05, DD19) | 18 | yes |
| SW | 2F | 7 + 7, tall bays 8 and 11, arch fanlight (M01, M04) | 7 + 7, tall bays 8 and 11, arch fanlight | yes |
| SW | 1F | end singles, paired 4-light units under eared lintels, 3 arch openings, doors in bays 8/11 (mostly hidden by trees) | 2 singles + 6 paired + 3 arch openings + 2 doors | partly verifiable |
| NE | 3F / 2F / 1F | no photo; GIS door near bay 8 | 18 / 18 / 10 + door | unverified |
| SE end | 3F / 2F / 1F | no photo; GIS door at the centre; bridge from LiDAR | 7 / 5 + portal / 4 + door | unverified |
| NW end | 3F / 2F / 1F | no photo; GIS door at the centre; bridge from LiDAR | 7 / 6 + portal / 4 + door | unverified |

Details: [window_counts.json](window_counts.json).

## What separates the exterior from 10/10

1. **Evidence for the NE face and both end walls (-0.80 in total across windows, signature and consistency).** These points come back only when real images confirm (or correct) the mirrored schedules, the NE entrance and the portal surrounds. Without them the coverage gate keeps failing whatever the score.
2. **Brick colour (-0.20).** Make it a warmer, darker red-brown, less pink and mauve.
3. **Roof tile colour (-0.10).** Make it more muted.
4. **PH1 extent (-0.10).** Trim it to Y' +6.5 m. **Rooftop units (-0.05).** Add the main ones on the NW half of the deck.
5. **SW 1F grouping (-0.05).** Confirm it against a clearer photo.


## Interior (separate score: 8.90 / 10, not accepted)

**Review mode:** exterior and interior.

**Views:** I rendered my own views of the cache copy with a modified `msee_views.py` (`C/rv_views.py`); camera frames are in `C/renders/interior/views_meta.json`. They cover one plan per main level and cutaways along both axes:

- Atrium and café: i_letter_b, i_atrium_se, i_atrium_arch, i_atrium_ne, i_atrium_gallery, i_cafe. I skipped i_letter_a because its camera sat inside geometry.
- Rooms: i_rice, i_rice_back, i_lecture_B, i_corridor_1F, i_corridor_3F, i_office_2F.
- Cutaways: c_long_mid, c_long_sw, c_long_ne along the long axis; c_cross_atrium, c_cross_lecture, c_cross_rice across it.
- Plans: p_B, p_1F, p_2F.

**Render-only sheets (committed):**

- [sheet_interior_atrium_cafe.jpg](sheet_interior_atrium_cafe.jpg)
- [sheet_interior_rooms.jpg](sheet_interior_rooms.jpg)
- [sheet_cutaways.jpg](sheet_cutaways.jpg)
- [sheet_plans.jpg](sheet_plans.jpg)

**Reference | render sheets.** The references are unlicensed, so these sheets stay cache only, in `C/comparisons_cacheonly/`:

- `cmp_BROWN_vs_i_letter_b.jpg`, `cmp_BROWN_vs_i_atrium_se.jpg` (ECE2019_BROWN)
- `cmp_RICE_vs_i_rice.jpg`, `cmp_RICE_vs_i_rice_back.jpg` (ECE2019_RICE)
- `cmp_ECNHALL_vs_i_corridor_1F.jpg` (ECN_HALL)

| Criterion | Max | Awarded | Deductions |
| --- | ---: | ---: | --- |
| Floor levels and slabs agree with openings and floor counts | 3.0 | 2.90 | Sub-basement at -11.7 m (6.55 m clear) and its footprint unsupported (-0.10). Everything else verified by my probes: slab tops 0 / 6.31 / 10.79 / 15.27 = GIS; ceilings above all window heads; 2F slab omitted behind the tall bays and arch; windowless basement agrees with the photos. |
| Layout follows evidence | 3.0 | 2.75 | Café and lettering-wall relationship contradicts ECE2019_BROWN (-0.15). B012 hall: the 96 stations fill only the middle ~6 m, leaving a ~6.3 m empty raised platform at the rear (-0.10). The other positions are plausible, consistent and labelled estimates (7.42 m module, double-loaded corridor, end stairs, core, ECN and ECE advising on 1F, skybridge lobbies on 2F), so they cost nothing. |
| Signature interior spaces | 2.0 | 1.60 | Brown Atrium wall composition: letters small, upper-case and low-contrast, low on a two-storey wall, with the stone band 3.7 m above them; the photo shows bright title-case letters directly under a stone band on a one-storey wall (-0.20). Rice studio lettering missing (-0.20). |
| Interior materials, ceilings, lighting; nothing wrong through glazing | 2.0 | 1.65 | Atrium wall dark slate instead of light cool blue-grey (-0.15). Rice band brick-red instead of plum (-0.05). Rice chairs and ceiling details (-0.05). Corridor floor gloss, fixtures, doors without vision panels, and low light level (-0.10). Nothing wrong is visible through the glazing. |

### What matches (verified in my renders)

- **Brown Atrium:**
  - two storeys high behind the arch and tall bays 8 and 11;
  - dark ceiling with linear LED strips;
  - pale stone base;
  - stone-clad stair with a solid pale balustrade and a steel rail, as in the photo's foreground;
  - 2F gallery with a guard rail;
  - blue-grey feature walls;
  - brushed-metal lettering.
- **Café:** glass storefront, wood-lined wall, counter, round tables.
- **Rice studio:**
  - charcoal walls with a coloured upper band, wood door, white tables in rows;
  - chairs with blue seats, red seating, grey carpet.
- **B012:** 6 x 16 = 96 fixed stations with counters on 0.15 m tiers, a whiteboard wall and screens.
- **Labs and offices:** labs with black benches and fume hoods; 3F office suites.
- **Basement:** labs, storage and mechanical rooms.
- **Sub-basement:** plant with AHUs.
- **Sections:** levels and walls are consistent in every section, with no floating or clipped geometry.

### Interior findings and corrections

1. **Rice Design Studio lettering is missing (high).** Add brushed-metal title-case "Bill and Shirley Rice Design Studio" (caps about 0.3-0.4 m), centred on the band of the wall the table rows face.
2. **Brown Atrium feature wall (high).** Use "Max W. Brown Atrium" in title case, brushed metal, caps about 0.4 m, high on a light, cool blue-grey wall, with the beige stone band or soffit directly above at about 3.3-3.8 m (for example, under the 2F gallery or bridge edge).
3. **Café relative to the lettering wall (medium).** The café storefront should adjoin the left (NE, corridor) end of the lettering wall at a slightly deeper plane. Rearrange the two and re-match the ECE2019_BROWN viewpoint.
4. **Atrium paint (medium).** `MSEE2_paint_bluegrey` should be lighter and less saturated.
5. **Corridors (low).** Use glossy light VCT, medium-wood doors with narrow vision panels in steel frames, and linear fixtures, and raise the light level.
6. **B012 (low).** Run the tiers to the rear wall, or shorten the room.
7. **Rice colours and furniture (low).** Plum/magenta band, light grey chair shells, maroon swivel tablet chairs.
8. **Sub-basement (low).** Find evidence for its depth, or reduce it to a typical plant-room height of about 4.5-5 m clear, and keep the estimate label.

### What separates the interior from 10/10

The lettering and composition of the two named rooms (-0.40) and the café relationship (-0.15) are the largest items. Then come the atrium wall colour (-0.15), the corridor finishes (-0.10), the B012 rear zone (-0.10), the sub-basement estimate (-0.10), and the Rice colour and furniture details (-0.10).

Fixing items 1-4 above would bring the interior to about 9.5. The remaining 0.5 depends on the small finish items and on evidence that does not exist yet: a floor plan, and the sub-basement depth.

## Uncertainties

- **No photos of three faces.** The NE face and both end walls have no photographs, so their schedules can be neither confirmed nor refuted.
- **Colour judgements.** These compare photos taken in different light with renders under neutral sky light, so the deductions are kept small. The atrium wall is the exception: the photo shows it lighter than the stone band and skin tones, while the render shows it far darker than the cream walls.
- **No floor plans.** The BEP Attachment 2 is missing, so every room position apart from the photographed finishes is a labelled estimate. I scored these as plausible and consistent rather than as defects.
- **B012 source.** The B012 data (96 tiered stations) comes from a search summary; I did not open the Registrar page itself.
- **Letter size.** The ECE2019_BROWN letter height (about 0.4 m) is my estimate from the photo's perspective, using the letter string length.
- **Unknown helper object.** An object named `materials_scie…` was hit at z 0.41 and 8.71 in bays 7-12. It is not visible in any render and is probably a light or helper volume.

## Gates and acceptance summary

- **Exterior:** 8.70, not accepted. The `reference_coverage` gate fails; every other gate passes.
- **Interior:** 8.90, not accepted.
- **Overall:** not accepted.
- **Validity:** `valid: true`; the evaluator recomputed the SHA-256 at 2026-12-07T12:06:55Z and it is unchanged.
