# PGSC second-pass change log (massing_purdue_graduate_student_center_af9c5c7)

Exterior-only mode (brief 1.6). Values marked "estimate" are photo-derived (method in
`modeler_notes.md`); course counts are scale-free counts in US modular courses (3 courses =
203.2 mm). Evidence ids: `reference_index.json` and the research dossier
`research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/README.md`.

## Baseline (first pass)

- Asset sha256 `f3133fc447a1d9cc29db970dd286e417ac08b9ced6cdcb07c031bba1d878b25b`, Blender 5.2.3,
  63 objects (62 meshes), no AssetRoot, bounds x[-17.118, 15.634] y[-14.799, 13.577] z[0, 3.65];
  fresh-open check `baseline_next30/fresh_open_check.json`.
- Built by `modular/buildings/build_massing_purdue_graduate_student_center_af9c5c7.py`: GIS FID 526
  ring extruded to 3.65 m in one brick material, suspended concrete storefront canopies with
  fascias, brick pilasters on the GIS ring, a generic storefront / door / transom / lounge-window
  set, a raised sign, and schematic interior furniture.

## r01 (builder `build_massing_purdue_graduate_student_center_af9c5c7_second_pass.py`)

New deterministic builder (headless, procedural materials, no external files). The asset is
rebuilt from the evidence, so the first-pass exterior objects are replaced, not edited.

Hierarchy and gates
- `AssetRoot_<id>` empty at identity parents every object (baseline had none); collection
  `Asset_<id>` and scene `Building_<id>` kept. No cameras or lights saved in the asset.
- Height: coping top 4.0585 m (58 brick courses + 0.13 m coping) against LiDAR 4.02 m (REF-09,
  RESEARCH ANSWER 2); the first pass used 3.65 m (GIS Extrution 12, ambiguous). Bounds stay inside
  the manifest footprint in plan (x -17.04..15.63, y -13.96..13.58 in the offline mock test).

SW arcade (REF-01, REF-02, REF-11, REF-13, REF-14)
- Three square brick piers, 0.914 m (4.5 stretchers; RESEARCH ANSWER 3 confirms), outer face plane
  v -13.555, outside FID edge v3-v2 as REF-06/07/09/11 show: Pier 1 u -10.30..-9.386, Pier 2
  -2.39..-1.476, Pier 3 5.856..6.77. Pier height 39 courses (2.641 m, REF-13).
- Fascia band: soldier / stretcher / header / stretcher / soldier = 3+6+1+6+3 courses (REF-13)
  with returns on the NW face back to the garage edge (v -6.79), prefinished metal coping with
  0.03 m overhang, band underside in dark brown painted steel (evidence
  `evidence/ref02_band_underside_4x.jpg`: uniform dark brown, no mortar joints).
- Procedural brick (UV-mapped Brick Texture nodes, per-brick tone variation, recessed joints):
  common bond with a header row every 9th course (courses 3, 12, 21, 30, 39; REF-13); soldier and
  header courses of the band use their own brick materials.

Bay 1 (lobby, u -10.30..-2.39)
- Storefront on FID line v5-v4 (v -11.785). Lobby corner brick column u -7.50..-7.13 (estimate,
  REF-01 camera solve; RESEARCH ANSWER 3 confirms), 2x4 graphics grid -7.13..-4.37 (2.76 m) with the
  2025 window-graphic words, paired doors 1.56 m and sidelight 0.42 m (RESEARCH ANSWER 2 Q2);
  dark bronze frame, rails 0.10 / 0.725 / 1.385 / 2.045 m.
- Open walkway u -10.30..-7.50 between Pier 1 and the lobby; NW-facing lobby glazing up to
  v -9.75, brick jamb pier from v -7.85 to the garage edge (RESEARCH ANSWER 2 Q1, PRIOR-SV). The
  walkway's NE end is closed with brick at the garage edge (simplification; the garage itself is
  not part of this asset).
- Soffit: three recessed downlights (u -8.2 / -5.8 / -3.4, count and spacing estimate) and the
  black security camera beside Pier 1 (REF-02).
