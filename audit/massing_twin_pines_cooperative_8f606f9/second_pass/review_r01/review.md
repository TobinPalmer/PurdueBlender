# Twin Pines r01 independent review

**Decision: not accepted. Exterior 5.2/10; interior 2.7/10.** Both require a defensible 10/10 and material-discrepancy gates to pass. Evaluated the published file at `/home/tobin/purdue-upgrades.8wt01X/publish/modular/buildings/massing_twin_pines_cooperative_8f606f9.blend`, SHA-256 `cbb81c26494e389cbf369c1701cb5ae4397d15628c77653538e2d3158c06ac31`, associated with `bbe344f`. Opened that file in Blender 5.3 with `-t 3`, rendered seven exterior and six interior views, and probed its geometry. Scores are independent judgments, not builder scores; `evaluate.py` sums the criterion awards into `result.json`.

## Findings and prioritized fixes

1. **Roof:** `roof.png`, `northwest.png` and `east.png` show pale triangular surfaces projecting into the dark roof and dark slivers at junctions. Compare `s01_igio_2023_ortho_3in.jpg` and `s08_hhs_2011_sw_oblique_west_south.jpg`. Reconstruct the west and south cross-gable roof planes and hip/valley junctions, add the evidence-supported rear dormer and shingle detail, and recheck all views.
2. **South bay and windows:** `southwest.png` shows blank angled faces on the two-story bay; S08 shows glazed angled faces. Add the documented side lights on both levels, then check sash proportions, window depths and schedules against the source photos. The east upper elevation remains unphotographed; its absence of modeled upper windows in `east.png` is not by itself proof of an error, but it is not verified.
3. **West entry and ramp:** compare `west.png`/`southwest.png` with S05 and S08. The porch is a simplified blockout: missing Ionic scrolls, brick courses, characteristic geometric fretwork and house number; the railing has short vertical pickets. Rebuild those features and verify the steps, ramp guard and threshold. `probe_extra.log` measures actual mesh vertices of `South ramp` down to **-0.05729 m**, conflicting with the stated zero-ground requirement. Correct and rerun the vertex test. `geometry.json` bounds are object bounding-box based; the separate vertex test confirms the negative value.
4. **Interior:** `interior_stair.png` shows a straight floating stair, unlike the photographed L-turn landing, paneled knee wall, substantial oak railing and enclosed under-stair space in S15. `interior_dining.png` and `interior_lounge.png` show bare box furnishings and opaque openings versus the real rooms in S18. `interior_kitchen_retry.png` shows basic boxes where S18 shows detailed cabinets, island and appliances. `interior_upper.png` shows a row of representative loft beds without individual rooms. Rebuild circulation, partitions where evidence supports them, room furnishings, fixtures and finishes using S15 and S18–S20, then obtain matched interior views. The first kitchen camera landed inside a wall; the retry is the useful view. Its angle does not establish the absence of other appliances.
5. **Evidence gaps:** obtain an exterior view of the upper east/rear wall and clearer north/east coverage, and obtain a plan or better interior imagery for room layouts. The dossier says bedroom partitions are estimates and the basement is deliberately excluded under a ground-render constraint. That constraint does not establish fidelity of the real finished basement shown in S20; resolve the intended scope with the coordinator rather than claiming a fully verified interior. Do not invent unobserved features.

## Scores and evidence

| Exterior criterion | Award / maximum | Main basis |
|---|---:|---|
| Openings | 1.8 / 3 | S08 vs southwest; north, south and east renders; rear upper coverage gap |
| Signature architecture | 1.1 / 2.5 | S05/S08 vs west and southwest porch/bay |
| Proportions and roof | 1.0 / 2 | S01/S08 vs roof, northwest and east |
| Materials and depth | 0.8 / 1.5 | S05/S08 vs west and southwest |
| Whole-building consistency | 0.5 / 1 | All principal views and unresolved rear evidence |
| **Exterior total** | **5.2 / 10** | |

Interior assessment uses an explicit review rubric: layout/circulation 1.0/3, rooms/features 0.8/3, finishes/furnishings 0.4/2, and evidence/consistency 0.5/2. **Total 2.7/10.** S15, S18, S19 and S20 were inspected directly. `references.jpg` is a contact sheet of source files extracted from `git show bbe344f:path`; the originals are alongside it. Renders use orthographic principal views and obliques with neutral world/sun, Cycles 8 samples; interiors use perspective, world/point lights and 8 samples, with the two supplemental views at 4 samples. They support diagnosis, not exact matched-camera overlays. The upper view is dark and the assessment is reinforced by the source builder's representative-bed geometry; a better-lit cutaway is needed for detailed upper-floor grading.

## Gates and limits

- Identity: pass, supported by address/source dossier and west photographs. Exact file reopened: pass. Expected `Asset_massing_twin_pines_cooperative_8f606f9` collection and identity `AssetRoot`: pass; 1,235 mesh objects have parents. No linked libraries, file images or external fonts found; render path is `//`.
- Exterior reference coverage: **fail**, especially east upper face; no unresolved material discrepancy: **fail**. Interior: **fail**. Ground datum: **fail** on the ramp vertex. Structural footprint/orientation/scale regression: **unverified**; no independent quantitative overlay was made. Placement and master integration were not inspected and remain coordinator-owned gates.
- A sampled set of source images and views supports this rejection; it does not substantiate full matched-view verification of every opening, nor complete architectural survey. See `result.json` for machine-readable details and `geometry.json`/`probe_extra.log` for technical evidence.