- Two precast concrete benches in front of the storefront, u -7.60..-6.60 and -5.65..-4.65,
  1.0 x 0.45 x 0.55 m on recessed bases (estimate; evidence `evidence/ref01_benches_3x.jpg`,
  REF-02 shows the same pair).
- Fascia sign PURDUE GRADUATE STUDENT CENTER: off-white dimensional capitals, cap height 3 courses,
  standing on the lower soldier course, u -9.40 + 5.29 m (estimate, REF-01 solve).

Bay 2 (u -1.476..5.856)
- Brick wall on FID line v3-v2 (v -12.98), 0.575 m behind the pier faces (the lead reads 0.51 m;
  inside the estimate tolerance). Two windows 9 soldiers wide x 18 courses (0.61 x 1.22 m, sill
  12C, head 30C) at u -0.69..-0.08 and 4.21..4.82 (estimate, REF-01 solve), dark bronze frames.
- Site furniture in front of the Bay 2 wall (evidence `evidence/ref01_bay2_bench_planters_2x.jpg`):
  one long light precast bench, u 1.03..3.26, a 0.33 m seat slab (top 0.46 m) on two block legs
  0.13 m tall, set 0.06 m back under the slab (REF-01 x 1407-1615, legs x 1425-1461 / 1556-1599);
  and two round light precast bowl planters, 0.89 m across and 0.53 m tall with a rounded foot,
  centred under W1 and W2 (REF-01 x 1279-1344 / 1700-1801, REF-11). Positions along u come from
  the REF-01 camera solve (f 900). Distances out from the wall come from where each base meets the
  ground, read against the local wall base. With the camera 0.136 m higher than the solve, that
  model fits the six wall-base readings to within 1.4 px (cache script site_backproject2.py).
  Results: bench front v -13.86 (the leg fronts read -13.66 / -13.97; estimate, about +-0.15 m),
  planter centres v -13.66 (they read -13.64 / -13.69; estimate, about +-0.2 m). The bench depth
  (0.45 m) is assumed because its top is seen
  edge-on. The planters get soil tops; their flowers are left out under the no-foliage rule.

Rest of the enclosure
- Windowless brick walls on the GIS ring v2-v1-v0-v8-v7-v6 (REF-12 CSO plan: garage-side walls),
  flush metal copings on walls hidden by the garage. Roof slab, arcade soffit and lobby ceiling;
  strip roof 3.70-3.90 m behind the band.

Documented deviations
- Step wall position: FID edge v4-v3 puts the Bay 1 / Bay 2 step at u -4.61. REF-01 and REF-02
  show the step wall returning into Pier 2's NW face, which REF-01 soldier counts and the camera
  solve place at u -2.39. The model follows the photos; the lead reached the same result
  independently (RESEARCH UPDATE 5346f823, RESEARCH ANSWER 3 / REF-14, commit ceba6992).
- Photo positions along u were fitted to the GIS ends: the photo span Pier 1 NW -> Pier 3 SE reads
  about 17.6 m, GIS v5 -> v2 is 17.07 m, so photo positions are compressed by 3-4 %.
- Piers 4-6 (about 20.3-21.4 m SE, outside the GIS footprint and the manifest bounds) are omitted.
- Flowers in the planters (no-foliage rule), the trash can by Pier 1, the light block in the
  walkway and the free-standing push-button pole in the plaza (about 6 m in front of the arcade,
  not part of the building) are not modelled.

Interior (out of scope; kept)
- The first-pass interior objects are re-created with identical names, materials, transforms and
  modifiers. One change: the interior floor plate is clipped to the enclosed rooms, because the
  first-pass plate ran out under the open arcade at +0.12 m (a visible exterior defect).

Status (2026-12-07 19:45 EST): r01 builder committed (Bay 2 bench and planters added before the
queued job started); the r01 build + render job is queued in the main Blender lane. Build report,
sha, fresh-open check and review results will be added here.
